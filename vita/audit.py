#!/usr/bin/env python3
"""Source-level compatibility inventory (heuristic, not IL or runtime coverage)."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

ASSETS = Path(__file__).resolve().parents[1] / "layer/files/Assets"
RULES = {
    "physics3d": r"\bPhysics\s*\.\s*(\w+)",
    "physics2d": r"\bPhysics2D\s*\.\s*(\w+)",
    "touch_input": r"\bInput\s*\.\s*(\w+)",
    "save_platform": r"\b(?:Application|Environment|PlayerPrefs|File|Directory)\s*\.\s*(\w+)",
    "native_import": r"\bDllImport\s*\(\s*\"([^\"]+)\"",
    "mobile_api": r"\b(AndroidJavaObject|AndroidJavaClass|AndroidJNI|Handheld|Social|UnityWebRequest)\b",
}

def scan(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Missing Assets source directory")
    calls = {k: Counter() for k in RULES}
    samples = {k: {} for k in RULES}
    shaders = []
    cs = list(root.rglob("*.cs"))
    if not cs:
        raise ValueError("No C# sources found")
    for path in sorted(cs):
        rel = path.relative_to(root).as_posix()
        for line, s in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if s.lstrip().startswith("//"):
                continue
            for category, pattern in RULES.items():
                for match in re.finditer(pattern, s):
                    name = match.group(1)
                    calls[category][name] += 1
                    positions = samples[category].setdefault(name, [])
                    if len(positions) < 5:
                        positions.append(f"{rel}:{line}")
    for path in sorted(root.rglob("*.shader")):
        code = path.read_text(encoding="utf-8-sig")
        m = re.search(r'\bShader\s+"([^"]+)"', code)
        if m:
            shaders.append({"name": m.group(1), "file": path.relative_to(root).as_posix(),
                            "pass_tokens": len(re.findall(r"\bPass\s*\{", code))})
    return {"status": "heuristic; verify against compiled IL, asset metadata and runtime logs",
            "source_files": len(cs), "calls": {k: dict(v) for k,v in calls.items()},
            "locations": samples, "shaders": shaders}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--assets", type=Path, default=ASSETS)
    a = p.parse_args()
    print(json.dumps(scan(a.assets), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
