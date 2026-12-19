#!/usr/bin/env python3
"""Verify SHA-256 hashes of official PascalVODKA 0.9.8 / Elzu workaround files.

Examples:
  python verify_hashes.py --pv-zip C:\\path\\vodka-win64.zip
  python verify_hashes.py --pv-dir C:\\PV098
  python verify_hashes.py --pv-dir C:\\PV098 \
      --elzu-d3d12 C:\\Larp-GTX10-v0.1\\bin\\d3d12.dll \
      --elzu-meshemu-tools C:\\Larp-GTX10-v0.1\\bin\\meshemu\\tools

Exit code 0 when all checked files match, 1 otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from pathlib import Path

KNOWN = {
    "pv_zip": ("fa944bb0d8165ba47517e721a92c25f4010f102d912cb60cd304e432e3b9f314", 49_992_200),
    "pv_avx1_exe": ("abc112a116ea6344fc07155954449f27784a35a8df0a5c5396623dbe2de14acf", 30_823_424),
    "pv_bundled_d3d12": ("51c8824d415f1932fab3f54cd512f2efafefa5f6f9fbce9e2772c84814307624", 698_880),
    "elzu_d3d12": ("762184d9d4a8b35fa57a68b847eb81d6404e763547a447148598ad4d85a477fb", 685_568),
    "elzu_meshemu_conv": ("3a6f9cdef3a846788cf836f239f0793f1b0d33e9b28a66781a86e106e27c4ff8", 2_409_472),
    "elzu_dxcompiler": ("f79943b02f73b621421b58a569fd6ee120d0023fb6bfa23844ecad6b00d6a295", 17_986_592),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def check(label: str, path: Path, matches: list[tuple[str, str, int]]) -> bool:
    if not path.exists():
        print(f"MISSING  {label}: {path}")
        return False
    size = path.stat().st_size
    digest = sha256(path)
    for name, expected_hex, expected_size in matches:
        if digest == expected_hex:
            ok = size == expected_size
            print(f"OK       {label}: {path}  [{name}, {size} bytes]" + ("" if ok else "  (size mismatch!)"))
            return ok
    got = ", ".join(f"{n} (sha={e[:12]}..., size={s})" for n, e, s in matches)
    print(f"MISMATCH {label}: {path}  sha={digest} size={size}; expected {got}")
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pv-zip", type=Path, help="path to official vodka-win64.zip v0.9.8")
    ap.add_argument("--pv-dir", type=Path, help="extracted PascalVODKA root (e.g. C:\\PV098)")
    ap.add_argument("--elzu-d3d12", type=Path, help="Elzu GTX10 pack bin\\d3d12.dll")
    ap.add_argument("--elzu-meshemu-tools", type=Path, help="Elzu GTX10 pack bin\\meshemu\\tools directory")
    args = ap.parse_args(argv)

    if not any([args.pv_zip, args.pv_dir, args.elzu_d3d12, args.elzu_meshemu_tools]):
        ap.print_help()
        return 2

    ok = True
    if args.pv_zip:
        ok &= check("PV release zip", args.pv_zip, [("pv_zip",) + KNOWN["pv_zip"]])
    if args.pv_dir:
        root = args.pv_dir
        ok &= check("PV vodka-avx1.exe", root / "vodka-avx1.exe", [("pv_avx1_exe",) + KNOWN["pv_avx1_exe"]])
        # d3d12.dll is either the stock 0.9.8 proxy or the workaround replacement.
        d3d12 = root / "d3d12.dll"
        both = [
            ("pv_bundled_d3d12",) + KNOWN["pv_bundled_d3d12"],
            ("elzu_d3d12_workaround",) + KNOWN["elzu_d3d12"],
        ]
        ok &= check("PV d3d12.dll", d3d12, both)
        if d3d12.exists() and sha256(d3d12) == KNOWN["elzu_d3d12"][0]:
            print("INFO     d3d12.dll is the older Elzu workaround (not the stock 0.9.8 proxy).")
        elif d3d12.exists() and sha256(d3d12) == KNOWN["pv_bundled_d3d12"][0]:
            print("WARN     d3d12.dll is the stock 0.9.8 proxy, which crashes on AVX1-only CPUs.")
        # meshemu-conv/dxcompiler in PV may also be stock or workaround; report either.
        conv = root / "meshemu" / "tools" / "meshemu-conv.exe"
        if conv.exists():
            if sha256(conv) == KNOWN["elzu_meshemu_conv"][0]:
                print(f"OK       PV meshemu-conv.exe is the older Elzu workaround ({conv.stat().st_size} bytes)")
            else:
                print(f"INFO     PV meshemu-conv.exe differs from older Elzu workaround (sha={sha256(conv)}, size={conv.stat().st_size})")
        else:
            print(f"MISSING  PV meshemu-conv.exe: {conv}")
            ok = False
        dxc = root / "meshemu" / "tools" / "dxcompiler.dll"
        ok &= check("PV dxcompiler.dll", dxc, [("elzu_dxcompiler",) + KNOWN["elzu_dxcompiler"]])
        images = root / "cache" / "images"
        if images.is_dir():
            n = len(list(images.glob("victory-ivb-*.dll")))
            print(f"INFO     AOT images in {images}: {n} (expected 6)")
        else:
            print(f"MISSING  AOT image dir: {images}")
            ok = False
    if args.elzu_d3d12:
        ok &= check("Elzu d3d12.dll", args.elzu_d3d12, [("elzu_d3d12",) + KNOWN["elzu_d3d12"]])
    if args.elzu_meshemu_tools:
        tools = args.elzu_meshemu_tools
        ok &= check("Elzu meshemu-conv.exe", tools / "meshemu-conv.exe", [("elzu_meshemu_conv",) + KNOWN["elzu_meshemu_conv"]])
        ok &= check("Elzu dxcompiler.dll", tools / "dxcompiler.dll", [("elzu_dxcompiler",) + KNOWN["elzu_dxcompiler"]])

    print("RESULT: ALL CHECKED FILES MATCH" if ok else "RESULT: ONE OR MORE CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
