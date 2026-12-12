#!/usr/bin/env python3
"""Local-only candidate pack; never distributes or approves a game build."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = json.loads((HERE / "dependencies.json").read_text())
VERSION = LOCK["unity_version"]
ROOTS = ("Assembly-CSharp", "Assembly-CSharp-firstpass", "DOTween", "Newtonsoft.Json", "TouchScript", "UnityEngine.UI")

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def safe_file(root, file):
    if file.is_symlink() or not file.is_file() or not file.resolve().is_relative_to(root):
        raise ValueError("Missing, linked or external file: " + str(file))
    return file

def unity_header(file):
    with file.open("rb") as f:
        header = f.read(256)
    if len(header) < 24:
        raise ValueError("Truncated serialized file")
    meta, size, fmt, offset = struct.unpack_from(">IIII", header)
    if fmt not in (15, 16, 17, 18, 19, 20, 21, 22):
        raise ValueError("Unexpected serialized format " + str(fmt))
    start = 48 if fmt >= 22 else 20
    if fmt < 22 and (size != file.stat().st_size or offset > size or meta > size):
        raise ValueError("Invalid serialized file sizes")
    raw = header[start:].split(b"\0", 1)[0]
    version = raw.decode("ascii")
    if not re.fullmatch(r"\d+\.\d+\.\d+[abcfpx]\d+", version):
        raise ValueError("Invalid Unity version: " + version)
    return {"format": fmt, "unity": version}

def inventory(install, extra=()):
    install = install.resolve(strict=True)
    data = install / "TeenyTitans_Data"
    managed = data / "Managed"
    for folder in (data, managed):
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("Missing real directory: " + str(folder))
    ggm = safe_file(install, data / "globalgamemanagers")
    header = unity_header(ggm)
    if header["unity"] != VERSION:
        raise ValueError("Expected Unity " + VERSION + ", got " + header["unity"])
    dlls = sorted(managed.glob("*.dll"), key=lambda p: p.name.lower())
    names = {p.stem for p in dlls}
    if len({p.name.lower() for p in dlls}) != len(dlls):
        raise ValueError("Ambiguous assembly names")
    if "Assembly-CSharp" not in names or "UnityEngine" not in names:
        raise ValueError("Use an installed TheTeenyRecomp Mono PC copy, not the Android APK")
    for name in extra:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name not in names:
            raise ValueError("Unknown extra root: " + name)
    files = {ggm.relative_to(install).as_posix(): sha(ggm)}
    for dll in dlls:
        safe_file(install, dll)
        with dll.open("rb") as f:
            if f.read(2) != b"MZ":
                raise ValueError("Not a PE assembly: " + dll.name)
        files[dll.relative_to(install).as_posix()] = sha(dll)
    roots = list(dict.fromkeys([n for n in ROOTS if n in names] + list(extra)))
    return {"header": header, "files": files, "roots": roots,
            "assemblies": sorted(names), "scenes": sorted(p.name for p in data.glob("level*") if p.is_file())}

def manifest(report):
    return {"format": 1, "name": "TeenyTitansVita-local-experimental",
            "game": {"scripting": "mono", "managed_dir": "TeenyTitans_Data/Managed",
                     "builds": [{"name": "local candidate, not upstream-approved", "files": report["files"]}]},
            "assemblies": [{"name": n} for n in report["roots"]],
            "vita": {"title_id": LOCK["title_id"], "title": "Teeny Titans (lab)",
                     "data": "ux0:radical-data/teenytitans/Data",
                     "platform": "WindowsPlayer", "gc_time_slice_ms": 3}}

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("install", type=Path)
    p.add_argument("--root-assembly", action="append", default=[])
    p.add_argument("--write-candidate", action="store_true")
    p.add_argument("--out", type=Path, default=HERE / "work" / "pack")
    a = p.parse_args()
    try:
        report = inventory(a.install, a.root_assembly)
        print(json.dumps(report, indent=2))
        if a.write_candidate:
            out = a.out.resolve()
            if not out.is_relative_to((HERE / "work").resolve()):
                raise ValueError("Output must remain inside vita/work (gitignored)")
            out.mkdir(parents=True, exist_ok=True)
            dump(out / "inventory.json", report)
            dump(out / "game-pack.json", manifest(report))
            print("LOCAL CANDIDATE ONLY: no compatibility or boot has been verified")
    except (OSError, ValueError, UnicodeError, struct.error) as exc:
        p.exit(2, str(exc) + "\n")

if __name__ == "__main__":
    main()
