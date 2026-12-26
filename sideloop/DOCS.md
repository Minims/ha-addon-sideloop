# Sideloop setup

## First use

1. Start the app and open its web UI as a Home Assistant administrator. Use a secure HTTPS connection to Home Assistant. Set a unique Sideloop password and keep it separate from your Apple password.
2. Connect one unlocked iPhone or iPad to the Raspberry Pi with a USB data cable. In Sideloop, open **Settings → Pair New Device**. Tap **Trust** on the device and enter its passcode.
3. Wait for pairing to finish, then unplug the cable. Keep the device unlocked on the same LAN as the Pi. Allow about a minute for Wi-Fi discovery.
4. In **Settings**, add an IPA you trust and are entitled to install. Check which devices are selected. Enter a dedicated Apple ID and its regular password. App-specific passwords do not work with this version of Sideloop.
5. Start signing and enter the Apple verification code when prompted. On the device, trust the developer under **Settings → General → VPN & Device Management** and enable Developer Mode if iOS requests it.
6. Confirm the app opens. Under **Re-signing**, leave automatic checks enabled. Sideloop defaults to refreshing two days before expiry. Keep **Start on boot** enabled in Home Assistant.

## Wi-Fi refresh

The Pi can use Ethernet. The phone must be unlocked and reachable during installation and renewal. Guest Wi-Fi, client isolation and VLANs that block multicast discovery can prevent detection.

Check **Activity** for failures. If Apple rejects repeated sign-ins, Sideloop pauses automatic signing. Check the credentials and try **Sign** manually. The Home Assistant watchdog checks web availability only. It cannot confirm that a signature was renewed.

## Access and backups

- Only Home Assistant Supervisor can reach the Ingress listener on TCP 19871. Keep TCP 19871 and local port 27015 free. Access is intended for administrators.
- USB access covers the host's raw USB bus. Host networking enables device discovery. Leave protection mode enabled.
- Sideloop stores the Apple password in plain text in `/data/config.env`. Pairing records, IPA files, session information and signing state also live under `/data`. Encrypt backups and restrict access to them. Never include these files in an issue report.
- Signing uses Apple services and the [upstream default](https://github.com/filippofinke/sideloop#notes) public anisette service at `https://new.ani.sidestore.io`.
- Uploads are temporarily buffered on disk. Allow space for both the upload and the stored IPA. A proxy in front of Home Assistant may impose a lower upload limit.

## Verify the setup

After the first successful wireless installation, restart Sideloop with USB disconnected. Unlock the phone, confirm it appears again, and check the signature expiry after a manual refresh.
