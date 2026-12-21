singbox_get_features: {
    call: function() {
        let features = {};

        /* ZWRT CR8808: do not spawn /usr/bin/sing-box here.
         * The full-variant binary (~55 MB) takes 15-30 s to fault in from
         * spi-nand; that overruns rpcd's 30 s timeout and stalls the whole
         * LuCI homeproxy view load() (it awaits getBuiltinFeatures()).
         * Read the package version from the apk database and report the
         * tags compiled into the package instead (SINGBOX_WITH_* defaults
         * of the packages-feed Makefile + -checklinkname=0 linker flags). */
        const installed = readfile('/lib/apk/db/installed');
        if (installed) {
            for (let block in split(installed, '\n\n')) {
                if (match(block, /(^|\n)P:sing-box(\n|$)/)) {
                    let m = match(block, /\nV:([^\n]+)/);
                    if (m)
                        features.version = trim(m[1]);
                    break;
                }
            }
        }
        if (!features.version)
            features.version = '1.14.0';

        for (let tag in ['with_clash_api', 'with_gvisor', 'with_quic', 'with_tailscale',
                         'with_utls', 'with_wireguard', 'badlinkname', 'tfogo_checklinkname0'])
            features[tag] = true;

        features.hp_has_ip_full = access('/usr/libexec/ip-full');
        features.hp_has_tcp_brutal = hasKernelModule('brutal.ko');
        features.hp_has_tproxy = hasKernelModule('nft_tproxy.ko') || access('/etc/modules.d/nft-tproxy');
        features.hp_has_tun = hasKernelModule('tun.ko') || access('/etc/modules.d/30-tun');

        return features;
    }
},
