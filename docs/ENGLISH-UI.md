# English-only build profile

Use the pinned GPL input described in [BUILD.md](BUILD.md).

```sh
SDK=/path/outside/checkout/gpl_DIR_822E_RT8197F.tar.gz make profile
```

The tool verifies the entire archive and reads the R1 profile without executing SDK code. It produces `build/r1-profile.patch` with zero context so unrelated vendor settings stay private. It disables Russian and Ukrainian, removes the wrapper settings, disables the bootloader update and removes its file setting. It refuses to replace a different patch. This patch is a build input only.

Apply only to a clean disposable copy of the verified SDK from its root with `patch -p1 --fuzz=0 < "$PATCH_FILE"` using GNU patch. Check the resulting effective configuration again after vendor configuration. Keep `/bin/uboot.img` out of both the staged tree and packed image.

The SDK already contains multilingual web assets and installation stamps. Profile changes alone do not regenerate them. Check the staged directory with:

```sh
python3 -B tools/english_ui.py --check "$TARGET_DIR/srv/anweb"
```

The original multilingual tree must fail. A pass covers the language map, dictionary, flags and language list only. Inspect compressed copies, browser checks, setup navigation, admin settings, translation requests and server responses separately. The wizard must pass a language code to `changeLanguage`. Test forward and back navigation, old cookies, restored settings, reset, non-English browser languages and Unicode user data before claiming an English-only UI.

## Compressed size experiment

After `make builder`, run `STOCK_IMAGE=/absolute/path/to/stock.bin make measure`. The container verifies the stock digest and repacks the same SquashFS tree twice with XZ, 128 KiB blocks and identical timestamps. The second pass omits only the Russian and Ukrainian dictionary and flag files. All temporary images stay inside the disposable container.

| Repacked filesystem | Bytes |
|---|---:|
| Reference, 1,573 inodes | 4,112,686 |
| Four assets removed, 1,569 inodes | 4,025,518 |
| Difference | 87,168 |

The reassembled reference differs from the vendor's original compressed size. Repeat the comparison on the final firmware before reporting release savings.
