#!/usr/bin/env python3
"""Patch ImmortalWrt homeproxy's LuCI client view for the CR8808 build.

The base tree's luci feed tracks openwrt/luci master, whose tools/firewall.js
(commit "treewide: build host choices with the network.Hosts methods",
2026-12-06) calls `hosts.getIPHints(family)` / `hosts.getMACHints()` on the
`hosts` argument of fwtool.addIPOption()/addMACOption(), i.e. it expects a
LuCI.network.Hosts instance.  Upstream homeproxy (immortalwrt/homeproxy
master, still fadaa676 as of 2026-12-21) loads
`network.getHostHints()` and then unwraps the instance:

    let features = data[1], hosts = data[2]?.hosts;

handing the bare host map (no methods) to fwtool -> the client page dies in
render() with "TypeError: hosts.getIPHints is not a function".

network.Hosts already existed before the firewall.js change (old firewall.js
reads the map through the instance's `.hosts` field, but it only ever
touches hosts[mac].name/ipaddrs, which the Hosts object does not expose on
itself).  So the one-line fix is also valid for older luci feeds: pass the
Hosts instance straight through, `hosts = data[2]`, which is what the new
firewall.js expects.

Usage: patch_homeproxy_client.py <view/homeproxy/client.js> [<path-to-firewall.js>]
  The optional firewall.js lets the script assert the luci feed really ships
  the new Hosts-based API (a silent no-op patch on an old feed would break
  choices: old firewall.js would see a Hosts object, not the raw map).
"""
import re
import sys

# Source form is `hosts = data[2]?.hosts`; the installed file is minified to
# `hosts=data[2]?.hosts`.  Keep the original spacing on replacement.
PATTERN = re.compile(r"(hosts\s*=\s*data\[2\])[?.]\.hosts")


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    path = sys.argv[1]
    if len(sys.argv) == 3:
        fw = open(sys.argv[2], "r", encoding="utf-8").read()
        if fw.count("getIPHints(") < 1:
            raise SystemExit(
                f"FAIL: {sys.argv[2]} has no getIPHints() -- luci feed predates "
                "the network.Hosts firewall.js API; cannot apply the host unwrap patch"
            )
    src = open(path, "r", encoding="utf-8").read()
    ms = list(PATTERN.finditer(src))
    if not ms:
        if re.search(r"hosts\s*=\s*data\[2\][;,\s]", src):
            print(f"ALREADY PATCHED {path}: bare data[2] assignment present")
            return
        raise SystemExit(f"FAIL: {PATTERN.pattern!r} not found in {path} and no patched form either")
    if len(ms) != 1:
        raise SystemExit(f"FAIL: {PATTERN.pattern!r} found {len(ms)} times in {path}")
    new = PATTERN.sub(r"\1", src, count=1)
    if PATTERN.search(new):
        raise SystemExit("FAIL: replacement did not take")
    open(path, "w", encoding="utf-8", newline="\n").write(new)
    print(f"PATCHED {path}: {len(src)} -> {len(new)} bytes (Hosts instance passed to fwtool)")


if __name__ == "__main__":
    main()
