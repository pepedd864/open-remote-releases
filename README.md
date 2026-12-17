<p align="center">
  <img src="assets/openremote.png" width="72" height="72" alt="OpenRemote">
</p>

<h1 align="center">开源远控 · OpenRemote</h1>

<p align="center">用电脑或手机远程控制你的电脑。</p>

<p align="center">
  <a href="https://github.com/pepedd864/open-remote-releases/releases"><strong>OpenRemote 发布与下载</strong></a>
</p>

## 安装

新版安装包发布后，可在发布页按平台下载。

| 平台 | 文件 | 安装方式 |
| --- | --- | --- |
| Windows x64 | `open-remote-windows-x64.zip` | 完整解压后运行 `OpenRemote.exe`。 |
| macOS Apple Silicon | `open-remote-macos-arm64.zip` | 解压后将 `OpenRemote.app` 拖到「应用程序」。 |
| Android | `open-remote-android-preview.apk` | 在手机上打开 APK 安装。 |
| iOS | `open-remote-ios-unsigned-preview.zip` | iPhone / iPad 预览包，需签名后安装。 |
| Linux x86_64（Ubuntu / Debian） | `open-remote-linux-x64.deb` | 运行 `sudo apt install ./open-remote-linux-x64.deb`。 |

### 用 Homebrew 安装 macOS 客户端

Homebrew 安装包发布后，可运行以下命令。

```bash
brew tap pepedd864/open-remote https://github.com/pepedd864/open-remote-releases.git
brew install --cask open-remote
```

如果 Homebrew 提示需要信任安装源，运行 `brew trust pepedd864/open-remote` 后重新安装。

更新时运行 `brew update`，再运行 `brew upgrade --cask open-remote`。

## 开始使用

在两台设备上打开 OpenRemote，填写同一个服务器地址并登录同一个账号。在设备列表里选中要控制的电脑，然后发起远控。

如果要自建服务器，从下载页选择对应架构的服务端包 `open-remote-server-linux-amd64.tar.gz` 或 `open-remote-server-linux-arm64.tar.gz`，解压后运行 `./open-remote signal --help` 查看启动参数。
