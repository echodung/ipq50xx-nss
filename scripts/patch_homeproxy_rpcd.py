#!/usr/bin/env python3
"""Patch ImmortalWrt homeproxy's rpcd ucode plugin for the CR8808 build.

Upstream singbox_get_features spawns `/usr/bin/sing-box version`.  On the
CR8808 (IPQ5018, 256 MB RAM, spi-nand) the 54.7 MB full-variant sing-box
takes 15-30 s to page in from flash, which overruns rpcd's 30 s timeout and
blocks the entire LuCI homeproxy view load() (it awaits
getBuiltinFeatures()).  The method is replaced with a version read from the
apk database plus the static feature-tag list baked into the package.

Usage: patch_homeproxy_rpcd.py <luci.homeproxy> <method-template.uc> <init.d/homeproxy>
"""
import sys

def _emit_block(template, indent):
    """Convert the 4-space indented template to tab-indented ucode."""
    out = []
    for line in template.rstrip("\n").split("\n"):
        stripped = line.lstrip(" ")
        n = len(line) - len(stripped)
        out.append(indent + "\t" * (n // 4) + " " * (n % 4) + stripped if stripped else "")
    return "\n".join(out) + "\n"


def patch_init(path):
    src = open(path, "r", encoding="utf-8").read()
    needle = "$(sing-box version -n) "
    if needle in src:
        new = src.replace(needle, "")
        if "sing-box version -n" in new:
            raise SystemExit(f"FAIL: sing-box version -n still present in {path}")
        open(path, "w", encoding="utf-8", newline="\n").write(new)
        print(f"PATCHED {path}: dropped `sing-box version -n` from start log")


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    path, tpl = sys.argv[1], sys.argv[2]
    src = open(path, "r", encoding="utf-8").read()
    start_marker = "\tsingbox_get_features: {\n"
    end_marker = "\tresources_get_version: {\n"
    if src.count(start_marker) != 1:
        raise SystemExit(f"FAIL: {start_marker!r} not found exactly once in {path}")
    if src.count(end_marker) != 1:
        raise SystemExit(f"FAIL: {end_marker!r} not found exactly once in {path}")
    start = src.index(start_marker)
    end = src.index(end_marker)
    if end <= start:
        raise SystemExit("FAIL: anchors out of order")
    block = _emit_block(open(tpl, "r", encoding="utf-8").read(), "\t")
    new = src[:start] + block + "\n" + src[end:]
    if "popen('/usr/bin/sing-box version')" in new:
        raise SystemExit("FAIL: popen('/usr/bin/sing-box version') still present")
    if new.count("singbox_get_features: {") != 1:
        raise SystemExit("FAIL: method count wrong after patch")
    open(path, "w", encoding="utf-8", newline="\n").write(new)
    print(f"PATCHED {path}: {len(src)} -> {len(new)} bytes")
    if len(sys.argv) == 4:
        patch_init(sys.argv[3])


if __name__ == "__main__":
    main()
