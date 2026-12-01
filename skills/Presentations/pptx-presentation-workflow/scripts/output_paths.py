"""Protect input presentations and keep incomplete saves out of output files."""
import os
import shutil
import tempfile
from pathlib import Path


def same_file(first, second):
    a, b = Path(first), Path(second)
    try:
        return a.samefile(b)
    except FileNotFoundError:
        return a.resolve() == b.resolve()


def check_outputs(inputs, outputs):
    reserved = [Path(p) for p in inputs if p is not None]
    for path in (Path(p) for p in outputs if p is not None):
        for other in reserved:
            if same_file(path, other):
                raise SystemExit(f"Use a different output path: {path} refers to the same file as {other}.")
        reserved.append(path)


def save_deck(presentation, target, inputs):
    target = Path(target)
    check_outputs(inputs, [target])
    with tempfile.TemporaryDirectory(dir=target.parent) as stage:
        temporary = Path(stage) / "output.pptx"
        presentation.save(str(temporary))
        if target.exists():
            shutil.copymode(target, temporary)
        check_outputs(inputs, [target])
        os.replace(temporary, target)
