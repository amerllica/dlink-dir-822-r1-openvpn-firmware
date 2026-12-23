#!/bin/bash
set -euo pipefail
export LC_ALL=C

echo '019d6042283158eee41c4d1f878b4296b762f7fd5e42caedeaa4513ce0b71777  /image.bin' | sha256sum -c -
unsquashfs -offset 2359296 -processors 1 -pf original.pseudo /image.bin >/dev/null
mkdir empty

measure() {
    local name=$1
    mksquashfs empty "$name.sqfs" -pf "$name.pseudo" -processors 2 -comp xz -b 128K \
        -noappend -no-xattrs -nopad -mkfs-time 1606994271 -no-progress -quiet || return 1
    unsquashfs -s "$name.sqfs" | grep -Fxq "Number of inodes $2" || return 1
    stat -c %s "$name.sqfs"
}

locales='^srv/anweb/general/(lang/(rus|ukr)\.js|img/lang/(rus|ukr)\.png) R '
[[ $(head -n 1573 original.pseudo | grep -Ec "$locales") == 4 ]]
sed -E "1,1573{\\@$locales@d;}" original.pseudo > reduced.pseudo
original=$(measure original 1573)
reduced=$(measure reduced 1569)
echo "Repacked reference: $original bytes"
echo "Without two dictionaries and two flags: $reduced bytes"
echo "Compressed difference: $((original - reduced)) bytes"
