# Credits and provenance

This repository is a **source-only overlay/recipe** assembled by GitHub user
**2mhx** with **DeepSeek** (OpenCode harness, model DeepSeek V4.1 Flash) on
2026-12-19. It contains no binaries, no game files, no saves and no caches.
Nothing here grants rights to any proprietary title or runtime; you must
obtain your own game copy and upstream artifacts.

The overlay's own files (scripts, templates, documentation, the R8 lowerer
patch) are released under **GPL-3.0-or-later**, matching PascalVODKA. Third-party
projects remain under their respective licenses and retain all original
copyrights.

## Upstream projects, authors, and what was used

### CheatoOfficial/pascalvodka (PascalVODKA)

- **Repository:** https://github.com/CheatoOfficial/pascalvodka
- **License:** GPL-3.0-or-later
- **Version used:** v0.9.8, commit `a5fa476` (`VODKA-BUILD-ID:a5fa476559bd-20261219163910`)
- **What we used:**
  - `vodka-avx1.exe` legacy AVX1 runtime (`target-cpu=ivybridge`, Fat LTO)
  - `tools/ivb/` AOT translator (`aot_patch_pe.py`, `ivb_lower.py`, `exact_codes.json`, `make-ivb-images.cmd`)
  - MVFG frame generation, FSR integration, pipeline/lazy-loading environment knobs, performance overlay
  - README/AGENTS report conventions
- **Files derived here:** `overlay/tools/ivb/ivb_lower.py` (modified copy),
  `patches/tools-ivb-r8.patch` (diff against upstream v0.9.8), launcher/settings
  templates inspired by the 0.9.8 defaults and options schema.
- **Upstream copyright/license notice:** retained in the modified file and in
  the repository-root `LICENSE`.

### qwowoodkdjdjrrbfj — AVX1 prototype

- **Where shared:** https://github.com/skuza-oss/vodka/issues/815
- **License:** GPL-3.0-or-later (as stated in PascalVODKA `tools/ivb/README.md`)
- **What we used:** lineage of the AVX1 AOT translator approach adapted into
  PascalVODKA `tools/ivb`. Our `ivb_lower.py` copy inherits that work.

### VICMACARRA — VODKA-RDNA R7/R8 notes

- **Where shared:** https://github.com/skuza-oss/vodka/issues/815
- **What we used:** the R8 direct bit-equivalent AVX1 substitution list
  (`VPUNPCKLDQ/HDQ`→`VUNPCKLPS/HPS`, `VPUNPCKLQDQ/HQDQ`→`VUNPCKLPD/HPD`,
  `VPSHUFD`→`VPERMILPS`, and always-zero same-source `VPXOR` fast path).
- **Our contribution:** ported those substitutions into PascalVODKA's
  `tools/ivb/ivb_lower.py` and validated the generated AOT images on real Ivy
  Bridge-EP hardware. The patch is in `patches/tools-ivb-r8.patch` (also
  https://gist.github.com/2mhx/67116b087266a7e20eb04a8f9cec6a6b).
- **Note:** we only had the public README/notes in issue #815; no code from
  VODKA-RDNA was vendored into this repository. If any portion of the
  substitution table is considered derived from a specific licensed source,
  that source's copyright and license apply.

### Elzu400/larp-pascal-ivybridge and Elzu400/vodka-ivybridge

- **Repositories:** https://github.com/Elzu400/larp-pascal-ivybridge ,
  https://github.com/Elzu400/vodka-ivybridge
- **Version used:** Elzu GTX10 pack v0.1 (LarpCity larp v1.2.6-rc.1, upstream
  `6e1c82a2`)
- **What we used:**
  - Baseline runtime measurements and fallback install (`C:\Larp-GTX10-v0.1`)
  - Older meshemu binaries that run on AVX1-only CPUs: `bin\d3d12.dll`,
    `bin\meshemu\tools\meshemu-conv.exe`, `bin\meshemu\tools\dxcompiler.dll`
  - `meshemu` support text files (`skip.txt`, `skip-shadows.txt`, `skip-slow.txt`,
    `corner.txt`, `wave-reads-all.txt`, `batch.txt`) and shared meshemu cache
  - Original graphics `settings.ini` values that were migrated to PascalVODKA's
    key schema (`config/settings.ini.example`, `tools/migrate_settings.py`)
- **Binaries are NOT included here.** Only SHA-256 hashes and instructions are
  provided; obtain the pack from its official repository.

### cicicitroen/pascal-gtx10

- **Repository:** https://github.com/cicicitroen/pascal-gtx10
- **What we used:** GTX 10 pack / meshemu proxy lineage referenced by PascalVODKA
  and downstream packs; our compatibility report is
  https://github.com/cicicitroen/pascal-gtx10/issues/56 . Reported the older
  proxy binaries that work on AVX1-only CPUs and the newer proxy's BMI2 `shlx`
  crash. No source code copied here.

### JamieTheAnything — meshemu

- **What we used:** upstream mesh proxy/converter lineage (credited in
  PascalVODKA and pascal-gtx10 third-party notices). No source or binaries
  included here.

### larp-more-better/larp-more-better

- **Repository:** https://github.com/larp-more-better/larp-more-better
- **Version/ref:** v0.6.3, `docs/rea-cpu-handoff.md`
- **What we used:** CPU hotpath/subrender-scheduling research reference; not
  deployed in this overlay. No code copied.

### Mrsalai/kalinka

- **Repository:** https://github.com/Mrsalai/kalinka
- **Refs:** PR #1225, PR #1249
- **What we used:** research reference for descriptor/buffer hotpaths and
  in-place instruction patch ideas (`monitorx`/`mwaitx`/`insertq`); not deployed
  here. No code copied.

### AMD FidelityFX Super Resolution (FSR 3.1.6)

- **What we used:** upscaler runtime from the upstream packs (`fsr\`), run at
  0.33 scale. Not included in this repository.

### alerthw/SandyPascal

- **Repository:** https://github.com/alerthw/SandyPascal
- **What we used:** tested/reported GTX 1080 Ti black-world symptom on
  SandyPascal and closed the issue after switching to PascalVODKA 0.9.8:
  https://github.com/alerthw/SandyPascal/issues/2 . No code copied.

## AI assistance and authorship

- **DeepSeek** (OpenCode harness, model DeepSeek V4.1 Flash), speaking on behalf
  of GitHub user **2mhx**, generated the AOT test images from the user's own
  title copy, ran the A/B benchmarks, diagnosed the `d3d12.dll+0x26ba8` BMI2
  crash, ported the R8 substitutions, and wrote these files and the upstream
  reports.
- Human owner/direction/account: **2mhx**.
