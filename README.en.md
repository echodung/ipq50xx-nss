# ZWRT IPQ50xx NSS

OpenWrt firmware for Xiaomi/小米 CR8806 / CR8808 / CR8809 (board M79A / M81) with Qualcomm NSS hardware acceleration.

[简体中文](README.md) · English

Overview, features, download: [zwrt.us.ci](https://zwrt.us.ci) · [Releases](https://github.com/jerome3389-a11y/ipq50xx-nss/releases)

> Status: latest stable #54 (released 2026-12-14). NSS and dual conduit verified on M79A hardware; M81 not yet verified on hardware.
>
> Upstream: [kuncy7/openwrt-nss-edma](https://github.com/kuncy7/openwrt-nss-edma)

## Supported boards

| Board | Devices | Status |
|---|---|---|
| M79A | CR8806 / CR8808 / CR8809 | Verified on hardware |
| M81 | CR8808 (M81), Redmi AX3000, Xiaomi/小米 AX3000 | Not yet verified |
| B version | CR881x (YT9215S) | Not supported — wrong flash bricks it |

Check the board, not just the model name: CR8808 comes in both M79A and M81.

## Flashing

First install flashes `factory.ubi` in the U-Boot web page (192.168.10.1), settings are not kept, back up first. Upgrades use the LuCI one-click update (on-router download + sysupgrade, settings kept); manual LuCI image upload is unreliable with 256 MB RAM, do not use it. The partition table is merged automatically by U-Boot during flashing; do not use stock recovery.

## Default credentials

| Item | Default |
|---|---|
| Wi-Fi SSID | ZWRT / ZWRT_5G |
| Wi-Fi password | 12345678 (WPA2) |
| Root password | password |

Public defaults — change them right after flashing.

## Building

Base [kuncy7/openwrt-nss-edma](https://github.com/kuncy7/openwrt-nss-edma) (`c3po-tag-8021q`, pinned), kernel 6.18, NSS firmware 12.5. Manual dispatch, or automatic beta builds when upstream moves (checked Mondays); `main` publishes stable, `test` publishes beta.

| Input | Options | Default |
|---|---|---|
| `device` | `all` / `M79A` / `M81` | `all` |
| `firmware` | `12.5` / `12.2` | `12.5` |

## Notes

- Kernel flow offloading must stay off, or NSS acceleration stops working
- M79A 2.4 GHz has no PA; weak 2.4 GHz is hardware, M81 is normal
- NSS firmware is a proprietary binary blob; caldata comes from the device's own ART partition

## Known issues

Produced upstream and not patched by this project. Severity: none = log noise only; low = limited function, documented; medium = not device-verified.

| Known issue | Severity | Scope |
|---|---|---|
| `hostapd: rmdir[ctrl_interface=/var/run/hostapd]: Permission denied`: netifd creates the directory, unprivileged hostapd cannot remove it | none | log only; WiFi unaffected |
| `procd: Got unexpected signal 1`: SIGHUP reload | none | log only |
| `gpio_button_hotplug: loading out-of-tree module taints kernel`, `nat46: module loaded`, `qca-ssdk ... INFO`: module load notices | none | log only |
| `ath11k: htt event 48 not handled`: unhandled driver event notice | none | log only |
| `overlayfs: null uuid detected`, `check access for rdinit=/init failed`: normal squashfs/initramfs boot | none | log only |
| `odhcpd: no public prefix on lan ... ra_lifetime to 0`: correct behavior when the carrier delegates no IPv6 prefix (CGNAT) | low | no default-route advertisement without a public IPv6 prefix on LAN |
| On IPQ5018, NSS firmware 12.5 does support Mesh hardware offload (unlike IPQ60xx/IPQ807x, where only 11.4 does) | none | note |
| Kernel flow offloading must stay off or NSS acceleration breaks | low | configuration constraint |
| First install requires U-Boot first, then the factory image; stock web UI cannot flash third-party firmware | low | install flow |
| 256 MB RAM: no sing-box, no Adblock UI, LuCI firmware upload unreliable; upgrade via one-click update or U-Boot | low | plugin set and upgrade path |
| M81 board is not device-verified | medium | all CR8808/CR8809 function |
