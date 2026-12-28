# Sideloop setup

## Apps already installed by another tool

Sideloop uses one Apple account for all apps. **Recheck** reads matching profiles from the device and can show an expiry from a different signing team. It does not confirm that Sideloop can renew the installed copy.

Before signing, check which team installed the app and back up any data you need. AltServer includes the team ID in the app identifier. Switching teams can install a separate copy with separate data.

**No matching private key** means Sideloop cannot use the development certificate for this account. Signing in to the same account in Sideloadly does not transfer its key to the Pi. From 0.1.6, Sideloop stops if the team has certificates and none matches its local key. It never revokes a certificate to make room. Versions through 0.1.5 could revoke a certificate used by other apps.

Use the original tool for apps it signed. If Sideloop originally signed them, restore a trusted Sideloop backup containing the matching key in `/data/AltServerData`. Keep that backup private. Before restoring, back up the current app data as well.

Keep automatic checks off in Sideloop until you have planned the switch.

## First use

1. Start the app and open its web UI as a Home Assistant administrator. Use a secure HTTPS connection to Home Assistant. Set a unique Sideloop password and keep it separate from your Apple password.
2. Connect one unlocked iPhone or iPad to the Raspberry Pi with a USB data cable. In Sideloop, open **Settings → Pair New Device**. Tap **Trust** on the device and enter its passcode.
3. Wait for pairing to finish, then unplug the cable. Keep the device unlocked on the same LAN as the Pi. Allow about a minute for Wi-Fi discovery.
4. In **Settings**, add an IPA you trust and are entitled to install. Check which devices are selected. Enter a dedicated Apple ID and its regular password. App-specific passwords do not work with this version of Sideloop.
5. Start signing and enter the Apple verification code when prompted. On the device, trust the developer under **Settings → General → VPN & Device Management** and enable Developer Mode if iOS requests it.
6. Confirm the app opens. Under **Re-signing**, leave automatic checks enabled. Sideloop defaults to refreshing two days before expiry. Keep **Start on boot** enabled in Home Assistant.

## Wi-Fi refresh

The Pi can use Ethernet. The phone must be unlocked and reachable during installation and renewal. Guest Wi-Fi, client isolation and VLANs that block multicast discovery can prevent detection.

Check **Activity** for failures. The Home Assistant watchdog checks web availability only. It cannot confirm that a signature was renewed.

For a manual sign-in, the Home Assistant app log shows `AltServer requested a 2FA code` when AltServer asks for input. This records the prompt only. It cannot confirm delivery or acceptance of a code. Enter codes only in the verification form for a sign-in you started.

## Apple sign-in error `-20970`

Apple can return this error even with the correct password. [SideInstaller reported a change on December 25](https://github.com/FrizzleM/SideInstaller/blob/main/CHANGELOG.md) affecting clients that omit their name. Version 0.1.2 identifies the client as Sideloop.

Stop signing and turn off automatic checks. Verify your Apple account at [account.apple.com](https://account.apple.com/). If the account is locked, follow [Apple’s recovery instructions](https://support.apple.com/en-us/102640). Once you have confirmed access, re-enter the email address and regular password in Sideloop, save and try **Sign** once for a single app. Re-enable automatic checks only after success.

Sideloop pauses automatic signing after three detected Apple sign-in refusals across apps. Manual signing can still submit credentials. A successful refresh clears the refusal counter. The consecutive failures shown for an individual app include other kinds of failures too.

A pause message records a skipped check. It does not submit credentials again. **Recheck** reads existing profiles from the device and does not sign apps. Keep automatic checks off while investigating repeated refusals.

## Anisette errors

If you see `-29004` or `-22421`, stop manual retries and turn off automatic checks. Check **Activity** and the Anisette service status. Apple can reject the sign-in environment with `-29004` at the initial request, before password verification or 2FA, even if the Anisette service responds. A successful sign-in with another tool does not guarantee that Apple will accept this client.

Version 0.1.7 uses the same client serial at setup and sign-in. A previous setup can still produce the same refusal. Updating alone keeps its state. The Anisette warning means the selected provider's public `/v3/client_info` check failed. Sideloop checks again automatically without sending Apple credentials. A successful check confirms only that the provider returned usable metadata.

### Choose an Anisette server

1. Turn off **Settings → Re-signing → Automatic** in Sideloop. Install the update manually in Home Assistant.
2. If your current sign-in works, keep the default `new.ani.sidestore.io`. To use a separate setup after a persistent refusal, open **Home Assistant → Settings → Apps → Sideloop → Configuration**, choose `ani.sidestore.io` under `anisette_server`, save and restart Sideloop.
3. The first sign-in on an unused server prepares its own state and may ask for a verification code. Changing servers keeps the refusal counter, pairing records and signing keys. Keep automatic signing off until a manual renewal succeeds. Stop if Apple refuses the sign-in again.

Both hosts are on [SideStore's server list](https://servers.sidestore.io/servers.json). AltServer keeps a separate file per host in `/data/.config/sideloop-v2/AltServer/anisette-v3`. Select the original host to return to its saved state. The pre-0.1.5 directory `/data/.config/AltServer/anisette-v3` remains available for rollback.

## Access and backups

- Only Home Assistant Supervisor can reach the Ingress listener on TCP 19871. Keep TCP 19871 and local port 27015 free. Access is intended for administrators.
- USB access covers the host's raw USB bus. Host networking enables device discovery. Leave protection mode enabled.
- Sideloop stores the Apple password in plain text in `/data/config.env`. Pairing records, IPA files, session information and signing state also live under `/data`. Encrypt backups and restrict access to them. Never include these files in an issue report.
- Signing uses Apple services and the selected public Anisette v3 provider.
- Uploads are temporarily buffered on disk. Allow space for both the upload and the stored IPA. A proxy in front of Home Assistant may impose a lower upload limit.

## Verify the setup

After the first successful wireless installation, restart Sideloop with USB disconnected. Unlock the phone, confirm it appears again, and check the signature expiry after a manual refresh.
