# Changelog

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
