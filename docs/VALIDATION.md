# Validation notes — 2026-12-19

All measurements were taken on the same VM and opening cutscene/boat route to
the first shootout, with the title build `1.0.2.1`
(`game_scarlett_master.exe`, SHA-256
`E95020B2FA4A721DB3DF59FDECF75621730AC559D8835252F6C3B658D5A08993`).
Reported on behalf of GitHub user **2mhx** by **DeepSeek** (OpenCode harness,
model DeepSeek V4.1 Flash).

## Hardware and software

- **CPU:** Intel Xeon E5-2690 v2 (Ivy Bridge-EP, 10 cores / 10 threads, AVX1 +
  SSE4.2 + POPCNT + F16C; **no AVX2/FMA/BMI1/BMI2**), QEMU/KVM Proxmox VM,
  10 vCPU pinned to host CPUs 0–9, 32 GB RAM.
- **GPU:** NVIDIA GeForce GTX 1080 Ti 11 GB PCI passthrough, driver 582.78
  (`32.0.15.8278`), single adapter.
- **OS:** Windows 11 Home 26H2, build 26300.9457.
- **Storage:** QEMU virtual disk, title and cache on the same guest volume.
- **Display/upscaling:** 1920×1080 borderless; FSR at 0.33 (`max_render=640x352`
  → 1920×1080), sharpening 0.5; `LARP_FRAME_RATE=1000`.
- **Frame generation:** off for clean native benchmarks; 2× MVFG
  (`LARP_FRAME_GENERATOR=mvfg`, `LARP_FRAME_GENERATION=2x`, `LARP_FG_HUDLESS=1`,
  `LARP_FG_TURN_RESET=8`) for live play.
- **Workers/lazy:** `LARP_LAZY_PIPELINES=1`, `LARP_PIPELINE_WORKERS=10`,
  `LARP_IN_WORLD_PIPELINE_WORKERS=10`, `LARP_KEEP_WORLD_LOAD=1`,
  `LARP_ASYNC_MESH=20`, `LARP_AGILITY=0`, `LARP_RT_MISS=1`,
  `LARP_TEXTURE_AT_CACHE=1`, `LARP_COPY_MEMO=1`, `LARP_DESCRIPTOR_STRIPES=2`,
  `LARP_SKIP_SHADOW_MESH=0`.
- **Ambient:** `LARP_AMBIENT=0.8`, `LARP_AMBIENT_ASIDE=1`,
  `LARP_AMBIENT_SPECULAR=0`, `LARP_AMBIENT_LIVE=ambient-live.txt`
  (`specular=0`, `night=0.9`, etc.).
- **Overlay:** `LARP_PERF_OVERLAY=1` (F9 cycles Off→Simple→Full).

## Builds and hashes

| Item | Size | SHA-256 |
| --- | ---: | --- |
| PascalVODKA 0.9.8 `vodka-win64.zip` | 49,992,200 | `fa944bb0d8165ba47517e721a92c25f4010f102d912cb60cd304e432e3b9f314` |
| PascalVODKA 0.9.8 `vodka-avx1.exe` (`target-cpu=ivybridge`, Fat LTO) | 30,823,424 | `abc112a116ea6344fc07155954449f27784a35a8df0a5c5396623dbe2de14acf` |
| PascalVODKA bundled `d3d12.dll` (crashes on Avx1-only CPU) | 698,880 | `51c8824d415f1932fab3f54cd512f2efafefa5f6f9fbce9e2772c84814307624` |
| Elzu GTX10 pack v0.1 `bin\d3d12.dll` (working workaround) | 685,568 | `762184d9d4a8b35fa57a68b847eb81d6404e763547a447148598ad4d85a477fb` |
| Elzu GTX10 pack v0.1 `meshemu-conv.exe` (working workaround) | 2,409,472 | `3a6f9cdef3a846788cf836f239f0793f1b0d33e9b28a66781a86e106e27c4ff8` |
| Elzu GTX10 pack v0.1 `dxcompiler.dll` | 17,986,592 | `f79943b02f73b621421b58a569fd6ee120d0023fb6bfa23844ecad6b00d6a295` |
| R8-patched title AOT image `victory-ivb-b99f876b74d4a77f.dll` | — | `9b801e0331c856baf440e3f085966e8e0deea1422d09862feacf72096e293d4d` |

Build ID: `VODKA-BUILD-ID:a5fa476559bd-20261219163910` (PascalVODKA commit
`a5fa476`). Elzu baseline runtime: GTX10 pack v0.1, LarpCity larp v1.2.6-rc.1,
upstream `6e1c82a2`; `bin\larp.exe` `b28a2db1b7395ec7443d7539b69acac34ce8092f3c31c86fbc56e78ad849550`
(tested with the local Opus-silence patch `615261cc...`).

All six generated AOT images passed Windows `LoadLibraryExW` checks in every
rebuild.

## Benchmarks

### Elzu GTX10 pack v0.1 baseline (same route)

- 90 s sample, 18 rows, 2× MVFG on: native **mean 13.68 fps**, median 14.9,
  min 8.4, max 15.8.
- Light <1500 draws: mean 14.5 fps.
- Heavy ≥2500 draws: mean **10.37 fps** (min 8.4).
- 2× MVFG off comparison: mean 13.66 fps (heavy 10.47), so FG did not cost
  meaningful native fps.
- Startup reliability: `Error: no free page near the image` (`tls.rs` near_block /
  `CodeSlab::alloc_near`) on **9 of 28** launches, including FG-off and
  successful runs without `LARP_LOG=debug` retries.

### PascalVODKA 0.9.8 + R8 AOT, frame generation OFF

60 s live sample, 16 rows:

- **Native mean 22.12 fps**, median 21.25, min 15.6, max 29.1.
- Light <1500 draws: n=1, 28.4 fps.
- Mid 1500–2500 draws: n=4, mean 26.58, median 27.95, min 21.3, max 29.1.
- Heavy ≥2500 draws: n=11, **mean 19.93 fps**, median 20.9, min **15.6**,
  max 21.8.
- CPU: 915% pre / 935% post (≈9.2–9.35 of 10 vCPU); top threads ~70–85% each.
- 5-row draw/fps buckets: draws ~2716–3991, fps 19.9–25.2.
- Earlier 24-row 2× MVFG cutscene/boat sample: mean 24.93 fps; light 29.83;
  heavy 19.79, min 17.1; CPU ~8.47–8.94 cores.

### Live play with 2× MVFG

- F9 Full overlay: **29 (58) fps** at 34.3 ms native, Render 640×352 →
  1920×1080, GPU 53%, CPU 75%, busiest thread 62%, RAM 8.8 GB,
  VRAM 5.5/9.8 GB (10.1 GB DXGI budget).
- No slow-motion through the first shootout.
- Worst shootout: native dropped to ~10 fps (never below), displayed ~20.
- Main visual complaint: fast-motion **MVFG ghosting/smearing** in the
  shootout, plus cutscene/screenshot ghosting/checkerboard artifacts.
  Frame generation off was visually clean.
- Untested candidate mitigations: `LARP_FG_TURN_RESET=3` or `4` (currently 8;
  at ~10 native fps, 8°/frame allows ~80°/s before reset vs ~30°/s at 3°), or
  FSR 2× generator via F10. Keep `LARP_FG_HUDLESS=1` if it helps.

## R8 lowerer patch

Based on VICMACARRA's R8 notes in
[skuza-oss/vodka#815](https://github.com/skuza-oss/vodka/issues/815), added to
`tools/ivb/ivb_lower.py`:

- `VEX_VPUNPCKLDQ/HDQ_YMM` → `VUNPCKLPS/HPS_YMM` (bit-identical dword interleave)
- `VEX_VPUNPCKLQDQ/HQDQ_YMM` → `VUNPCKLPD/HPD_YMM` (bit-identical qword interleave)
- `VEX_VPSHUFD_YMM_IMM8` → `VEX_VPERMILPS_YMM_IMM8` (in-lane dword shuffle)
- Always-zero same-source `VPCMPGT*` / `VPSUB*` / `VPANDN` / `VPXOR` YMM →
  VEX.128 `VPXOR` (VEX zeroes the upper half of the destination YMM)

Generated image statistics:

| Image | Metric | Upstream 0.9.8 | R8-patched |
| --- | --- | ---: | ---: |
| Title image | in-place | 71,125 | **71,287 (+162)** |
| Title image | `tramp_5b` | 315,415 | **315,372** |
| Title image | `pair_fwd` / `pair_bwd` | 9,640 / 40 | 9,577 / 40 |
| Title image | `.ivb` section | 15.10 MiB | **15.09 MiB** |
| libHttpClient | in-place | 481 | **548 (+67)** |
| libHttpClient | `tramp_5b` | 1,502 | **1,435** |
| libHttpClient | `.ivb` section | 0.18 MiB | **0.17 MiB** |

`merge_prev_tramp=8`, `dual_tramp=1` unchanged. All six images loaded with
`LoadLibraryExW=OK`; the live game ran stably for hours with these images.
Patch: `patches/tools-ivb-r8.patch` and
https://gist.github.com/2mhx/67116b087266a7e20eb04a8f9cec6a6b

## Bundled meshemu `d3d12.dll` crash analysis

Stock 0.9.8 `third-party/meshemu/d3d12.dll` (698,880 bytes, SHA-256
`51c8824d...`):

- Startup abort: `unhandled exception 0xc000001d at d3d12.dll+0x26ba8 (code c4 c2 f9 f7 c0 48 3b d0 0f 87 be 01 00 00 48)`.
- RVA `0x26ba8` is in `.text` (VA `0x1000`, raw offset `0x400` → file offset
  `0x25fa8`). iced-x86 decodes `c4 c2 f9 f7 c0` as `shlx rax,r8,rax` (BMI2,
  invalid on Ivy Bridge without BMI2), followed by `cmp rdx,rax; ja ...`.
- Binary scan found **82 unsupported instruction sites** in that proxy:
  43 AVX2, 28 BMI2, 9 FMA, 2 LZCNT.
- README says it was built from pascal-gtx10 `00422be9` without `/arch:AVX2`;
  the observed binary still contains unsupported instructions on the hot/startup
  path, so the binary or build flags do not match the legacy-CPU claim.
- Workaround: older Elzu GTX10 pack v0.1 binaries listed above, reused meshemu
  cache via directory junction, plus the support text files. With those, PV ran
  for hours through gameplay.
- Suggested upstream fix: truly AVX1/SSE4.2-only rebuild (or CPUID dispatch for
  BMI2 `shlx`/`shrx` and AVX2/FMA paths) and an automated binary instruction
  scan before release.

## Settings-key migration

PascalVODKA 0.9.8 uses renamed settings keys relative to old Elzu/pack configs.
Old keys produce `unknown key` warnings and are ignored. Mapping the 21 renamed
keys in `tools/migrate_settings.py` yields **74 of 118 options set, zero
unknown-key warnings**. See `docs/INSTALL.md` for the table.

## Runtime log indicators observed

```text
larp_loader::windows: loading AOT Ivy Bridge translated module path=...\cache\images\victory-ivb-b99f876b74d4a77f.dll
larp_gpu::pipeline::make: pipelines: selective startup for lazy compilation drawn=2814
larp_gpu::pipeline::make: host pipeline workers: started workers=2 while_held=10 logical=10 ram_gib=Some(31) avail_phys_mb=Some(27647)
larp_gpu::pipeline::make: host pipeline workers: in-world concurrency cap in_world_cap=10 logical=10
larp_gpu::list::thin: deferred lists: ... threads=5 early_priority=true largest_first=true priority="demand_above_normal"
vodka::subrender: recording threads: 6 ..., async compute off
vodka::subrender: subrender LPT: mode=Dynamic wave_lpt=true dyn_pop=true workers=6 lighting_boost=true rt_p78_boost=true
larp_gpu::host: 26.5 fps, 37.7 ms/frame (15.2 ms preparing: copies 2.8 ms 0.3 MB; ... 1449 draws/frame; ...)
larp_gpu::host: 23.0 fps, 43.4 ms/frame (19.7 ms preparing: copies 4.5 ms 0.5 MB; ... 2998 draws/frame; ...)
larp_gpu::dlssfg: MVFG frame generation: on, 1 generated to each frame of the title (2x) generated_each=1
```

## Known limitations of this recipe

- The AOT translator targets **Ivy Bridge** (AVX1 + SSE4.2 + POPCNT + F16C);
  Sandy Bridge lacks F16C and is not supported.
- AOT images are build-specific. Regenerate them for your title build.
- The older meshemu binaries are a compatibility fallback; newer proxies may
  include fixes absent from the old ones. Prefer an upstream AVX1-clean proxy
  when available.
- Lazy pipeline cache warming is expensive on first entry; keep worker counts
  high during warm-up, then tune down if desired.
- 2× MVFG ghosting at ~10 native fps is a visual tradeoff; FG off is clean.
  The ghosting tweak (`LARP_FG_TURN_RESET=3/4`) was **not** tested by us.
- Source-only overlay: no binaries/game assets are hosted here, and hashes
  are provided only so users can verify their own official downloads.
