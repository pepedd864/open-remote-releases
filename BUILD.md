# 构建和发布 OpenRemote

在发布仓库的 Actions 里选择 **Package OpenRemote**，从 master 运行。工作流只接受源码仓库 `pepedd864/open-remote` 的 master 或其历史提交。留空时取当前 master。正式打包前请核对源码版本标签并填写它对应的完整 40 位提交号。每个任务使用同一提交，避免构建期间分支更新导致版本不一致。

- 默认勾选 `verify_only`。验证 Windows、macOS、Linux、Android、iOS、Web 和服务器。Android 使用临时测试签名，macOS 不使用正式证书。只暂存跨任务使用的 FFmpeg SDK 一天，不保存应用安装包。试构建不能用于发布。
- 正式打包时取消勾选。先在受信任的构建环境配置签名，核对源码、构建脚本和依赖后再运行。打包成功仅保存 Actions 构建产物。
- 核验安装、升级、签名、对应源码和 FFmpeg 源码包后，单独运行 **Publish OpenRemote packages**。填写应用版本及正式打包的 run ID，检查是否为预发布。发布步骤核对产物、源码提交及版本，并生成 SHA256SUMS.txt。

## 签名配置

构建从公开源码仓库取代码，无需部署密钥。正式包使用以下 Actions secrets，勿将签名材料放入代码、日志和构建产物。

- Android 使用 `ANDROID_KEYSTORE_BASE64`、`ANDROID_KEY_ALIAS`、`ANDROID_STORE_PASSWORD` 和 `ANDROID_KEY_PASSWORD`。签名后核对证书指纹，确保和已安装的正式版一致。
- macOS 使用 `MACOS_CERT_P12_BASE64`、`MACOS_CERT_PASSWORD` 和 `MACOS_CERT_SHA1`。使用与已安装应用一致的签名身份和指定要求。iOS 提供未签名 IPA。

本地可运行 `python3 -B scripts/test_publish_release.py` 验证产物收集逻辑，无需访问 GitHub 或使用签名材料。

### Windows 安装程序中文翻译

随仓库保存的 [ChineseSimplified.isl](scripts/ChineseSimplified.isl) 取自 [Inno Setup 6.4.3 官方仓库中的社区翻译](https://github.com/jrsoftware/issrc/blob/9254dce05d45fd804f64bc802d6353cd9d44755c/Files/Languages/Unofficial/ChineseSimplified.isl)，由 Zhenghan Yang 维护。固定提交为 `9254dce05d45fd804f64bc802d6353cd9d44755c`，原文件 SHA-256 为 `dceca9fea16ea057a64012ac8744a1eca7dc6ce3187d0c8991accbb539f2d4a0`。原样保留文件头和同提交的 [Inno Setup License](scripts/inno-license.txt)。打包从本地读取并校验语言文件。完全离线编译请通过 `-InnoSetupInstaller` 传入对应的 6.4.3 安装包。
