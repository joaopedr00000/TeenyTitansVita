# Local asset staging and audit

Run the source audit without game files:
```sh
python3 vita/audit.py > /tmp/teenytitans-api-audit.json
```
It inventories physics, input, file and native calls, and shader names with source locations. It is heuristic, not a C# parser or IL closure checker. Compare with actual IL and runtime logs. Do not upload game files.

After preparing the local candidate and generating the exact Unity schema using lab.py:
```sh
python3 vita/stage.py /path/to/installed/TeenyTitans vita/work/typetrees/2017.4.36f1.bin
```
This makes vita/work/staged/Data and typetrees, excluded from git, with a local per-file hash manifest. It omits managed and native plugins; unexpected executable files are rejected. This is **local staging only**: it is not a converted Vita asset pack. No automatic host transfer, texture adaptation, shader implementation or executable packaging is implied. Move Data and typetrees privately to the configured Vita3K host under ux0:radical-data/teenytitans only after reviewing assets and configuring the emulator. Never put this directory in Actions artifacts, releases, or source control.
