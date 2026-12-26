<p align="center">
  <img src="assets/openremote.png" width="72" height="72" alt="OpenRemote">
</p>

<h1 align="center">OpenRemote</h1>

<p align="center">Control your computers from another computer, phone, or tablet. Host your own server if you need remote access outside your LAN.</p>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://github.com/pepedd864/open-remote-releases/releases/latest"><strong>Download Latest</strong></a>
  · <a href="https://cnb.cool/openremote-app/open-remote-release/-/releases/latest"><strong>China Mirror (CNB)</strong></a>
  · <a href="https://github.com/pepedd864/open-remote-releases/releases">Release Notes</a>
  · <a href="https://github.com/pepedd864/open-remote">Source Code</a>
  · <a href="https://github.com/pepedd864/open-remote-releases/issues">Issues</a>
</p>

<p align="center">QQ group (mainly in Chinese): <strong>1097100424</strong></p>

> [!WARNING]
> **Security notice: remote access gives the other side control of your computer. Read this before you start.**
>
> - **Download only from the official source.** Installers are published only at [open-remote-releases](https://github.com/pepedd864/open-remote-releases/releases/latest) and on our official [CNB mirror](https://cnb.cool/openremote-app/open-remote-release/-/releases). Do not install copies from chat groups, file-sharing sites or other people. They may contain a backdoor.
> - **Always use HTTPS when self-hosting.** HTTP sends passwords and sign-in tokens in plain text. Anyone on the same network may capture them and take over your devices. Use HTTP only for local testing, and do not patch out the client's restriction.
> - **Do not use a stranger's server.** Its administrator can see your account, devices and connection records. A malicious server may also impersonate your devices.
> - **Never let a stranger control your device.** Anyone claiming to be support, the police or your bank who asks you to install software, share a code or approve a pairing may be a scammer.
> - **Pair only with devices you trust.** A paired device can control the desktop, read and write files, and use the terminal. If a device is lost or given away, unpair it and remove it from your account immediately.
> - **Protect your server.** Use strong passwords and two-factor authentication, keep `.env` and secrets private, and keep the server and clients up to date.
> - **Control only devices you are authorized to use.** Accessing or monitoring someone else's device without consent may be illegal.

> [!WARNING]
> **安全提示：远程控制权限等于把电脑交给对方，请先读完再使用。**
>
> - **只从官方渠道下载。** 安装包只在 [open-remote-releases](https://github.com/pepedd864/open-remote-releases/releases/latest) 和官方国内镜像 [CNB](https://cnb.cool/openremote-app/open-remote-release/-/releases) 发布。不要安装群文件、网盘或他人转发的安装包，它们可能被植入后门。
> - **自建服务必须使用 HTTPS。** HTTP 会明文传输密码和登录凭证，同一网络里的人可能截获并控制你的设备。HTTP 只用于本机调试，不要为了省事改掉客户端的限制。
> - **不要使用陌生人提供的服务器。** 服务器管理员能看到账号、设备和连接记录，恶意服务器还可能冒充你的设备。
> - **不要让陌生人远程控制。** 自称客服、警察或银行人员，要求你安装软件、提供验证码或确认配对的，都可能是诈骗。
> - **只配对自己信任的设备。** 配对后对方可以直接控制桌面、读写文件和使用终端。设备丢失或转让后，请立即取消配对并移出账号。
> - **保管好服务器。** 使用强密码并开启两步验证，不要公开 `.env` 和密钥，及时更新服务端和客户端。
> - **只控制你有权使用的设备。** 未经同意控制或监视他人设备可能违法。

## What It Does

- **Remote desktop**: view and control remote screens with keyboard and mouse, including multi-monitor support, virtual displays, system audio, and 360° relative mouse mode.
- **Control from phone or tablet**: direct touch (including native 10-finger multi-touch on Windows hosts), trackpad mode, virtual keys, and game controller support for Windows hosts.
- **File transfer and remote terminal**: use independently without opening a desktop session.
- **Remote assistance**: connect temporarily with an assistance code to help someone else.
- **LAN & overlay network pairing**: pair directly on the same LAN or overlay network (such as Tailscale) without an account or server.
- **Direct connection first**: video stays peer-to-peer whenever possible and falls back to your relay server automatically when needed.

## Download

Click a link below to download the latest version. If GitHub is slow in mainland China, use the official [CNB mirror](https://cnb.cool/openremote-app/open-remote-release/-/releases) (files and checksums are identical to GitHub).

| Your device | GitHub Download | China Mirror (CNB) | Can be controlled |
| --- | --- | --- | :---: |
| Windows (64-bit) | [Installer][win-setup] (Recommended) · [Portable ZIP][win-zip] | [Installer][cn-win-setup] · [Portable ZIP][cn-win-zip] | ✓ |
| Mac (Apple Silicon, macOS 12+) | [DMG][mac-dmg] (Recommended) · [ZIP][mac-zip] | [DMG][cn-mac-dmg] · [ZIP][cn-mac-zip] | ✓ |
| Linux (Ubuntu / Debian, 64-bit) | [deb package][linux] | [deb package][cn-linux] | ✓ |
| Android 7.0+ | [APK][android] | [APK][cn-android] | — |
| iPhone / iPad (iOS 15+) | [IPA][ios] (unsigned, self-sign) | [IPA][cn-ios] | — |

[win-setup]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-windows-x64-setup.exe
[win-zip]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-windows-x64.zip
[mac-dmg]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-macos-arm64.dmg
[mac-zip]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-macos-arm64.zip
[linux]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-linux-x64.deb
[android]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-android.apk
[ios]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-ios.ipa
[cn-win-setup]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-windows-x64-setup.exe
[cn-win-zip]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-windows-x64.zip
[cn-mac-dmg]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-macos-arm64.dmg
[cn-mac-zip]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-macos-arm64.zip
[cn-linux]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-linux-x64.deb
[cn-android]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-android.apk
[cn-ios]: https://cnb.cool/openremote-app/open-remote-release/-/releases/latest/download/open-remote-ios.ipa

## Installation

### Windows

Run the installer and approve the administrator prompt. It installs to Program Files by default; keeping **Install System Helper (Recommended)** checked lets remote sessions view and interact with the lock screen, sign-in screen, and UAC prompts. You can uncheck it and future upgrades will remember your choice. For silent installs, pass `/TASKS=""` to skip the helper. Installing per-user with `/CURRENTUSER` does not include the helper.

If upgrading from 0.3.2 or earlier, exit the app first and run the new installer to migrate your accounts and settings automatically. If an older in-app update asks for administrator privileges, use the installer directly. Launch the installer by double-clicking it from your normal desktop; manually running it as administrator may skip legacy migration and auto-launch.

For the portable ZIP, **extract all files** before running `OpenRemote.exe`. You can install the system helper manually from Settings (its files are placed in Program Files). Updating an installed build—or a portable build with the helper enabled—prompts once for elevation and verifies the release checksum online; canceling keeps your current version.

Keep the app and system helper on the same version. If you see a version mismatch warning, update both with the same installer (or extract the portable ZIP into the same folder and update the helper in Settings). View-only sessions are not permitted to send keyboard/mouse input, unlock, or send Ctrl+Alt+Del through the helper.

If Windows SmartScreen shows "Windows protected your PC", click **More info** → **Run anyway**.

### Mac

1. Open the DMG and drag OpenRemote into **Applications**.
2. The app is not notarized by Apple, so macOS may block it on first launch. Open **System Settings → Privacy & Security** and click **Open Anyway**.
3. To let other devices control this Mac, follow the in-app guide to enable **Screen Recording** and **Accessibility**.

You can also install with Homebrew:

```bash
brew tap pepedd864/open-remote https://github.com/pepedd864/open-remote-releases.git
brew install --cask open-remote
```

### Linux

Run in your download folder:

```bash
sudo apt install ./open-remote-linux-x64.deb
```

To let other devices control a Linux computer, sign in to an X11 (Xorg) session; Wayland hosting is not supported yet.

### Android

Open the APK on your phone and allow installing apps from unknown sources when prompted. Install newer versions directly over the existing app. Starting with 0.4.0, OpenRemote uses its new release signing key—on Android 13+, downgrading back to older releases is not supported.

### iPhone / iPad

The IPA is unsigned. Sign and sideload it with your own Apple account using a tool such as Sideloadly or AltStore.

## Getting Started

**On the same local network**, no account is needed:

1. Install OpenRemote on both devices and allow local network access.
2. Choose **LAN Pairing**, then select the computer you want to control.
3. Verify that the six-digit code matches on both devices and confirm on each side.

You can also pair across an overlay network (such as Tailscale). On the host computer, open **Local Pairing Code & Address**, switch to the overlay address, and enter it (or scan the QR code on mobile) from the controller.

**Across different networks**, sign in to a server:

1. Configure both devices with the **same server address**.
2. Sign in to the **same account**. If your phone is already signed in, you can scan the desktop QR code to sign in.
3. Click the computer in your device list to start a remote session.

Official builds come pre-filled with a signaling-only server (no relay), which works when both devices can connect directly. If you need relay support, host your own server.

To help someone once without sharing an account, ask them for their assistance code and enter it under **Assist**.

## FAQ

**Connection failed or dropped unexpectedly?**
Check the error reason and suggested fix shown in the app, and update both devices to the latest release. If it reports that a direct connection failed and the server has no relay, switch networks or put both devices on the same LAN or overlay network.

**My computer is not showing up in the device list?**
Verify that both devices use the same server address and account, and that OpenRemote is running on the host computer.

**How do I report a bug?**
Export diagnostic logs in Settings, then open **Help & Feedback** from the app menu or mobile **Me** tab and describe your OS version and reproduction steps. GitHub Issues are public—review your logs before uploading to make sure they contain nothing private.

## Self-Hosting

The server handles accounts, the device directory, and connection signaling. You need a Linux server, a domain name, and an SMTP account to send verification emails.

> Account registration requires SMTP because verification codes are sent by email.

1. Download and extract the server binary: [x86_64][srv-amd64] · [ARM64][srv-arm64]

2. Generate two distinct secrets (one host key and one relay secret):

   ```bash
   ./open-remote generate-secret
   ```

3. Set environment variables and start the signaling server:

   ```bash
   export OPENREMOTE_HOST_KEY='first-secret'
   export OPENREMOTE_TURN_SECRET='second-secret'
   export OPENREMOTE_SMTP_HOST='smtp.example.com'
   export OPENREMOTE_SMTP_PORT='587'
   export OPENREMOTE_SMTP_USER='smtp-user'
   export OPENREMOTE_SMTP_PASS='smtp-password'
   export OPENREMOTE_SMTP_FROM='noreply@example.com'

   ./open-remote signal \
     -listen 127.0.0.1:8080 \
     -trusted-proxy-ip 127.0.0.1 \
     -account-dir ./accounts \
     -stun-url stun:your-domain:3478 \
     -turn-url 'turn:your-domain:3478?transport=udp' \
     -turn-tcp-url 'turn:your-domain:3478?transport=tcp'
   ```

4. Start the TURN relay with the same relay secret for devices that cannot connect directly:

   ```bash
   export OPENREMOTE_TURN_SECRET='second-secret'
   ./open-remote relay -listen 0.0.0.0:3478 -relay-bind 0.0.0.0 -public-ip YOUR_PUBLIC_IP -tcp
   ```

5. Put Caddy or Nginx in front of `127.0.0.1:8080` with HTTPS, and overwrite the `X-Real-IP` header with the visitor's real IP. Public servers must use HTTPS.

6. Open TCP ports 80, 443, and 3478, plus UDP ports 3478 and 49160–49259 in your firewall.

Run `./open-remote signal --help` and `./open-remote relay --help` to see all flags.

[srv-amd64]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-server-linux-amd64.tar.gz
[srv-arm64]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-server-linux-arm64.tar.gz

## Corresponding Source Code

Starting from v0.3.1, select the matching version tag on the [source repository tags page](https://github.com/pepedd864/open-remote/tags) to view or download the exact application source code. Each release includes `SOURCE_COMMIT.txt` with the full source commit SHA. Note that GitHub's auto-generated `Source code` archives at the bottom of each release here only contain packaging scripts from this release repository.

## Verify Downloads

Every release includes [SHA256SUMS.txt](https://github.com/pepedd864/open-remote-releases/releases/latest/download/SHA256SUMS.txt). On macOS or Linux, run `shasum -a 256 <filename>` in your download directory and compare the output.
