# 开源远控打包

在 [Actions](https://github.com/pepedd864/open-remote-releases/actions/workflows/package.yml) 中运行 **Package OpenRemote**。默认构建[源码仓库](https://github.com/pepedd864/open-remote)的 `master`，也可以输入完整提交 SHA。每次运行固定同一个源码提交，各个产物的 `SOURCE_COMMIT.txt` 记录该版本。

| 产物 | 用途 |
| --- | --- |
| Windows x64 ZIP | 解压后运行 `OpenRemote.exe`，包含远控助手和虚拟显示驱动 |
| macOS ZIP | Apple Silicon 测试包，使用临时签名 |
| Android APK | 调试密钥签名的预览包，适合私有测试 |
| iOS ZIP | 未签名的设备版 `.app`，供构建验证 |
| Web 和 Linux | 信令服务可托管的网页包，以及 amd64、arm64 服务端 |

产物保存在当前运行的 **Artifacts**，保留 14 天。源码仓库只读 Deploy Key 的私钥由本仓库的 Actions secret `SOURCE_DEPLOY_KEY` 提供。
