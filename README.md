# Sideloop for Home Assistant

[![Build](https://github.com/Minims/ha-addon-sideloop/actions/workflows/build.yaml/badge.svg)](https://github.com/Minims/ha-addon-sideloop/actions/workflows/build.yaml)

Run [Sideloop](https://github.com/filippofinke/sideloop) on Home Assistant OS for ARM64, including Raspberry Pi 5. Pair an iPhone or iPad once over USB, then install and refresh your own IPA files over Wi-Fi.

**Experimental.** The device must be unlocked and reachable on the same local network during a refresh. Use a dedicated Apple account. Sideloop saves its password in the app's private data, which can be included in backups.

## Install

1. Open **Settings → Apps → Install app → ⋮ → Repositories** in Home Assistant.
2. Add `https://github.com/Minims/ha-addon-sideloop`.
3. Install and start **Sideloop**, then select **Open web UI**. Enable **Show in sidebar** for quick access.
4. Follow the [pairing and signing guide](sideloop/DOCS.md).

## Build

On an ARM64 Linux machine with Docker, run the following from the repository root.

```sh
docker build -t sideloop-test sideloop
docker run --rm --network none -i --entrypoint python3 sideloop-test - < tests/signin.py
tests/ingress.sh sideloop-test
```

The Ingress test also checks Anisette provider selection and service status offline. It creates an isolated Docker network using `172.30.32.0/23`. Run it on a separate build host where that subnet is free. No Apple account or iPhone is required.

A push to `main` that changes the add-on builds and tests the image on an ARM64 runner. The workflow publishes the version from `sideloop/config.yaml`. Make the GHCR package public after the first successful build so Supervisor can pull it.

For local builds, copy the `sideloop` directory to `/addons/sideloop` and remove the `image` line from the local copy of `config.yaml`. Reload the store and install the local app. Building AltServer on a Pi needs internet access, free disk space and time.

## Sources and licenses

- Home Assistant packaging is available under the [MIT license](LICENSE).
- [Sideloop and its icon](https://github.com/filippofinke/sideloop/tree/3fcbd6c296c12c5976592f7f8321c6e10426a99d) © 2026 Filippo Finke, [MIT](sideloop/LICENSE.sideloop). The [Ingress patch](sideloop/ingress.patch) adapts the server and upload paths. The [Anisette patch](sideloop/health.patch) selects the provider and checks its v3 metadata.
- [AltServer-Linux source](https://github.com/jaakkopalvaila/AltServer-Linux/tree/8ab21362e47e7d24e18f54ad8a39a4400cf97ebe) (AGPL-3.0) is built with [Sideloop's patches](https://github.com/filippofinke/sideloop/tree/3fcbd6c296c12c5976592f7f8321c6e10426a99d/altserver) plus our [sign-in headers](sideloop/client-name.patch), [Linux error handling](sideloop/anisette.patch), [certificate protection](sideloop/certificates.patch) and [TLS verification](sideloop/tls.patch) changes using the [Dockerfile](sideloop/Dockerfile).
- [netmuxd v0.4.3 source](https://github.com/jkcoxson/netmuxd/tree/v0.4.3) (LGPL-2.1).
