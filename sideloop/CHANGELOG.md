# Changelog

## 0.1.7

- Use the same client serial during Anisette v3 provisioning and Apple sign-in. This addresses a [reported cause of `-29004`](https://github.com/FrizzleM/SideInstaller/releases/tag/v2.7.3) for newly provisioned identities. Existing identities stay in place.
- Choose between two SideStore servers in Home Assistant. The default stays `new.ani.sidestore.io`. Each server has separate state. Switching back restores the previous selection.
- Check the selected server's v3 metadata with a 10-second timeout. The interface now reports an Anisette check failure separately from device connection issues. It waits for the first check before showing either warning.
- Update manually with automatic signing off. The client now requires Anisette v3 so a temporary outage cannot switch it to the older protocol.

## 0.1.6

- Keep existing development certificates intact. If none matches the key cached by Sideloop, stop signing.
- Show the verification form only when AltServer requests a code. Log the prompt in the Home Assistant app log and prevent the terminal from echoing the code in job details.
- Verify TLS certificates for Apple sign-in and Anisette provisioning using the pinned Apple root and system roots.
- Report a missing signing key separately from Apple sign-in refusals. Skip profile checks after either failure.
- This update keeps the current Anisette state and does not resolve Apple's `-29004` rejection.

## 0.1.5

- Update manually. Disable automatic signing first. The first sign-in uses separate Anisette storage and may require a new verification code. The old state, pairing records and sign-in pause are preserved.
- Use the [iLoader 2.4.7 fallback](https://github.com/nab138/isideload/commit/629759e29850991b7af3874f7d3ea26a006b0b4f) in the Apple sign-in and 2FA HTTP headers when Anisette supplies an empty serial or `0`. Keep any other supplied value.

## 0.1.4

- Send the existing Anisette serial field as an HTTP header for Apple sign-in and two-factor authentication. This addresses a possible cause of `-29004` while keeping the saved identity.

## 0.1.3

- Remove the Windows iTunes recovery step and its extra sign-in attempt on Linux.
- Preserve the original Anisette error code (`-29004` or `-22421`) in the signing result and count the refusal towards the automatic pause.

## 0.1.2

- Identify Sideloop by name in Apple sign-in requests for compatibility with the reported December 25 change.
- Explain that `-20970` can occur with valid credentials.

## 0.1.1

- Report Apple sign-in errors during manual signing, including code `-20970`.
- Count manual refusals toward the existing three-failure pause for automatic signing.
- Clarify when a new provisioning profile could not be verified.

## 0.1.0

- Initial experimental ARM64 release for Home Assistant OS.
- USB pairing, Wi-Fi signing and automatic refresh through Sideloop.
- Admin Ingress access and persistent pairing records.
