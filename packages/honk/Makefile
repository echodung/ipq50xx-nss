#
# OpenWrt package: honk (https://github.com/daeuniverse/honk)
#
# This is free software, licensed under the GNU General Public License v3
# or later.
#
# Prebuilt-binary variant for the ZWRT ipq50xx cloud build. The official
# package recipe (daeuniverse/openwrt-packages) compiles honk-core from
# source, which needs a pinned Rust stable+nightly toolchain pair,
# bpf-linker, and BoringSSL/SQLite built against the OpenWrt cross
# toolchain (TARGET_CROSS) -- an environment that is the most
# failure-prone part of reproducing that build on a CI runner. This
# variant installs the official static musl release binary instead: the
# same artifact upstream ships, pinned here by SHA-256.
#
# The release asset is the "stock-full" variant: stock = system allocator
# (lower RAM than the jemalloc default build), full = clash-api + native
# API + embedded doona dashboard (native-ui). The binary is statically
# linked (musl, BoringSSL/SQLite vendored), so the official recipe's
# +libstdcpp dependency is not needed, and the eBPF objects are embedded
# in the binary. Kernel BTF comes from the firmware kernel itself
# (CONFIG_KERNEL_DEBUG_INFO_BTF=y), so +vmlinux-btf is not needed either.
#
# aarch64 is hardcoded: this tree only builds the aarch64 ipq50xx target.
#
# Upstream package: https://github.com/daeuniverse/openwrt-packages (tree
# 2feceaca37f9f1f6825c1617420d41f1cbe4a22b); the init/UCI/uci-defaults/
# config files and the install/maintainer-script logic are kept verbatim
# from that recipe, minus the source-build specifics.

# $(CURDIR) points at the buildroot root, and $(MAKEFILE_LIST) grows with every
# included file, so the package directory has to be resolved before the first
# include. abspath keeps it valid when a recipe runs from another directory.
PKG_DIR:=$(patsubst %/,%,$(dir $(abspath $(lastword $(MAKEFILE_LIST)))))

include $(TOPDIR)/rules.mk

PKG_NAME:=honk
# apk spells a beta pre-release version with an underscore (0.1.0_beta7):
# the package version must not contain a dash there, so this is the
# upstream package spelling, not the git tag (v0.1.0-beta.7).
PKG_VERSION:=0.1.0_beta7
PKG_RELEASE:=1

PKG_SOURCE:=honk-core-v0.1.0-beta.7-aarch64-unknown-linux-musl-stock-full.tar.gz
PKG_SOURCE_URL:=https://github.com/daeuniverse/honk/releases/download/v0.1.0-beta.7
# sha256 of the release tarball, verified against the upstream SHA256SUMS.
PKG_HASH:=56edb7a721a843e5f447fbfaaa7c119526bcb247fc982b59d8d3033b1a8b3f03

PKG_LICENSE:=GPL-3.0-only
PKG_LICENSE_FILES:=LICENSE
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)-$(PKG_VERSION)

include $(INCLUDE_DIR)/package.mk

define Package/honk
  SECTION:=net
  CATEGORY:=Network
  SUBMENU:=Web Servers/Proxies
  TITLE:=eBPF transparent proxy engine (honk-core) with embedded UI
  URL:=https://github.com/daeuniverse/honk
  LICENSE:=GPL-3.0-only
  # Same kernel deps as the official recipe. honk-core is a static musl
  # binary (no libstdcpp); its eBPF datapath needs TC-bpf and a veth pair
  # plus the daens namespace, and its NFQUEUE staging uses nftables queue
  # expressions over nfnetlink_queue. BTF is built into this kernel.
  # The geo packages ship the dat files; this package links them into
  # /usr/share/honk, which honk searches before the dae locations.
  DEPENDS:=+kmod-veth +kmod-sched-core +kmod-sched-bpf \
           +kmod-nft-core +kmod-nft-queue +kmod-nfnetlink-queue \
           +kmod-nf-conntrack +v2ray-geoip +v2ray-geosite
endef

define Package/honk/description
 honk is an eBPF transparent proxy engine. honk-core embeds its eBPF object and
 needs kernel BTF for CO-RE relocations (built into this kernel as
 /sys/kernel/btf/vmlinux). This package installs the official prebuilt
 static aarch64 musl binary (stock-full variant) instead of building from
 source. This build enables the Clash API, the native API and the embedded
 doona dashboard (native-ui), which is served at /ui on the native API
 listener.
endef

# The release tarball unpacks to a single top-level directory
# (honk-core-v0.1.0-beta.7-aarch64-unknown-linux-musl-stock-full/); flatten
# it so honk-core and LICENSE sit directly in PKG_BUILD_DIR.
# Explicit -xzf: the buildroot's global TAR_OPTIONS is "-xf -" (rules.mk,
# aimed at the stdin pipe of the default PKG_UNPACK) and must not leak into
# an explicit tar invocation here. GNU tar autodetects gzip without -z, but
# be explicit anyway.
define Build/Prepare
	rm -rf $(PKG_BUILD_DIR)
	mkdir -p $(PKG_BUILD_DIR)
	tar --strip-components=1 -C $(PKG_BUILD_DIR) -xzf $(DL_DIR)/$(PKG_SOURCE)
endef

define Build/Compile
endef

define Package/honk/conffiles
/etc/config/honk
/etc/honk/config.dae
endef

# apk replaces a conffile the user never edited with the packaged one, which
# has no option enabled, so the boot setting is saved here for
# files/honk.uci-defaults. The apk pre-install and pre-upgrade scripts are
# made from this (pre-upgrade without the shebang line, after PKG_UPGRADE=1).
define Package/honk/preinst
#!/bin/sh
[ -z "$${IPKG_INSTROOT}" ] || exit 0
enabled="$$(uci -q get honk.config.enabled)"
[ -z "$$enabled" ] || echo "$$enabled" > /tmp/honk-autostart
exit 0
endef

# With apk this runs after default_postinst, in post-install and, sourced, in
# post-upgrade, after uci-defaults has set option enabled. The restart picks
# up a new binary of an enabled service; the init script's package guard keeps
# default_postinst from starting a disabled one.
define Package/honk/postinst
#!/bin/sh
[ -z "$${IPKG_INSTROOT}" ] || exit 0
case "$$(uci -q get honk.config.enabled)" in
1|on|true|yes|enabled) /etc/init.d/honk restart ;;
esac
exit 0
endef

define Package/honk/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/honk-core $(1)/usr/bin/honk-core
	$(INSTALL_DIR) $(1)/usr/share/licenses/honk
	$(INSTALL_DATA) $(PKG_BUILD_DIR)/LICENSE $(1)/usr/share/licenses/honk/LICENSE
	$(INSTALL_DIR) $(1)/etc/init.d
	$(INSTALL_BIN) $(PKG_DIR)/files/honk.init $(1)/etc/init.d/honk
	$(INSTALL_DIR) $(1)/etc/config
	$(INSTALL_CONF) $(PKG_DIR)/files/honk.config $(1)/etc/config/honk
	$(INSTALL_DIR) $(1)/etc/uci-defaults
	$(INSTALL_BIN) $(PKG_DIR)/files/honk.uci-defaults $(1)/etc/uci-defaults/90-honk-autostart
	$(INSTALL_DIR) $(1)/etc/honk
	$(INSTALL_CONF) $(PKG_DIR)/files/config.dae $(1)/etc/honk/config.dae
	$(INSTALL_DIR) $(1)/lib/upgrade/keep.d
	printf '%s\n' '/etc/honk/data/' > $(1)/lib/upgrade/keep.d/honk
	# v2ray-geoip/geosite install the files under /usr/share/v2ray. honk's
	# find_dat looks in /usr/share/honk before /usr/share/dae.
	$(INSTALL_DIR) $(1)/usr/share/honk
	$(LN) ../v2ray/geoip.dat $(1)/usr/share/honk/geoip.dat
	$(LN) ../v2ray/geosite.dat $(1)/usr/share/honk/geosite.dat
endef

$(eval $(call BuildPackage,honk))
