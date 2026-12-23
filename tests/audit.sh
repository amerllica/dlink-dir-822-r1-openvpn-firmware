#!/bin/bash
set -euo pipefail

audit() {
    mksquashfs root candidate -offset 2359296 -processors 1 -noappend -no-progress -quiet || exit 1
    bash /usr/local/bin/audit.sh candidate candidate
}

mkdir -p root/{etc,bin,lib/modules,srv/anweb/general/lang}
touch root/srv/anweb/general/lang/eng.js root/lib/modules/tun.ko
audit
for path in bin/uboot.img etc/placeholder.key etc/sample.ovpn bypass.txt srv/anweb/general/lang/rus.js; do
    touch "root/$path"
    if audit; then
        echo "Accepted forbidden path: $path" >&2
        exit 1
    fi
    rm "root/$path"
done
rm root/lib/modules/tun.ko
if audit; then
    echo 'Accepted absent TUN module' >&2
    exit 1
fi
