# Recovery status: unverified

Do not install experimental firmware or load the TUN module on a working router. The project has no verified recovery procedure for a DIR-822 R1 that cannot boot.

## What the vendor documents

The D-Link **DIR-822 R1 User Manual**, English edition for 3.0.3, dated 17 February 2021, describes three separate operations:

| Operation | Pages | Limit |
|---|---|---|
| Hardware RESET | 17 | Restores default settings. It does not reinstall the OS. |
| Configuration backup and restore | 187–188 | Requires working administration. Keep backups private. |
| Local firmware update | 189–190 | Requires a working web panel, wired connection and uninterrupted power. |

The manual does not establish an emergency recovery method for a failed boot. Availability of the original firmware file does not prove that the updater accepts a downgrade. Instructions for other DIR-822 revisions are unverified on R1.

## Required evidence before a hardware trial

1. Use an isolated spare R1. Verify the board label and installed version locally. Keep a separate working internet connection.
2. Obtain the matching vendor image and verify it with `make stock` as described in [BUILD.md](BUILD.md). Keep a private copy of the configuration.
3. Confirm the partition boundaries, read-only regions, bootloader and calibration storage on the spare. Stop on any difference from the reference.
4. Obtain a supported, revision-specific recovery method that works without the installed OS. Confirm the accepted image format, signing policy and whether the procedure writes the bootloader or calibration data. Stop if either region is at risk.
5. With explicit owner approval, demonstrate recovery to stock on the spare without intentionally damaging the firmware. Confirm normal boot, local administration, DHCP, all wired ports and both wireless bands after a power cycle.
6. Record the tested hardware revision, image digest, method, result and any limitations. Exclude device identifiers, credentials, private correspondence and raw logs.

Only after this evidence is available can a separate RAM-only trial be considered. A failed kernel module can still interrupt service. Experimental flashing requires a further decision.
