# PascalVODKA Ivy Bridge AVX1 + GTX 10 overlay

**Source-only compatibility recipe for running [PascalVODKA](https://github.com/CheatoOfficial/pascalvodka) 0.9.8 on AVX1-only Ivy Bridge CPUs (no AVX2/FMA/BMI) with NVIDIA GTX 10-series cards, including the GTX 1080 Ti, on Windows or a Proxmox/KVM passthrough VM.**

Tested on **Intel Xeon E5-2690 v2 (Ivy Bridge-EP, 10C/10T, AVX1 + SSE4.2 + F16C, no AVX2/FMA/BMI) + NVIDIA GTX 1080 Ti 11 GB** under Windows 11 26H2 in Proxmox KVM.

This repo contains **no binaries, no game files, no saves, no caches, and no proprietary SDK files**. It only contains patches, configuration templates, migration/verification scripts, and validation notes. You bring your own copy of the title and download the upstream releases yourself.

## What is in this repo

| Path | Purpose |
| --- | --- |
| `docs/INSTALL.md` | Step-by-step install on top of an official PascalVODKA 0.9.8 release |
| `docs/VALIDATION.md` | Hardware, hashes, benchmarks, crash analysis, known issues |
| `CREDITS.md` | Provenance and attribution for every upstream project and idea |
| `patches/tools-ivb-r8.patch` | R8 direct bit-equivalent AVX1 lowerings for PascalVODKA's `tools/ivb/ivb_lower.py` |
| `overlay/tools/ivb/ivb_lower.py` | Ready-to-copy modified `ivb_lower.py` (same change as the patch, for Windows users without `git apply`) |
| `config/run_pv.cmd.example` | Launcher template with the exact environment overrides used for the measurements |
| `config/settings.ini.example` | 74-option graphics/LOD configuration in PascalVODKA's current schema |
| `config/ambient-live.txt` | Ambient/light configuration (`specular=0`, `night=0.9`, avoids black ghosts/stale shadows) |
| `tools/migrate_settings.py` | Translates old Elzu/LarpCity `settings.ini` key names to PascalVODKA 0.9.8 names |
| `tools/verify_hashes.py` | Verifies the exact upstream release and workaround binaries by SHA-256 |
| `tools/check_aot_load.ps1` | Windows `LoadLibraryExW` smoke test for generated `victory-ivb-*.dll` images |

## Quick summary of what solved our setup

1. **Use PascalVODKA 0.9.8 `vodka-avx1.exe` + AOT images** generated from your own title copy with `tools\ivb\make-ivb-images.cmd`. This solved the intermittent `Error: no free page near the image` startup crash we saw with the Elzu runtime translator (9 of 28 launches) and raised native performance substantially.
2. **If 0.9.8 crashes at startup with `0xC000001D` in `d3d12.dll+0x26ba8`**, the bundled meshemu proxy contains BMI2 `shlx` and is not safe on a true AVX1-only CPU. Replace it with the older Elzu GTX10 pack v0.1 meshemu binaries and share the meshemu cache. Exact files and SHA-256 hashes are in `docs/INSTALL.md`.
3. **Migrate old Elzu `settings.ini` keys** with `tools/migrate_settings.py`. PascalVODKA silently ignores the old names (`unknown key`); after mapping, 74 of 118 options apply with zero warnings.
4. **Keep in-world pipeline workers high while lazy caches warm** (`LARP_IN_WORLD_PIPELINE_WORKERS=10`). This cut first-entry pipeline build from ~75 s to ~15 s on our VM.
5. **Optional R8 lowerer patch** adds direct AVX1 substitutes (`VPUNPCKLDQ/HDQ`→`VUNPCKLPS/HPS`, `VPUNPCKLQDQ/HQDQ`→`VUNPCKLPD/HPD`, `VPSHUFD`→`VPERMILPS`, plus an always-zero `VPXOR` fast path), increasing in-place rewrites on the title image from 71,125 to 71,287 and reducing `tramp_5b` counts.

## Measured result (same opening cutscene/boat route)

| Runtime | Native mean | Heavy ≥2500 draws | Notes |
| --- | --- | --- | --- |
| Elzu GTX10 pack v0.1 (runtime translator) | **13.68 fps** | **10.37 fps** | median 14.9, min 8.4; intermittent startup crash |
| **PascalVODKA 0.9.8 + R8 AOT, FG off** | **22.12 fps** | **19.93 fps** (min 15.6) | median 21.25, min 15.6, max 29.1; CPU ~9.2–9.35 / 10 vCPU |
| PascalVODKA 0.9.8 + R8 AOT, live 2× MVFG | 20–29 fps | ~10 fps in first shootout | F9 overlay showed **29 (58) fps** at 34.3 ms; no slow motion |

**Visual notes:** frame generation off was clean. Live 2× MVFG gave cutscene/screenshot ghosting/checkerboard artifacts, and fast aiming in the first shootout at ~10 native fps smeared/ghosted noticeably. An untested candidate tweak is lowering `LARP_FG_TURN_RESET` from `8` to `3–4` (or trying FSR 2× via F10). We kept `LARP_FG_HUDLESS=1`.

## Requirements and limits

- CPU must have **AVX1 + SSE4.2 + POPCNT + F16C** (Ivy Bridge or newer). Sandy Bridge is not supported by the AOT lowerer because the title uses F16C.
- Tested title build is **1.0.2.1** (`game_scarlett_master.exe`, SHA-256 `E95020B2FA4A721DB3DF59FDECF75621730AC559D8835252F6C3B658D5A08993`). Other builds require regenerating AOT images.
- This is a recipe for **PascalVODKA 0.9.8** (`a5fa476`). Check upstream first: if newer releases fix the meshemu proxy flags, the settings aliases, or the R8 lowerings, prefer upstream.
- The older meshemu binaries are a workaround, not a long-term fix; report/rebuild the bundled proxy without AVX2/FMA/BMI2 when possible.

## Upstream reports from this work (by 2mhx, written with DeepSeek)

- PascalVODKA hardware/fix report: https://github.com/CheatoOfficial/pascalvodka/issues/108
- AVX1 prototype + R8 validation thread: https://github.com/skuza-oss/vodka/issues/815#issuecomment-7872785284
- pascal-gtx10 compatibility report: https://github.com/cicicitroen/pascal-gtx10/issues/56
- Elzu #9 resolved/closed: https://github.com/Elzu400/larp-pascal-ivybridge/issues/9#issuecomment-7872783968
- Elzu #3 pointer: https://github.com/Elzu400/larp-pascal-ivybridge/issues/3#issuecomment-7872784503
- SandyPascal #2 closed: https://github.com/alerthw/SandyPascal/issues/2#issuecomment-7872784732
- R8 patch gist: https://gist.github.com/2mhx/67116b087266a7e20eb04a8f9cec6a6b

## License and credits

GPL-3.0-or-later, matching PascalVODKA. This overlay is a derived/companion work; every upstream author and repository is listed in [`CREDITS.md`](CREDITS.md). The R8 lowerer change is based on VICMACARRA's public R8 notes in `skuza-oss/vodka#815`; the AOT translator lineage is the `qwowoodkdjdjrrbfj` AVX1 prototype via PascalVODKA's `tools/ivb`.

Reported/assembled on behalf of GitHub user **2mhx** by **DeepSeek** (OpenCode harness, model DeepSeek V4.1 Flash).
