# R1 roadmap

These are the tests a firmware release needs to pass. The [README](../README.md) lists what runs today.

## Board and network

Use the Russian 3.0.3 firmware as the reference. Before testing on a spare R1, check the kernel ABI, partition map, writable storage and [recovery procedure](RECOVERY.md). Leave the bootloader and calibration data alone.

The R1 must be the gateway for every client it manages. An upstream modem can handle the ISP connection on a separate subnet. Devices connected directly to that modem won't appear in the R1's usage totals.

Test every LAN port and both Wi-Fi bands. Keep separate SSIDs, wireless security and existing IPv4 services. Disable IPv6, forwarding of IPv6 packets, router advertisements and DHCPv6 on all managed interfaces. Check driver support before considering WPA3.

## Admin panel

Use English for setup, sign-in, help, errors and diagnostics. Skip the language picker. Test old cookies, non-English browsers, restored settings and factory reset. Persian aliases and SSIDs must survive a round trip.

Serve the panel locally. Require an authenticated administrator and protect changes against cross-site request forgery. Keep Telnet off. All routine actions must work on desktop and mobile without a shell.

### VPN Management

Each page has its own **Choose File** button, size limit, filename, preview, **Apply** and **Cancel**. Validate the contents on the router before applying changes. A new installation starts with both inputs empty.

| Page and field | Expected behavior |
| --- | --- |
| OpenVPN Client · **OpenVPN Configuration (.ovpn)** | Accept any filename with the right extension. Support inline certificates and keys and optional username/password authentication. Preview a redacted summary. Reject unsupported directives, scripts, plugins, arbitrary paths and missing files. Disable Connect until a profile is valid. |
| VPN Bypass · **Bypass Domain List (.txt)** | Read one bare domain per line in UTF-8, with LF or CRLF. Trim whitespace, skip blank lines and deduplicate without regard to case. Show accepted domains, duplicates and invalid line numbers. Reject URLs, ports, paths, wildcards, invalid hosts and oversized lists. Support editing, clearing and export. |

Replacing or removing one input must leave the other and its switch untouched. Test cancellation, invalid uploads, full storage and interrupted writes. Keep the last valid settings on failure. Never execute uploaded text.

Keep applied settings outside the image. Test reboot and restore. Verify protected storage before saving credentials or relying on unattended startup. Keep secrets out of ordinary backups and logs. Factory reset must erase the profile, keys, credentials and domains.

## Routing

Save **Enable VPN**, **Auto Start on Boot**, **Auto Reconnect**, **Kill Switch** and **VPN Bypass** separately. Wait for WAN before connecting at boot. Back off after unexpected failures and cap the retry delay. Manual disconnect stops retries. Disabling VPN retains the profile. Warn if the kill switch will restrict internet access.

| Tunnel | Kill switch | Client internet access |
| --- | --- | --- |
| Up | Either | VPN, except verified ISP destinations when bypass is enabled |
| Down, including manual disconnect or VPN off | On | Only verified ISP destinations when bypass is enabled. An empty list blocks all internet access. |
| Down | Off | Direct ISP access with a visible warning |

Apply these rules before forwarding starts. Keep DHCP and the local panel available. Limit direct WAN traffic from the router to tunnel recovery and scoped DNS lookups. Check for leaks during boot, profile changes, authentication failure, client crashes, WAN loss and reconnects.

Match whole DNS labels, including subdomains. Resolve exceptions separately. Test multiple addresses, aliases, TTL expiry, shared IPs, cached replies and encrypted DNS. Revoke obsolete routes and flows after list or WAN changes. Send ambiguous traffic through the tunnel or block it. ISP routing cannot guarantee that a site will open.

Show the actual connection state beside Connect and Disconnect. Include the active profile, server, tunnel address, uptime, rates, totals, attempts, last failure, retry count, next retry, sanitized logs, active domains and last list update. Ask before checking a public address through an external service. Mark unavailable values.

## Traffic reports

- Give each device a stable ID. Track observed MAC addresses, lease periods, original hostname, editable alias, band or wired connection, first and last sightings, status and session duration. An IP or hostname alone cannot establish identity. Allow manual association of rotating MACs. Show unknown devices.
- Keep reporting users separate from admin logins. Support unassigned devices and several devices per user. On reassignment, keep earlier usage with the previous owner.
- Count accepted internet traffic once from the client's perspective. Keep 64-bit upload and download counters for VPN, bypass and other direct ISP traffic. Exclude LAN transfers, blocked packets, router traffic and tunnel overhead. Compare simultaneous transfers with acceleration on and off.
- Show connected devices, online users, speeds and totals by device, user and route. Report the current session, time since boot, today, this month and recorded history. Display the time zone, coverage start and gaps. Total bytes are uploads plus downloads. Missing data stays unknown.
- Test lease reuse, counter resets, reconnects and interrupted collection. Explain differences from ISP billing. Aggregate in RAM and limit writes to verified storage. Preserve aliases, ownership and history across reboot. Label retention limits and temporary data. Store no packet contents or browsing history.

## First release

Measure compressed size, RAM, CPU, throughput, packet loss and DNS latency under load. Record the largest usable lists, history capacity, flash write rate and stability over time. Stay within the stock hardware limits.

The first candidate tag is `v3.1.0-unofficial.1`. Before publishing, verify reproducibility, signing, installation, recovery and [redistribution rights](../THIRD_PARTY.md). Check release files for private data. List tested revisions, hardware results and known limitations in the GitHub release notes. Reserve `v3.1.0` for a tested release.
