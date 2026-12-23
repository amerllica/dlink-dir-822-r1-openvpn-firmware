# D-Link DIR-822 R1 Custom Firmware with OpenVPN & Traffic Monitoring

This repo targets the **R1** board (RTL8197FN, 8 MiB flash, 64 MiB RAM) running D-Link's Russian 3.0.3 firmware.

**There is no firmware to flash yet.** The tools run on a development machine. OpenVPN, domain bypass, the kill switch and traffic reports are still on the [roadmap](docs/ROADMAP.md).

## What works offline

| Command | Result |
| --- | --- |
| `make check` | Runs the unit tests and checks the Git index for private data |
| `make builder` | Builds the Linux container for the commands below |
| `make stock` | Checks the stock image layout, SHA-256 and version strings of 30 kernel modules |
| `make tun` | Builds `build/tun.ko` twice and compares the results |
| `make measure` | Measures how much flash the extra language files use |

`make profile` needs only Python and the vendor SDK. It writes `build/r1-profile.patch`, which selects English and disables bootloader updates. The SDK ships prebuilt web files, so the patch alone won't change the language of the running panel.

See [Build instructions](docs/BUILD.md) for inputs and [English UI](docs/ENGLISH-UI.md) for the size comparison. The TUN module has only been checked offline. [Recovery after a failed boot](docs/RECOVERY.md) is still unverified.

## Contributing

Run `make check` before committing. Keep vendor files and router backups outside the checkout. See [Contributing](CONTRIBUTING.md) and [Security](SECURITY.md).

This is an independent project. Original contributions use [GPL-2.0-only](LICENSE). [Third-party licenses](THIRD_PARTY.md) apply separately.
