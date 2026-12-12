# Qualification gates (all pending unless a real log proves otherwise)

| Gate | Evidence required | Status |
|---|---|---|
| G0 synthetic tool tests | unittest output; malformed inputs rejected | pending |
| G1 native runtime probe | VPK with nonempty eboot; compiler log and commit | pending |
| G2 input identity | local inventory + exact 2017.4.36f1 schema + approved dependency review | blocked: private game input |
| G3 IL/AOT | recover/repair/link/il2cpp/package provenance, no unresolved required methods | pending |
| G4 game boot | real game VPK, Vita3K matching run ID and exit 0, screenshots of title | pending |
| G5 city | movement, touch, map, dialogue, day/night, shop | pending |
| G6 combat | battle start/end, animations, abilities, tournaments, rewards | pending |
| G7 save | save/reload, language, suspend/resume, offline boot | pending |
| G8 hardware | cold boot and at least 30 min representative routes, no crashes or data corruption | pending |
| G9 release | two-hour soak, repeatable build, asset ownership check, no game files published | pending |

## Performance lab after functional gate
Use Radical frames.py/spikes.py on each run; compare 3 runs per scene on actual Vita. Record CPU/GPU wait/GC/heap/CDRAM and 1% low, p50/p99 frame time, missed vblanks; do not interpret emulator FPS as device FPS. Baseline stock clocks and default affinity, 960x544. Candidate A/B: stock scheduler vs measured worker affinity, GC slice 1/3/5ms, compressed texture substitutions, shader precompile, LTO on/off; PGO only with representative traces and toolchain support. CapUnlocker optional separate test with fallback, no blanket thread migration or forced OC. Goals 30 FPS stable, 60 if supported. Fail on crashes, missing rendering, invalid save, or required icall stubs. No numerical results are currently claimed.
