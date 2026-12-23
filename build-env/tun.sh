#!/bin/bash
set -euo pipefail
export LC_ALL=C
exec 3>&1 1>&2

echo 'e4fc5a33fbdec24fd2ac4c4a0ec75eea103def3cf1742c07443e8d9b8801506d  /sdk.tar.gz' | sha256sum -c -
tar xzf /sdk.tar.gz --strip-components=2 gpl_DIR_822E_RT8197F/output/{build/kernel,toolchains}
kernel=$PWD/build/kernel
prefix=$PWD/toolchains/bin/mipsel-dlink-linux-uclibc-
[[ $("${prefix}gcc" -dumpfullversion) == 7.4.0 ]]
[[ $(readlink "$kernel/arch/mips-ori/bsp") == bsp_8197F ]]
for option in RTL_8197FN MODULES INET CRC32 CPU_LITTLE_ENDIAN CPU_MIPS32_R2; do
    grep -Fxq "CONFIG_$option=y" "$kernel/.config"
done
sha256sum "$kernel"/{.config,Module.symvers,include/config/auto.conf,include/generated/autoconf.h} > baseline

mkdir tun
cp "$kernel/drivers/net/tun.c" tun/
printf 'obj-m := tun.o\nccflags-y := -DCONFIG_TUN_MODULE=1\n' > tun/Makefile
make -C "$kernel" ARCH=mips-ori CROSS_COMPILE="$prefix" M="$PWD/tun" modules
sha256sum -c baseline

module=tun/tun.ko
"${prefix}readelf" -h -p .modinfo "$module" > metadata
grep -E 'Class:|Data:|Machine:|Flags:|depends=|vermagic=' metadata
grep -Eq 'Class: +ELF32$' metadata
grep -Eq 'Data: .*little endian$' metadata
grep -Eq 'Type: +REL ' metadata
grep -Eq 'Machine: +MIPS' metadata
grep -Eq 'Flags: .*o32, mips32r2$' metadata
grep -Eq ' depends=$' metadata
grep -Eq ' vermagic=3\.10\.90\+ mod_unload MIPS32_R2 32BIT *$' metadata
"${prefix}nm" -u "$module" > imports
awk '
    NR == FNR { if ($3 == "vmlinux") exports[$2] = 1; next }
    !($NF in exports) { print "Unknown kernel symbol:", $NF; failed = 1 }
    { count++ }
    END { print count, "imports checked against SDK"; exit (failed || !count) }
' "$kernel/Module.symvers" imports
sha256sum "$module"
cat "$module" >&3
