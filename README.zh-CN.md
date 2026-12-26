<p align="center">
  <img src="assets/openremote.png" width="72" height="72" alt="OpenRemote">
</p>

<h1 align="center">开源远控 · OpenRemote</h1>

<p align="center">用电脑、手机或平板，远程控制你的另一台电脑。服务器可以自己搭。</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="https://github.com/pepedd864/open-remote-releases/releases/latest"><strong>下载最新版</strong></a>
  · <a href="https://cnb.cool/openremote-app/open-remote-release/-/releases/latest"><strong>国内下载（CNB）</strong></a>
  · <a href="https://github.com/pepedd864/open-remote-releases/releases">更新记录</a>
  · <a href="https://github.com/pepedd864/open-remote">源代码</a>
  · <a href="https://github.com/pepedd864/open-remote-releases/issues">反馈问题</a>
</p>

<p align="center">QQ 交流群：<strong>1097100424</strong></p>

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

## 能做什么

- **远程桌面**：看画面、用键盘鼠标操作，支持多显示器、虚拟屏、声音和 360° 相对鼠标模式。
- **手机、平板控制电脑**：支持屏幕触控（含 Windows 被控端原生十指触控）、触控板指针与虚拟按键；手机连接手柄后可控制 Windows 电脑。
- **文件传输和远程终端**：不用打开远程桌面也能单独使用。
- **协助别人**：对方给你协助码，你就能连过去帮忙。
- **局域网与组网配对**：同一局域网或同一组网（如 Tailscale）内的两台设备可以直接配对，不需要账号。
- **优先直连**：两台设备能直接连上时，画面不经过服务器。连不上时，如果服务器提供中继，会自动改走中继。

## 下载

点链接直接下载最新版。国内访问 GitHub 较慢时，请用「国内下载」，文件来自官方 [CNB 镜像](https://cnb.cool/openremote-app/open-remote-release/-/releases)，内容和 GitHub 相同。

| 你的设备 | GitHub 下载 | 国内下载（CNB） | 可以被控制 |
| --- | --- | --- | :---: |
| Windows（64 位） | [安装程序][win-setup]（推荐） · [免安装压缩包][win-zip] | [安装程序][cn-win-setup] · [免安装压缩包][cn-win-zip] | ✓ |
| Mac（M 系列芯片，macOS 12 或以上） | [DMG][mac-dmg]（推荐） · [压缩包][mac-zip] | [DMG][cn-mac-dmg] · [压缩包][cn-mac-zip] | ✓ |
| Linux（Ubuntu / Debian，64 位） | [deb 安装包][linux] | [deb 安装包][cn-linux] | ✓ |
| Android 7.0 或以上 | [APK][android] | [APK][cn-android] | — |
| iPhone / iPad（iOS 15 或以上） | [IPA][ios]，需自己签名 | [IPA][cn-ios] | — |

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

## 安装

### Windows

运行安装程序并允许管理员授权。默认安装到 Program Files，勾选「安装系统助手（推荐）」后，可以远程操作锁屏、登录界面和管理员权限弹窗。可取消勾选，升级会记住选择。静默安装可传 `/TASKS=""` 关闭助手。使用 `/CURRENTUSER` 仅为当前用户安装时，不提供此选项。

0.3.2 及更早版本请先退出应用，运行新版安装程序迁移，保留账号和设置。旧版应用内更新若提示管理员权限，请直接使用安装程序。请从普通桌面双击启动安装程序。如果手动以管理员身份运行，旧版迁移和自动启动可能跳过。

免安装版请先**完整解压**，再运行 `OpenRemote.exe`。可在设置里手动安装系统助手。助手文件会单独保存到 Program Files。应用内更新安装版或已启用助手的免安装版时，需要确认一次 Windows 授权并联网核对发布校验值。取消授权将保留原版本。

系统助手与应用需配套使用。看到版本不匹配提示时，请使用同一版安装程序更新两者。免安装版请完整解压到原目录，再在设置里更新系统助手。仅观看会话不允许通过助手操作键鼠、解锁或发送 Ctrl+Alt+Del。

如果系统提示“Windows 已保护你的电脑”，点「更多信息」→「仍要运行」。

### Mac

1. 打开 DMG，把 OpenRemote 拖到「应用程序」。
2. 安装包没有经过苹果公证，第一次打开可能被拦下。到「系统设置 → 隐私与安全性」，点「仍要打开」。
3. 要让别人控制这台 Mac，按应用里的提示打开「屏幕录制」和「辅助功能」权限。

也可以用 Homebrew 安装：

```bash
brew tap pepedd864/open-remote https://github.com/pepedd864/open-remote-releases.git
brew install --cask open-remote
```

### Linux

在下载目录运行：

```bash
sudo apt install ./open-remote-linux-x64.deb
```

要让别人控制这台 Linux 电脑，登录时请选 X11（Xorg）桌面，暂不支持 Wayland。

### Android

在手机上打开 APK，按提示允许安装未知来源的应用。升级时直接覆盖安装。0.4.0 换了正式签名，Android 13 及以上升级后，不能直接换回旧版。

### iPhone / iPad

IPA 没有签名，需要用 Sideloadly、AltStore 这类工具，以自己的 Apple 账号签名后安装。

## 开始使用

**在同一个局域网里**，不需要账号：

1. 两台设备都装好 OpenRemote，允许访问本地网络。
2. 选择「局域网配对」，再选中要控制的电脑。
3. 核对两端的六位数字，一致后分别确认。

两台设备加入同一个组网（如 Tailscale）时也可以这样配对。先在被控电脑上打开「本机配对码与地址」，切换到组网地址，再到另一台设备上选「输入被控端地址」填写，或用手机扫码。

**不在同一个网络时**，需要登录：

1. 两台设备使用**同一个服务器地址**。
2. 登录**同一个账号**。手机已经登录的话，可以直接扫电脑上的二维码登录。
3. 在设备列表里点要控制的电脑，发起远控。

安装包已预填一个服务器地址。该服务器只提供登录和信令，不提供中继，两台设备能够直连时才能使用。需要中继时，请自己搭服务器。

只想临时帮别人一次，不用登录同一个账号：让对方把协助码发给你，在「协助」里输入。

## 常见问题

**连接失败或突然断开怎么办？**
先看界面上显示的原因和处理办法，并把两端更新到最新版。如果提示无法直连且服务器没有提供中继，请换个网络，或让两台设备连到同一个局域网或组网。

**设备列表里看不到电脑？**
检查两台设备的服务器地址和账号是否一样，以及那台电脑上的 OpenRemote 是否开着。

**怎么反馈问题？**
在应用设置里「导出诊断日志」，再从应用菜单或手机「我的」页打开「帮助与反馈」，说明系统版本和操作步骤。Issues 是公开的，上传日志前请先确认里面没有你不想公开的内容。

## 自己搭服务器

服务器负责账号、设备列表和帮两台设备建立连接。需要一台 Linux 服务器、一个域名和一个能发邮件的 SMTP 账号。

> 没有配置邮件服务就不能注册账号，因为注册需要邮箱验证码。

1. 下载服务端并解压：[x86_64][srv-amd64] · [ARM64][srv-arm64]

2. 生成两个不同的密钥，分别用作主机密钥和中继密钥：

   ```bash
   ./open-remote generate-secret
   ```

3. 设置环境变量，然后启动账号服务：

   ```bash
   export OPENREMOTE_HOST_KEY='第一个密钥'
   export OPENREMOTE_TURN_SECRET='第二个密钥'
   export OPENREMOTE_SMTP_HOST='smtp.example.com'
   export OPENREMOTE_SMTP_PORT='587'
   export OPENREMOTE_SMTP_USER='邮箱账号'
   export OPENREMOTE_SMTP_PASS='邮箱密码或授权码'
   export OPENREMOTE_SMTP_FROM='发件邮箱'

   ./open-remote signal \
     -listen 127.0.0.1:8080 \
     -trusted-proxy-ip 127.0.0.1 \
     -account-dir ./accounts \
     -stun-url stun:你的域名:3478 \
     -turn-url 'turn:你的域名:3478?transport=udp' \
     -turn-tcp-url 'turn:你的域名:3478?transport=tcp'
   ```

4. 设备之间不能直连时要靠中继。用同一个中继密钥，另外启动它：

   ```bash
   export OPENREMOTE_TURN_SECRET='第二个密钥'
   ./open-remote relay -listen 0.0.0.0:3478 -relay-bind 0.0.0.0 -public-ip 服务器公网IP -tcp
   ```

5. 用 Caddy 或 Nginx 给 `127.0.0.1:8080` 配上 HTTPS，并让它用访客的真实 IP 覆盖 `X-Real-IP` 请求头。公网地址必须用 HTTPS。

6. 防火墙放行 TCP 80、443、3478，以及 UDP 3478 和 49160–49259。

全部参数用 `./open-remote signal --help` 和 `./open-remote relay --help` 查看。

[srv-amd64]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-server-linux-amd64.tar.gz
[srv-arm64]: https://github.com/pepedd864/open-remote-releases/releases/latest/download/open-remote-server-linux-arm64.tar.gz

## 查找对应源码

从 v0.3.1 起，在[源码仓库的标签页](https://github.com/pepedd864/open-remote/tags)选择与安装包相同的版本号，即可查看或下载应用源码。发布附件中的 `SOURCE_COMMIT.txt` 记录完整源码提交号。GitHub 在本仓库的 Release 底部自动生成的 `Source code` 压缩包只包含发布仓库的文件。

## 校验下载文件

每个版本都附带 [SHA256SUMS.txt](https://github.com/pepedd864/open-remote-releases/releases/latest/download/SHA256SUMS.txt)。在 Mac 或 Linux 的下载目录运行 `shasum -a 256 文件名`，和里面的值对比即可。
