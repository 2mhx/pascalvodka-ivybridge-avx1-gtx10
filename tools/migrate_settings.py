#!/usr/bin/env python3
"""Migrate old Elzu/LarpCity-pack settings.ini keys to PascalVODKA 0.9.8 names.

Usage:
    python migrate_settings.py OLD_SETTINGS.ini NEW_SETTINGS.ini

The script preserves comments and all other lines/values. It refuses to write
to the same path as the input; make a backup first if you want to replace the
original file.
"""
from __future__ import annotations

import argparse
import re
import sys

OLD_TO_NEW = {
    "object_detail_distance": "lod_scale",
    "texture_upgrades_a_frame": "max_tex_upgrades_per_frame",
    "texture_distance_all": "tex_lod_scale_global",
    "texture_distance_high_mat": "tex_lod_scale_mat_high",
    "texture_distance_medium_mat": "tex_lod_scale_mat_med",
    "texture_distance_low_mat": "tex_lod_scale_mat_low",
    "texture_distance_buildings": "tex_lod_scale_buildings",
    "texture_distance_objects": "tex_lod_scale_objects",
    "texture_distance_hd_models": "tex_lod_scale_hd",
    "texture_distance_lone_hd": "tex_lod_scale_orphan_hd",
    "texture_distance_distant": "tex_lod_scale_lod",
    "texture_distance_far_1": "tex_lod_scale_slod1",
    "texture_distance_far_2": "tex_lod_scale_slod2",
    "texture_distance_far_3": "tex_lod_scale_slod3",
    "texture_distance_far_4": "tex_lod_scale_slod4",
    "texture_level_bias": "manual_mip_bias",
    "people_texture_limit": "ped_max_texture_quality",
    "people_props_texture_limit": "ped_prop_max_texture_quality",
    "vehicle_texture_limit": "vehicle_max_texture_quality",
    "weapon_texture_limit": "weapon_max_texture_quality",
    "decoration_texture_shift": "decoration_resolution_shift",
}

LINE_RE = re.compile(r"^(\s*)([A-Za-z0-9_]+)(\s*=\s*)(.*)$")


def migrate(text: str) -> tuple[str, int, list[str]]:
    out: list[str] = []
    mapped = 0
    seen_old: list[str] = []
    for line in text.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith((";", "#")):
            out.append(line)
            continue
        m = LINE_RE.match(line.rstrip("\r\n"))
        if not m:
            out.append(line)
            continue
        indent, key, sep, value = m.groups()
        newline = line[len(line.rstrip("\r\n")):]
        if key in OLD_TO_NEW:
            new_key = OLD_TO_NEW[key]
            seen_old.append(f"{key} -> {new_key}")
            mapped += 1
            key = new_key
        out.append(f"{indent}{key}{sep}{value}{newline}")
    return "".join(out), mapped, seen_old


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="existing/old settings.ini")
    ap.add_argument("output", help="output path for PascalVODKA settings.ini")
    args = ap.parse_args(argv)

    if args.input == args.output:
        print("error: input and output must be different files (back up first)", file=sys.stderr)
        return 2
    try:
        with open(args.input, "r", encoding="utf-8-sig", newline="") as f:
            text = f.read()
    except OSError as exc:
        print(f"error: cannot read {args.input}: {exc}", file=sys.stderr)
        return 1

    new_text, mapped, seen_old = migrate(text)
    try:
        with open(args.output, "w", encoding="utf-8", newline="") as f:
            f.write(new_text)
    except OSError as exc:
        print(f"error: cannot write {args.output}: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {args.output}: renamed {mapped} old key(s).")
    for item in seen_old:
        print(f"  {item}")
    if mapped == 0:
        print("Note: no known old key names were found; file copied as-is.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
