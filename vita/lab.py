#!/usr/bin/env python3
"""Pinned Radical orchestration. No game upload; no silent bypasses."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from prepare import HERE, LOCK, inventory, manifest

def run(cmd, cwd=None):
    print("+", subprocess.list2cmdline([str(x) for x in cmd]), flush=True)
    subprocess.run([str(x) for x in cmd], cwd=cwd, check=True)

def capture(cmd):
    return subprocess.check_output([str(x) for x in cmd], text=True).strip()

def validate_radical(radical):
    expected = LOCK["radical"]
    head = capture(["git", "-C", radical, "rev-parse", "HEAD"])
    if head != expected["commit"]:
        raise ValueError("Radical checkout must match " + expected["commit"])
    if capture(["git", "-C", radical, "status", "--porcelain", "--untracked-files=no"]):
        raise ValueError("Radical tracked checkout has local changes")
    api = json.loads((radical / "tools/api.json").read_text())
    for key in ("pipeline", "vita_target"):
        if api[key] != expected[key]:
            raise ValueError("Radical API mismatch: " + key)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["schema", "recover", "repair", "link", "il2cpp", "package", "vpk", "emu"])
    p.add_argument("--radical", type=Path, required=True)
    p.add_argument("--game", type=Path, required=True)
    p.add_argument("--dn2cpp", type=Path)
    p.add_argument("--dotnet", type=Path)
    p.add_argument("--cecil", type=Path)
    p.add_argument("--frames", type=int, default=600)
    p.add_argument("--seconds", type=int, default=180)
    a = p.parse_args()
    radical, game = a.radical.resolve(), a.game.resolve()
    work = HERE / "work"
    pack = work / "pack/game-pack.json"
    try:
        validate_radical(radical)
        saved = json.loads(pack.read_text())
        report = inventory(game, [item["name"] for item in saved["assemblies"]])
        if manifest(report) != saved:
            raise ValueError("Game/pack changed. Inspect and regenerate the local candidate.")
        if a.frames <= 0 or a.seconds <= 0:
            raise ValueError("Frames and seconds must be positive")
        if os.environ.get("RADICAL_DN2CPP_UNPINNED") == "1":
            raise ValueError("Unpinned backend forbidden in baseline")
        if a.stage == "schema":
            run([sys.executable, "-I", radical / "tools/typetrees/gen_schema.py",
                 LOCK["unity_version"], "--out", work / "typetrees"])
            return
        if a.stage == "emu":
            vpk = work / "pipeline/recovered-build/armv7-dn2cpp/vpk/radical_vita_game.vpk"
            if not vpk.is_file():
                raise ValueError("No built game VPK")
            run(["bash", radical / "tools/recovered/vita_emu.sh", "--vpk", vpk,
                 "--out", work / "emu", "--frames", a.frames, "--seconds", a.seconds,
                 "--env", "RADICAL_RENDER_SHOT=60,300,599"], cwd=radical)
            return
        run([sys.executable, "-I", radical / "tools/recovered/pack.py", pack.parent])
        cmd = [sys.executable, "-I", radical / "tools/recovered/build.py", "--pack", pack.parent,
               "--work", work / "pipeline", "--game", game, "--arch", "armv7", "--backend", "dn2cpp"]
        for key in ("dn2cpp", "dotnet", "cecil"):
            value = getattr(a, key)
            if value:
                cmd.extend(["--" + key, value.resolve()])
        run(cmd + [a.stage], cwd=radical)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        p.exit(2, "BLOCKED: " + str(exc) + "\n")

if __name__ == "__main__":
    main()
