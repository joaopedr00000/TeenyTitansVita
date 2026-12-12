# TeenyTitansVita — experimental bring-up (B000)

**NOT A PLAYABLE PORT.** No game VPK, emulator result, or hardware benchmark has been established. Upstream Windows project stays intact. No releases should be made at this stage.

## Chosen route

Use a legally obtained copy of Teeny Titans 1.2.7 and the original TheTeenyRecomp v1.1 installer to produce a local Windows Mono player folder. Its `TeenyTitans_Data/Managed` contains the recovered code already compiled to IL, avoiding both the ARM64 Android binary and an installed Unity editor. Do not upload the installed game, APK, OBB, DLLs, extracted assets or compiled game VPK. Upstream MIT terms exclude game-derived C#; see root LICENSE and README. This new lab adds only original tooling.

Radical is pinned in dependencies.json. Its direct-Mono pipeline is demonstrated with Unity 6, **not Unity 2017.4.36f1**; support for the old serialized layout, icalls, shaders and BCL is unknown. dn2cpp is its only Vita AOT backend.

## Local prerequisites

Python 3.11+, git, the user's local installed PC copy, Mono/compiler and Mono.Cecil as specified by Radical, .NET 11 matching the pinned dn2cpp, Docker/VitaSDK build host over SSH, and headless Vita3K with legally obtained firmware. See Radical's docs/local-config.md. No Unity editor installation for this route. No hosted CI uploads of original game data.

```sh
git clone https://github.com/xob0t/radical.git radical
git -C radical checkout --detach 034fb1d62d6c2940449c0c521c55862f0644258c
python3 -m unittest discover -s vita/tests -v
python3 vita/prepare.py /path/to/installed/TeenyTitans --write-candidate
python3 vita/lab.py schema --radical ./radical --game /path/to/installed/TeenyTitans
python3 vita/lab.py recover --radical ./radical --game /path/to/installed/TeenyTitans
```

On each successful stage run repair, link, il2cpp, package and vpk separately with the same arguments. Set the toolchain paths via options where necessary. Follow the pinned Radical docs for dn2cpp patch, .NET, UnityPy/tpk_ar, Mono.Cecil and local host config. Candidate roots are preliminary; use --root-assembly NAME with prepare.py only after inspecting dependencies. The pack pins local SHA-256 identities, **not an upstream-approved build**. No release approval is implied. The game code and Unity data may require additional repair rules or engine patches; do not bypass errors.

For emulation, stage the local PC game's Data (excluding Managed and native code) and the exact generated typetree schema via the configured private host, to ux0:radical-data/teenytitans/Data and sibling typetrees. Staging/texture conversion and shader bindings are not implemented by this lab yet. Invoke lab.py emu only after these are established. Read logs and screenshots; successful exit alone does not prove correct visuals/gameplay.

## Research / open blockers

- [Original port process](https://github.com/eliads144hz/TheTeenyRecomp/blob/main/PROCESS.md): 894 C# files, ~125k lines; tk2d, TMP, DOTween, JSON and custom shaders. Original Android is ARM64; PC uses Mono.
- [Radical game packs](https://github.com/xob0t/radical/blob/034fb1d62d6c2940449c0c521c55862f0644258c/docs/game-pack.md): mono pack, hash identity, replacement and repair passes.
- [Radical Vita target](https://github.com/xob0t/radical/blob/034fb1d62d6c2940449c0c521c55862f0644258c/docs/vita-game.md): ARMv7, local SSH host, safe extended memory, verified emulator exit.
- [Shaders](https://github.com/xob0t/radical/blob/034fb1d62d6c2940449c0c521c55862f0644258c/docs/vita-shaders.md): custom passes require Cg/GXP; missing programs render nothing. Recreate Toon, tk2d, TMP, mask/stencil, glow variants based on captures, not guessed blanket substitutes.
- [AOT](https://github.com/xob0t/radical/blob/034fb1d62d6c2940449c0c521c55862f0644258c/docs/aot-runtime.md): upstream-pinned dn2cpp and patch, reflection roots, GC.
- [Rubinite](https://github.com/xob0t/rubinite-radical): direct-Mono precedent, not proof of 2017 compatibility.
- Audit Physics/Physics2D separately; city interaction can need 3D raycasts/colliders. Verify legacy animation, mesh skinning, serialized field and script references, touch mapping, platform-specific services and video. Preserve gameplay and saves; do not stub required methods to hide errors.

## Test gates

See TEST-MATRIX.md. Start with correct boot and rendering, then gameplay, then performance. No forced overclock, default 960x544, CapUnlocker optional only after measuring and validating thread safety. Do not label B000 as game-test-ready.
