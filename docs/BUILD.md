# Building for the DIR-822 R1

Run `make check` with Git, Make and Python 3.9 or later. It doesn't need Docker or any D-Link files.

For the firmware checks, use Docker with Linux amd64 and i386 support. The vendor's MIPS compiler is a 32-bit Linux executable. `make builder` downloads a pinned Debian image, GNU Make and SquashFS tools. The checks run without network access and mount the input files read-only.

## Inputs

Get the R1 files from D-Link and keep them outside the checkout. The hashes identify the copies used here. They don't verify the publisher.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Russian firmware 3.0.3 | 6,473,332 | `019d6042283158eee41c4d1f878b4296b762f7fd5e42caedeaa4513ce0b71777` |
| `gpl_DIR_822E_RT8197F.tar.gz` | 324,329,961 | `e4fc5a33fbdec24fd2ac4c4a0ec75eea103def3cf1742c07443e8d9b8801506d` |

```sh
export SDK=/path/to/gpl_DIR_822E_RT8197F.tar.gz
export STOCK_IMAGE=/path/to/2020.12.03-14.02_DIR_822E_RT8197F_3.0.3_release.bin
make builder
make test-audit
make stock
make tun
```

## Stock image

`make stock` checks the image digest, Realtek header, SquashFS layout and `vermagic` strings in all 30 stock kernel modules. For just the digest and layout, run `python3 -B tools/image.py --stock "$STOCK_IMAGE"`.

| R1 layout | Value |
| --- | ---: |
| Firmware offset in flash | `0x40000` |
| Reported Linux partition size | `0x7c0000` |
| SquashFS offset in the image | `0x240000` |
| XZ-compressed filesystem | 4,114,014 bytes |
| Difference between image and partition sizes | 1,653,132 bytes |

Confirm the partition map on the device before treating any space as writable. The SDK reports `develop`, ships a different prebuilt kernel and disables its own size check.

The stock filesystem includes `/bin/uboot.img` and two server key files. Custom builds must leave out the bootloader and generate separate credentials for each device. `python3 -B tools/image.py --audit "$CANDIDATE"` rejects the stock image under these rules and checks for TUN and English assets. It checks selected paths only. Signing, compatibility and [recovery](RECOVERY.md) still need independent verification.

## TUN driver

Use the SDK's `mips-ori` tree with its `bsp_8197F` link. The generic `mips` tree targets a different board. The saved board configuration also differs from the prepared kernel configuration in several wireless settings.

Kbuild compiles `drivers/net/tun.c` as an external module. `CONFIG_TUN_MODULE` applies only to this target. INET and CRC32 are built into the kernel. The build checks that `.config`, the generated configuration and `Module.symvers` stay unchanged.

`make tun` starts two fresh containers and replaces `build/tun.ko` only if both outputs match. Running `tools/build_tun.py` directly builds once unless you pass `--repeat`.

| GCC 7.4.0 result | Value |
| --- | --- |
| Format | ELF32, little-endian MIPS32r2, O32 |
| Kernel version string | `3.10.90+ mod_unload MIPS32_R2 32BIT` |
| Dependencies | 90 symbols from the SDK's `vmlinux`, no other modules |
| Size | 28,755 bytes |
| SHA-256 | `4ab9aecbc74403a7e3ddd7043884456ae62bb5ea587f75b17df7e828c996613f` |

The running stock kernel may have different exports or data layouts. Do not load the module on a working router or upload it as firmware.
