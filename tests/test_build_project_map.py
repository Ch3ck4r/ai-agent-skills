"""Regression tests for the Build Project Map inventory CLI."""

import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


INVENTORY = (Path(__file__).resolve().parents[1] / "skills" / "Projects"
             / "build-project-map" / "scripts" / "inventory.py")
LOCAL_FIELDS = "path,kind,area,size_bytes,modified,sha256,family,notes"


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.project = self.work / "project"
        self.project.mkdir()
        (self.project / "brief.txt").write_bytes(b"brief\n")
        self.csv = self.project / "PROJECT_INVENTORY.csv"
        self.tree = self.project / "PROJECT_HIERARCHY.txt"
        self.map = self.project / "PROJECT_MAP.md"
        self.snapshot = self.work / "observations.json"
        today = datetime.now(timezone.utc).date()
        self.today = today.isoformat()
        self.yesterday = (today - timedelta(days=1)).isoformat()

    def cli(self, command, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", str(INVENTORY), command, *map(str, args)],
            cwd=self.work, capture_output=True, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def observe(self, state, day, *items):
        scope = {"source": "docs", "provider": "Example Drive", "path": "Documents",
                 "url": "https://example.org/docs", "coverage": "Direct children",
                 "observed_on": day, "verification": state}
        if state in {"listed", "partial"}:
            scope["items"] = [{"item_id": key, "path": name, "kind": "file",
                               "verification": "metadata"} for key, name in items]
        self.snapshot.write_text(json.dumps({"sources": [scope]}), encoding="utf-8")

    def build(self, *args, expected=0):
        return self.cli("build", "--root", self.project, *args, expected=expected)

    def check(self, *args, expected=0):
        return self.cli("check", "--root", self.project, *args, expected=expected)

    def render_map(self):
        table = self.cli("sources", "--inventory", self.csv)
        self.map.write_text("# Project\n\n" + table, encoding="utf-8")
        return table

    def rows(self):
        with self.csv.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def test_existing_local_format_hash_and_root_relative_defaults(self):
        self.build()
        first_line = self.csv.read_bytes().split(b"\n")[0]
        self.assertEqual(first_line.decode(), LOCAL_FIELDS)
        content = hashlib.sha256(b"brief\n").hexdigest()
        expected_hash = hashlib.sha256(("brief.txt\x1f" + content).encode()).hexdigest()
        self.assertEqual(self.cli("hash", "--inventory", self.csv).strip(), expected_hash)
        self.assertTrue(self.tree.is_file())
        self.assertFalse((self.work / self.csv.name).exists())
        self.check()
        self.build("--out", "custom.csv", "--tree-out", "")
        self.assertEqual((self.work / "custom.csv").read_bytes(), self.csv.read_bytes())
        self.check("--inventory", "custom.csv")
        self.assertFalse((self.work / self.tree.name).exists())

    def test_today_full_listing_and_cloud_only_project(self):
        (self.project / "brief.txt").unlink()
        self.observe("listed", self.today, ("item", "Remote only"))
        self.build("--cloud", self.snapshot)
        self.assertIn("https://example.org/docs", self.render_map())
        self.assertNotIn("Remote only", self.tree.read_text(encoding="utf-8"))
        self.assertIn("CURRENT", self.check("--cloud", self.snapshot))
        self.assertEqual(len(self.rows()), 2)
        self.map.write_text("# Missing sources\n", encoding="utf-8")
        self.assertIn("map:", self.check("--cloud", self.snapshot, expected=1))

    def test_offline_preserves_evidence_dates_and_manual_labels(self):
        self.observe("listed", self.yesterday, ("a", "One"), ("b", "Two"))
        self.build("--cloud", self.snapshot)
        rows = self.rows()
        rows[-1].update(family="evidence", notes="Keep this label")
        with self.csv.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        self.render_map()
        before = self.csv.read_bytes(), self.map.read_bytes()
        self.assertIn("PARTIAL", self.check(expected=3))
        self.assertIn("PARTIAL", self.check("--cloud", self.snapshot, expected=3))
        self.build()
        self.assertEqual(before, (self.csv.read_bytes(), self.map.read_bytes()))
        self.observe("reference", self.today)
        self.assertIn("PARTIAL", self.check("--cloud", self.snapshot, expected=3))
        self.build("--cloud", self.snapshot)
        self.assertEqual(before, (self.csv.read_bytes(), self.map.read_bytes()))

    def test_partial_refresh_retains_unseen_items_until_complete_listing(self):
        self.observe("listed", self.yesterday, ("old", "Previous"), ("keep", "Original"))
        self.build("--cloud", self.snapshot)
        self.render_map()
        self.observe("partial", self.today, ("keep", "Renamed"))
        self.assertIn("STALE", self.check("--cloud", self.snapshot, expected=1))
        self.build("--cloud", self.snapshot)
        items = {r["item_id"]: r for r in self.rows() if r.get("item_id")}
        self.assertEqual(items["old"]["observed_on"], self.yesterday)
        self.assertEqual((items["keep"]["path"], items["keep"]["observed_on"]),
                         ("Renamed", self.today))
        self.render_map()
        self.check("--cloud", self.snapshot, expected=3)
        self.observe("listed", self.today)
        self.build("--cloud", self.snapshot)
        self.assertFalse(any(r.get("item_id") for r in self.rows()))
        self.render_map()
        self.check("--cloud", self.snapshot)

    def test_independent_sources_with_matching_names_and_ids(self):
        self.observe("listed", self.today, ("item", "brief.txt"))
        snapshot = json.loads(self.snapshot.read_text(encoding="utf-8"))
        first = snapshot["sources"][0]
        second = dict(first, source="other", provider="Second Drive", url="https://example.org/other")
        snapshot["sources"].append(second)
        self.snapshot.write_text(json.dumps(snapshot), encoding="utf-8")
        self.build("--cloud", self.snapshot)
        self.assertEqual(sum(r["path"] == "brief.txt" for r in self.rows()), 3)
        self.render_map()
        self.check("--cloud", self.snapshot)
        self.build("--remove-source", "docs")
        self.assertEqual({r["source"] for r in self.rows()}, {"", "other"})
        self.build("--remove-source", "other")
        self.assertEqual(self.csv.read_text().splitlines()[0], LOCAL_FIELDS)

    def test_new_verification_date_preserves_hash_and_updates_map_table(self):
        self.observe("listed", self.yesterday, ("a", "One"))
        self.build("--cloud", self.snapshot)
        original_table = self.render_map()
        original_hash = self.cli("hash", "--inventory", self.csv)
        self.observe("listed", self.today, ("a", "One"))
        self.check("--cloud", self.snapshot)
        self.build("--cloud", self.snapshot)
        self.assertEqual(self.cli("hash", "--inventory", self.csv), original_hash)
        self.assertIn("map:", self.check("--cloud", self.snapshot, expected=1))
        self.assertEqual(self.render_map(), original_table.replace(self.yesterday, self.today))
        self.check("--cloud", self.snapshot)

    def test_invalid_or_older_listing_cannot_truncate_inventory(self):
        self.observe("listed", self.today, ("a", "A"))
        self.build("--cloud", self.snapshot)
        before = self.csv.read_bytes()
        self.observe("listed", self.yesterday)
        self.build("--cloud", self.snapshot, expected=2)
        self.observe("listed", self.today)
        payload = json.loads(self.snapshot.read_text(encoding="utf-8"))
        del payload["sources"][0]["items"]
        self.snapshot.write_text(json.dumps(payload), encoding="utf-8")
        self.build("--cloud", self.snapshot, expected=2)
        self.assertEqual(self.csv.read_bytes(), before)

    def test_custom_inventory_is_preserved(self):
        original = b"path,classification,owner\nbrief.txt,report,team\n"
        self.csv.write_bytes(original)
        self.build(expected=2)
        self.assertEqual(self.csv.read_bytes(), original)

    def test_isolated_interpreter_finds_the_sibling_module(self):
        self.build()
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(INVENTORY), "hash", "--inventory", str(self.csv)],
            cwd=self.work, capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, self.cli("hash", "--inventory", self.csv))

    def signed(self, url):
        self.observe("listed", self.today, ("a", "One"))
        payload = json.loads(self.snapshot.read_text(encoding="utf-8"))
        payload["sources"][0]["url"] = url
        self.snapshot.write_text(json.dumps(payload), encoding="utf-8")

    def test_signed_or_token_links_are_rejected(self):
        for url in ("https://example.org/docs?X-Amz-Signature=abc&X-Amz-Credential=key",
                    "https://example.org/docs?sv=2024&sig=abc",
                    "https://example.org/docs#access_token=abc"):
            self.signed(url)
            self.build("--cloud", self.snapshot, expected=2)
            self.assertFalse(self.csv.exists())

    def test_stable_share_links_with_ordinary_parameters_are_kept(self):
        self.signed("https://example.org/drive/folders/f-41?usp=sharing&e=Ab12")
        self.build("--cloud", self.snapshot)
        self.assertIn("usp=sharing", self.render_map())


if __name__ == "__main__":
    unittest.main()
