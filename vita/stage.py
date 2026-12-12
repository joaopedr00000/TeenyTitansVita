#!/usr/bin/env python3
"""Copy game data only to ignored local staging. Never network or publish."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
from prepare import HERE, LOCK, inventory, manifest, safe_file, sha, dump

EXCLUDED_DIRS = {"managed", "plugins", "monobleedingedge", "il2cpp_data"}
EXEC_EXT = {".dll", ".exe", ".so", ".dylib", ".suprx", ".skprx", ".vpk", ".bat", ".cmd", ".ps1"}

def stage(game, schema, out):
    game = game.resolve(strict=True)
    schema = schema.resolve(strict=True)
    out = out.resolve()
    if not out.is_relative_to((HERE / "work").resolve()):
        raise ValueError("Stage only inside ignored vita/work")
    if out.exists():
        raise ValueError("Stage destination already exists; choose a new local folder")
    pack = json.loads((HERE / "work/pack/game-pack.json").read_text())
    report = inventory(game, [x["name"] for x in pack["assemblies"]])
    if manifest(report) != pack:
        raise ValueError("Input differs from local candidate")
    if schema.name != LOCK["unity_version"] + ".bin":
        raise ValueError("Exact Unity schema required")
    with schema.open("rb") as f:
        if f.read(4) != b"RTTS":
            raise ValueError("Invalid schema magic")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".stage-", dir=out.parent))
    records = {}
    try:
        src = game / "TeenyTitans_Data"
        for file in sorted(src.rglob("*")):
            rel = file.relative_to(src)
            if any(p.lower() in EXCLUDED_DIRS for p in rel.parts):
                continue
            if file.is_symlink():
                raise ValueError("Linked input: " + str(file))
            if file.is_dir():
                continue
            safe_file(src.resolve(), file)
            if file.suffix.lower() in EXEC_EXT:
                raise ValueError("Unexpected native/executable file: " + str(rel))
            dest = tmp / "Data" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            before = sha(file)
            shutil.copyfile(file, dest)
            if sha(dest) != before:
                raise ValueError("Copy hash mismatch: " + str(rel))
            records[(Path("Data") / rel).as_posix()] = before
        if "Data/globalgamemanagers" not in records:
            raise ValueError("Missing staged globalgamemanagers")
        target = tmp / "typetrees" / schema.name
        target.parent.mkdir()
        shutil.copyfile(schema, target)
        records["typetrees/" + schema.name] = sha(target)
        if records["typetrees/" + schema.name] != sha(schema):
            raise ValueError("Schema copy mismatch")
        dump(tmp / "stage-manifest.json", records)
        tmp.rename(out)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return len(records)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("game", type=Path)
    p.add_argument("schema", type=Path)
    p.add_argument("--out", type=Path, default=HERE / "work/staged")
    a = p.parse_args()
    try:
        print("LOCAL PRIVATE FILES:", stage(a.game, a.schema, a.out))
    except (OSError, ValueError, KeyError) as exc:
        p.exit(2, str(exc) + "\n")

if __name__ == "__main__":
    main()
