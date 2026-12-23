#!/bin/bash
set -euo pipefail
export LC_ALL=C

image=${2:-/image.bin}
unsquashfs -processors 1 -offset 2359296 -no-progress -lln "$image" > manifest
grep -q '^-.*squashfs-root/srv/anweb/general/lang/eng\.js$' manifest
grep -q 'squashfs-root/lib/modules/' manifest
if [[ ${1:-} == stock ]]; then
    grep -q 'squashfs-root/bin/uboot\.img$' manifest
    echo 'Reference image contains a bootloader payload. Exclude it from custom builds.'
    unsquashfs -processors 1 -offset 2359296 -no-progress -d stock "$image" lib/modules
    modules=(stock/lib/modules/*.ko)
    [[ ${#modules[@]} == 30 ]]
    for module in "${modules[@]}"; do
        grep -aFq 'vermagic=3.10.90+ mod_unload MIPS32_R2 32BIT ' "$module"
    done
    echo '30 stock modules match the expected vermagic'
else
    if grep -Eiq 'squashfs-root/(bin/uboot\.img|.*\.(ovpn|key)|(.*/)?bypass\.txt)( |$)' manifest; then
        echo 'Rejected a bootloader or private configuration path' >&2
        exit 1
    fi
    grep -q '^-.*squashfs-root/lib/modules/tun\.ko$' manifest
    if grep -Eq 'squashfs-root/srv/anweb/general/(lang|img/lang)/(rus|ukr)\.' manifest; then
        echo 'Unexpected locale in candidate' >&2
        exit 1
    fi
fi
echo 'Selected filesystem paths checked. Installation remains unverified.'
