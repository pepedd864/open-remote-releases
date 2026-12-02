<p align="center">
  <img src="assets/openremote.png" width="72" height="72" alt="OpenRemote 图标">
</p>

<h1 align="center">开源远控 · OpenRemote</h1>

<p align="center">下载客户端预览包和自建服务端。</p>

<p align="center">
  <a href="https://github.com/pepedd864/open-remote-releases/actions/runs/46773800600#artifacts"><strong>↓ 下载已验证构建</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/pepedd864/open-remote-releases/actions/workflows/package.yml">构建记录</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/pepedd864/open-remote">项目源码</a>
</p>

<p align="center">
  <a href="https://github.com/pepedd864/open-remote-releases/actions/workflows/package.yml">
    <img src="https://github.com/pepedd864/open-remote-releases/actions/workflows/package.yml/badge.svg?branch=master" alt="打包状态">
  </a>
</p>

---

**已验证构建 · 2026-12-02 · `d066093`**

下载文件位于构建详情页的 **Artifacts** 区域，保留 14 天。链接过期后，可从构建记录打开最近一次成功的运行。

## 客户端

| 平台 | 下载格式 | 使用方式 |
| --- | --- | --- |
| **Windows** | x64 · ZIP | 完整解压后运行 `OpenRemote.exe`。包内含远控助手和虚拟显示驱动。 |
| **macOS** | Apple Silicon · ZIP | 解压后打开 `OpenRemote.app`。预览包采用临时签名。 |
| **Android** | ARM64 / x86-64 · APK | 调试签名预览包，可安装试用。 |
| **iOS** | 设备版 `.app` · ZIP | 未签名构建，供编译验证。 |

## 自建服务端与 Web

Web 和 Linux 服务端放在同一个 `web-and-linux-server` 下载项。用信令服务托管网页客户端。

| 用途 | 文件 |
| --- | --- |
| Linux · x64 | `open-remote-linux-amd64.tar.gz` |
| Linux · ARM64 | `open-remote-linux-arm64.tar.gz` |
| 网页客户端 | `open-remote-web.tar.gz` |

## 触发构建

1. 打开 **Actions → Package OpenRemote**，选择 **Run workflow**。
2. 默认构建源码仓库的 `master`。要构建指定版本，填写完整的 `source_commit`。
3. 构建完成后，在本次运行的 **Artifacts** 下载。每个产物都附有 `SOURCE_COMMIT.txt`，可核对实际使用的源码提交。

构建通过只读 Deploy Key 检出源码，密钥由本仓库的 Actions secret `SOURCE_DEPLOY_KEY` 提供。[打包配置](.github/workflows/package.yml)
