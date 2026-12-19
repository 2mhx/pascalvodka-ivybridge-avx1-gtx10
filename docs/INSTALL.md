# Install on Ivy Bridge (AVX1-only) + GTX 10

This walks through reproducing our working setup. It assumes **Windows 11**
and a **clean PascalVODKA 0.9.8 install**; keep your existing Elzu install
untouched so you can fall back and so you can copy the older meshemu binaries.

Paths below use `C:\PV098` and `C:\Larp-GTX10-v0.1` as examples; adjust them
if yours differ.

## 0. Requirements

- CPU with **AVX1 + SSE4.2 + POPCNT + F16C** (Ivy Bridge or newer). Sandy Bridge
  is not supported by the AOT translator.
- Your own copy of the title, build **1.0.2.1** (`game_scarlett_master.exe`
  SHA-256 `E95020B2FA4A721DB3DF59FDECF75621730AC559D8835252F6C3B658D5A08993`).
  Other builds need translator changes.
- NVIDIA GTX 10-series GPU (tested on GTX 1080 Ti 11 GB, driver 582.78).
- Optional: Python 3.12 to regenerate AOT images locally with `tools\ivb`.

## 1. Get PascalVODKA 0.9.8 and verify it

Download the official `vodka-win64.zip` from
[CheatoOfficial/pascalvodka](https://github.com/CheatoOfficial/pascalvodka)
release **v0.9.8** (commit `a5fa476`), then verify its hash before extracting:

```bat
certutil -hashfile C:\path\to\vodka-win64.zip SHA256
```

Expected SHA-256:

```text
fa944bb0d8165ba47517e721a92c25f4010f102d912cb60cd304e432e3b9f314
```

The zip is 49,992,200 bytes. Extract it to `C:\PV098`. Check
`vodka-avx1.exe` (30,823,424 bytes):

```text
abc112a116ea6344fc07155954449f27784a35a8df0a5c5396623dbe2de14acf
```

You can also run `tools\verify_hashes.py --pv-zip <zip> --pv-dir C:\PV098`.

**Do not launch the stock 0.9.8 `d3d12.dll` on a real AVX1-only CPU until you
have read step 3.** On our Xeon it crashes with `0xC000001D` at
`d3d12.dll+0x26ba8` (BMI2 `shlx rax,r8,rax`).

## 2. Generate AOT images from your own title copy

Install the translator's Python dependency (from the extracted PV root):

```bat
py -3.12 -m pip install --user -r C:\PV098\tools\ivb\requirements.txt
```

Optional but recommended: apply the R8 lowerer patch first.

- **Easy way (copy whole file):** copy `overlay\tools\ivb\ivb_lower.py` from
  this repo over `C:\PV098\tools\ivb\ivb_lower.py` (back it up first).
- **Patch way (from the extracted PV folder, with Git):**
  ```bat
  git apply --unsafe-paths --directory=. C:\path\to\tools-ivb-r8.patch
  ```
  If you are not inside a Git work tree, initialize a temporary one or use
  your favorite patch tool on `patches/tools-ivb-r8.patch`.

Then build all six images from the folder containing the title executable:

```bat
C:\PV098\tools\ivb\make-ivb-images.cmd "C:\Games\GTA.6.Recomp-InsaneRamZes\Game" "C:\PV098\cache\images"
```

If your package includes a prepared directory, `--prepared-dir` is optional;
the translator prepares images itself otherwise. This is CPU-heavy and takes
roughly ~30 s per image on a fast host; the title image `.ivb` section is
about 15 MiB.

Verify every generated DLL loads on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File tools\check_aot_load.ps1 -ImageDir C:\PV098\cache\images
```

Expected output is `LOADCHECK victory-ivb-....dll ok=True err=0` for all six.

With the R8 patch on the tested title build, our title image stats were:
`tramp_5b=315372`, `inplace=71287`, `.ivb=15.09 MiB` (upstream without R8:
`tramp_5b=315415`, `inplace=71125`, `.ivb=15.10 MiB`).

## 3. Replace the meshemu proxy if startup crashes with 0xC000001D

**Symptom:** instant exit before the menu, log contains:

```text
unhandled exception 0xc000001d at d3d12.dll+0x26ba8
(code c4 c2 f9 f7 c0 48 3b d0 0f 87 be 01 00 00 48)
```

`c4 c2 f9 f7 c0` is `shlx rax,r8,rax` (BMI2), unsupported on Ivy Bridge.
The stock 0.9.8 `d3d12.dll` (698,880 bytes, SHA-256
`51c8824d415f1932fab3f54cd512f2efafefa5f6f9fbce9e2772c84814307624`) has 82
unsupported instruction sites (43 AVX2, 28 BMI2, 9 FMA, 2 LZCNT). Upstream
should rebuild it truly AVX1-safe; until then, use the older Elzu GTX10 pack
v0.1 binaries that worked for us.

Get the Elzu GTX10 pack v0.1 from
[Elzu400/larp-pascal-ivybridge](https://github.com/Elzu400/larp-pascal-ivybridge)
(installed in our example at `C:\Larp-GTX10-v0.1`). Verify the three files:

| File in Elzu pack | Size | SHA-256 |
| --- | ---: | --- |
| `bin\d3d12.dll` | 685,568 | `762184d9d4a8b35fa57a68b847eb81d6404e763547a447148598ad4d85a477fb` |
| `bin\meshemu\tools\meshemu-conv.exe` | 2,409,472 | `3a6f9cdef3a846788cf836f239f0793f1b0d33e9b28a66781a86e106e27c4ff8` |
| `bin\meshemu\tools\dxcompiler.dll` | 17,986,592 | `f79943b02f73b621421b58a569fd6ee120d0023fb6bfa23844ecad6b00d6a295` |

```bat
py -3.12 tools\verify_hashes.py --pv-dir C:\PV098 --elzu-d3d12 C:\Larp-GTX10-v0.1\bin\d3d12.dll --elzu-meshemu-tools C:\Larp-GTX10-v0.1\bin\meshemu\tools
```

Back up the stock 0.9.8 files (we kept them as `*.pv098`) and copy the
older binaries into place:

```bat
copy /Y C:\PV098\d3d12.dll C:\PV098\d3d12.dll.pv098
copy /Y C:\PV098\meshemu\tools\meshemu-conv.exe C:\PV098\meshemu\tools\meshemu-conv.exe.pv098
copy /Y C:\PV098\meshemu\tools\dxcompiler.dll C:\PV098\meshemu\tools\dxcompiler.dll.pv098

copy /Y C:\Larp-GTX10-v0.1\bin\d3d12.dll C:\PV098\d3d12.dll
copy /Y C:\Larp-GTX10-v0.1\bin\meshemu\tools\meshemu-conv.exe C:\PV098\meshemu\tools\
copy /Y C:\Larp-GTX10-v0.1\bin\meshemu\tools\dxcompiler.dll C:\PV098\meshemu\tools\
```

Copy the mesh support text files from `C:\Larp-GTX10-v0.1\bin\meshemu` into
`C:\PV098\meshemu`:

```bat
for %F in (skip.txt skip-shadows.txt skip-slow.txt corner.txt wave-reads-all.txt batch.txt) do copy /Y "C:\Larp-GTX10-v0.1\bin\meshemu\%F" "C:\PV098\meshemu\"
```

Share the Elzu meshemu cache instead of rebuilding it. From an **Administrator**
cmd, with `C:\PV098\meshemu\cache` not already present as a directory:

```bat
mklink /J C:\PV098\meshemu\cache C:\Larp-GTX10-v0.1\bin\meshemu\cache
```

If a fresh `C:\PV098\meshemu\cache` empty folder already exists, remove that
empty folder first (never delete the Elzu cache directory itself), then create
the junction. Verify with `dir C:\PV098\meshemu`.

## 4. Migrate settings and ambient config

You can either start from our exact example or migrate an existing Elzu
`settings.ini`:

```bat
copy C:\PV098\data\<profile-id>\settings.ini C:\PV098\data\<profile-id>\settings.ini.bak-oldkeys
py -3.12 tools\migrate_settings.py C:\PV098\data\<profile-id>\settings.ini.bak-oldkeys C:\PV098\data\<profile-id>\settings.ini
```

Or copy `config\settings.ini.example` into the active profile's `settings.ini`.
Run once first if you do not know the profile folder under `C:\PV098\data\`
(ours is `7952987A`).

Mapped old keys (the ones PV 0.9.8 otherwise logs as `unknown key` and ignores):

| Old Elzu/pack key | PascalVODKA 0.9.8 key |
| --- | --- |
| `object_detail_distance` | `lod_scale` |
| `texture_upgrades_a_frame` | `max_tex_upgrades_per_frame` |
| `texture_distance_all` | `tex_lod_scale_global` |
| `texture_distance_high_mat` | `tex_lod_scale_mat_high` |
| `texture_distance_medium_mat` | `tex_lod_scale_mat_med` |
| `texture_distance_low_mat` | `tex_lod_scale_mat_low` |
| `texture_distance_buildings` | `tex_lod_scale_buildings` |
| `texture_distance_objects` | `tex_lod_scale_objects` |
| `texture_distance_hd_models` | `tex_lod_scale_hd` |
| `texture_distance_lone_hd` | `tex_lod_scale_orphan_hd` |
| `texture_distance_distant` | `tex_lod_scale_lod` |
| `texture_distance_far_1` | `tex_lod_scale_slod1` |
| `texture_distance_far_2` | `tex_lod_scale_slod2` |
| `texture_distance_far_3` | `tex_lod_scale_slod3` |
| `texture_distance_far_4` | `tex_lod_scale_slod4` |
| `texture_level_bias` | `manual_mip_bias` |
| `people_texture_limit` | `ped_max_texture_quality` |
| `people_props_texture_limit` | `ped_prop_max_texture_quality` |
| `vehicle_texture_limit` | `vehicle_max_texture_quality` |
| `weapon_texture_limit` | `weapon_max_texture_quality` |
| `decoration_texture_shift` | `decoration_resolution_shift` |

Copy the ambient file and point the launcher at it:

```bat
copy config\ambient-live.txt C:\PV098\ambient-live.txt
```

## 5. Launch with the tested configuration

Copy `config\run_pv.cmd.example` to `C:\PV098\run_pv.cmd` and edit
`GAME_EXE` to point at your title executable (and `PV_ROOT` if not `C:\PV098`).
Start it from a console so you can read `C:\PV098\logs\pv-console.log`:

```bat
C:\PV098\run_pv.cmd
```

Notes:

- At the first menu, press **Enter** (our automation did this via a helper);
  then load a profile as usual.
- `LARP_PERF_OVERLAY=1` enables the FPS panel. **F9** cycles
  `Off → Simple → Full`; the Full panel shows native `fps (generated fps)`.
- For clean native benchmarking use `LARP_FRAME_GENERATION=off`; for live play
  we used `2x` + `LARP_FRAME_GENERATOR=mvfg`.
- `LARP_PIPELINE_WORKERS=10` and `LARP_IN_WORLD_PIPELINE_WORKERS=10` matter when
  `LARP_LAZY_PIPELINES=1` has to build/load ~900 pipelines on first world entry.
  With 2 workers that took ~75 s on our 10-vCPU VM; with 10 it took ~15 s.
  Once your cache is fully warm you can experiment with lower steady-state caps.
- Frame generation off avoids MVFG ghosting/checkerboard artifacts. With 2×
  MVFG, fast aiming at ~10 native fps ghosts/smears; try
  `LARP_FG_TURN_RESET=3` or `4` instead of `8`, or FSR 2× via F10, and compare.

## 6. Optional: quick sanity checks

- `C:\PV098\logs\pv-console.log` should contain `loading AOT Ivy Bridge
  translated module` lines for the `victory-ivb-*.dll` images, no `unknown key`
  warnings, and `MVFG frame generation: on ... (2x)` if using 2× MVFG.
- Run `tools\verify_hashes.py --pv-dir C:\PV098 --pv-zip <zip>` to confirm
  which proxy version is currently installed.
- Keep `C:\PV098` separate from your Elzu folder. We never modified the Elzu
  install except creating the cache junction from PV into it.
