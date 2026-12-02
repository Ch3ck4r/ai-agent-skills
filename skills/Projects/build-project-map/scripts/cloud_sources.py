"""Merge read-only connector observations into a project inventory."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, quote, urlsplit


CLOUD_FIELDS = [
    "source", "item_id", "provider", "url", "verification", "coverage",
    "observed_on", "revision",
]
ROOT_STATES = {"reference", "metadata", "partial", "listed"}
ITEM_STATES = {"reference", "metadata", "read"}
START = "<!-- project-map:cloud-sources -->"
END = "<!-- /project-map:cloud-sources -->"
# Query or fragment parameters that make a link temporary or carry a secret.
SIGNED_PARAMETERS = {"signature", "sig", "token", "access_token", "id_token", "refresh_token",
                     "api_key", "apikey", "googleaccessid", "key-pair-id"}
SIGNED_PREFIXES = ("x-amz-", "x-goog-")


def signed_parameters(parsed):
    names = {name for part in (parsed.query, parsed.fragment)
             for name, _ in parse_qsl(part, keep_blank_values=True)}
    return sorted(name for name in names
                  if name.lower() in SIGNED_PARAMETERS or name.lower().startswith(SIGNED_PREFIXES))


def identity(row):
    """The empty source is reserved for local paths. An empty item ID denotes a root."""
    if row.get("source"):
        return row["source"], row["item_id"]
    return "", row["path"]


def fingerprint(row):
    """An observation date alone is not drift. A provider revision is not a file hash."""
    fields = ("source", "item_id", "provider", "path", "kind", "url", "verification",
              "coverage", "revision", "size_bytes", "sha256")
    values = [row.get(field, "") for field in fields]
    return json.dumps(values, ensure_ascii=False, separators=(",", ":"))


def extend_hash(local_digest, cloud_rows):
    if not cloud_rows:
        return local_digest
    digest = hashlib.sha256(("project-map/cloud-v1\n" + local_digest).encode("ascii"))
    for row in sorted(cloud_rows, key=identity):
        digest.update(b"\n" + fingerprint(row).encode("utf-8"))
    return digest.hexdigest()


def field(data, name, required=False):
    value = data.get(name, "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"expected {'non-empty ' if required else ''}text for {name}")
    if any(ord(c) < 32 for c in value):
        raise ValueError(f"control character in {name}")
    return value.strip()


def observation(data, source, provider, observed_on, *, is_root):
    if not isinstance(data, dict):
        raise ValueError(f"{source}: expected an object for each entry")
    url = field(data, "url")
    if url:
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError(f"{source}: use a stable HTTPS link without credentials")
        signed = signed_parameters(parsed)
        if signed:
            raise ValueError(f"{source}: remove signed or session parameters from the link: {', '.join(signed)}")
    state = field(data, "verification", required=True)
    if state not in (ROOT_STATES if is_root else ITEM_STATES):
        raise ValueError(f"{source}: unknown verification value {state!r}")
    sha = field(data, "sha256").lower()
    if sha and (is_root or state != "read" or not re.fullmatch("[0-9a-f]{64}", sha)):
        raise ValueError(f"{source}: sha256 requires file bytes read and a 64-digit SHA-256")
    size = data.get("size_bytes", "")
    if size != "" and (type(size) is not int or size < 0):
        raise ValueError(f"{source}: size_bytes must be a nonnegative integer")
    return dict(source=source, provider=provider, observed_on=observed_on,
                item_id="" if is_root else field(data, "item_id", required=True),
                path=field(data, "path", required=True),
                kind="scope" if is_root else field(data, "kind", required=True),
                url=url, verification=state, coverage=field(data, "coverage", required=is_root),
                revision=field(data, "revision"), sha256=sha, size_bytes=str(size),
                area=source, family="", notes="", modified="")


def merge(previous, snapshot, removed_sources):
    """Missing sources stay cached. Only an exhausted listing replaces source membership."""
    rows = {identity(row): dict(row) for row in previous if row.get("source")}
    sources = {key for key, item in rows if not item}
    remove = set(removed_sources)
    if remove - sources:
        raise ValueError("unknown source to remove: " + ", ".join(sorted(remove - sources)))
    rows = {k: r for k, r in rows.items() if k[0] not in remove}
    observed = set()
    fully_checked = set()
    today = datetime.now(timezone.utc).date().isoformat()
    if snapshot is not None:
        with Path(snapshot).open(encoding="utf-8-sig") as stream:
            input_data = json.load(stream)
        if not isinstance(input_data, dict) or not isinstance(input_data.get("sources"), list):
            raise ValueError("cloud observations require a JSON object with a sources array")
        for scope in input_data["sources"]:
            if not isinstance(scope, dict):
                raise ValueError("each cloud source must be an object")
            source = field(scope, "source", required=True)
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", source):
                raise ValueError(f"invalid stable source key {source!r}")
            if source in observed or source in remove:
                raise ValueError(f"duplicate or conflicting source {source}")
            observed.add(source)
            provider = field(scope, "provider", required=True)
            day = date.fromisoformat(field(scope, "observed_on", required=True)).isoformat()
            if day > today:
                raise ValueError(f"{source}: observation date is in the future (use UTC)")
            root = observation(scope, source, provider, day, is_root=True)
            items = scope.get("items", [])
            if not isinstance(items, list):
                raise ValueError(f"{source}: items must be an array")
            if root["verification"] == "listed" and "items" not in scope:
                raise ValueError(f"{source}: a completed listing must supply items, even when empty")
            if root["verification"] in {"reference", "metadata"} and items:
                raise ValueError(f"{source}: supply items only for partial or completed listings")
            refreshed = {identity(root): root}
            for item in items:
                row = observation(item, source, provider, day, is_root=False)
                key = identity(row)
                if key in refreshed:
                    raise ValueError(f"{source}: duplicate item ID {key[1]}")
                refreshed[key] = row
            latest = rows.get((source, ""), {})
            if latest and latest["provider"] != provider:
                raise ValueError(f"{source}: use a distinct source key for a different provider")
            if latest and root["verification"] == "reference" and latest["verification"] != "reference":
                # An uninspected link supplies no new evidence about a previously checked source.
                continue
            if latest.get("observed_on", "") > day:
                raise ValueError(f"{source}: observation predates the saved snapshot")
            for key, row in refreshed.items():
                if not row["url"] and key in rows:
                    row["url"] = rows[key]["url"]
            if root["verification"] == "listed":
                if day == today:
                    fully_checked.add(source)
                rows = {k: r for k, r in rows.items() if k[0] != source or k in refreshed}
            rows.update(refreshed)
    unverified = sorted(source for source, item in rows if not item and source not in fully_checked)
    return [rows[k] for k in sorted(rows)], unverified


def markdown_cell(value):
    value = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([\\|\[\]*_])", r"\\\1", value)


def source_table(rows):
    roots = sorted((r for r in rows if r.get("source") and not r["item_id"]), key=identity)
    if not roots:
        return ""
    counts = Counter(r["source"] for r in rows if r.get("source") and r["item_id"])
    lines = [START, "| Source | Provider | Entry point | Verification | Checked scope | Known items | Observed |",
             "|---|---|---|---|---|---:|---|"]
    for row in roots:
        label = markdown_cell(row["path"])
        if row["url"]:
            url = quote(row["url"], safe=":/?#@!$&'*,;=+%~-._")
            label = f"[{label}](<{url}>)"
        cells = [markdown_cell(row["source"]), markdown_cell(row["provider"]), label,
                 markdown_cell(row["verification"]), markdown_cell(row["coverage"]),
                 str(counts[row["source"]]), row["observed_on"]]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join([*lines, END])


def map_matches(path, rows):
    text = Path(path).read_text(encoding="utf-8-sig")
    expected = source_table(rows)
    if not expected:
        return START not in text and END not in text
    return text.count(START) == text.count(END) == 1 and expected in text
