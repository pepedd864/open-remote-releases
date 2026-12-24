# 构建和发布 OpenRemote

源码在 [open-remote](https://github.com/pepedd864/open-remote)，打包和发布在 [open-remote-releases](https://github.com/pepedd864/open-remote-releases)。两个工作流都从发布仓库的 `master` 手动运行。推送源码标签不会自动签名或发布。

## 1. 确定源码版本

1. 在源码仓库更新 `apps/openremote/pubspec.yaml`，例如 `0.3.3+119`。每次分发新构建都递增构建号，包括预发布。
2. 等待目标提交合入公开的 `master` 并通过源码 CI。运行 [Package OpenRemote](https://github.com/pepedd864/open-remote-releases/actions/workflows/package.yml)，保留 `verify_only`，在 `source_commit` 填入该提交的 40 位 SHA。日常试构建也可以留空，使用运行时的公开 `master`。不要同时填写 `source_tag` 和 `source_commit`。
3. 确认 Windows、macOS、Linux、Android、iOS、Web 和服务器试构建通过。此模式使用 Android 临时测试签名，macOS 不使用正式证书。仅暂存跨任务使用的 FFmpeg SDK 一天，不保留安装包。

## 2. 在源码仓库创建附注标签

在 **open-remote** 工作目录执行以下命令。以下以稳定版 `v0.3.3` 为例，将 `sha` 换成上一步验证过的公开源码提交号。

```bash
git fetch origin master --tags
sha='<40 位源码提交号>'
git merge-base --is-ancestor "$sha" origin/master &&
  git show "$sha:apps/openremote/pubspec.yaml" | grep '^version:'
```

核对版本和构建号后，只推送这一枚标签。

```bash
git tag -a v0.3.3 "$sha" -m "OpenRemote v0.3.3"
git push origin refs/tags/v0.3.3
```

两个仓库均保护 `v*` 标签，禁止移动和删除。若代码需要修复，另发新版本。预发布可使用 `v0.4.0-beta.1` 或 `v0.4.0-rc.1`，应用内仍使用数字版本，例如 `0.4.0+120`。

## 3. 从源码标签打包

在 **Package OpenRemote** 的 `source_tag` 填写完整标签（含 `v`），留空 `source_commit`。流程验证附注标签、公开主线归属、应用版本和该提交的主线 CI。各平台使用同一份完整提交号。下载 Flutter 依赖时严格遵守锁文件，每次限时 5 分钟，失败后重试一次。

| 目的 | 选项 | 输出 |
| --- | --- | --- |
| 仅检查标签和脚本 | 勾选 `verify_only` 和 `check_only` | 不编译、不签名 |
| 试构建 | 仅勾选 `verify_only` | 校验所有平台 |
| 离线签名准备 | 勾选 `verify_only` 和 `local_signing` | 保存 `offline-*` 产物，不能交给发布工作流。仅重试通用 Mac 包时另选 `macos_intel_retry` |
| 正式打包 | 取消 `verify_only`，其余选项保持默认。`macos_intel` 默认勾选，ARM 机器更快，但排队满 15 分钟会被 GitHub 取消，整次打包随之失败 | 编译完成后自动签名，再保存 `open-remote-*` 产物 14 天，不对外发布 |

所有平台编译成功后，Android 和 macOS 自动签名。编译任务拿不到签名密钥，签名任务不运行源码。

离线签名是备用方式，仅在 GitHub 无法签名时使用。在本机运行下面的命令。它同时启动完整打包和 Intel 机器上的 Mac 打包，先完成的 Mac 包留用，另一个自动取消，避免 ARM 机器排队时卡住发布。产物核对 SHA-256 和源码提交后存入指定的新目录。

```bash
python3 -B scripts/package_offline.py v0.3.3 /path/to/new-folder
```

正式打包前核对源码、打包脚本、依赖和签名配置。记录成功的运行 ID，并检查安装、升级、签名和随包提供的 FFmpeg 对应源码。

## 4. 发布安装包

运行 [Publish OpenRemote packages](https://github.com/pepedd864/open-remote-releases/actions/workflows/publish.yml)。`version` 填去掉 `v` 的版本号，`run_id` 填正式打包的运行 ID，`release_notes` 填更新说明。恢复同一版本的草稿时，额外填写 `draft_id`。

- 稳定版填写 `0.3.3` 这样的版本号，**取消勾选** `preview`。发布成功后，同一次运行会更新 Homebrew、签名更新清单并同步国内下载源。以 `mirror` 任务成功为准。
- 预发布填写 `0.4.0-beta.1` 或 `0.4.0-rc.1`，**勾选** `preview`。请在 GitHub 手动下载。当前客户端只识别数字版本，打包选项 `preview_updates` 不控制 GitHub 的发布渠道。

发布时会重新解析源码标签，逐组核对产物的标签、完整提交号和应用版本，核对上传后的 SHA-256，再公开草稿。发布说明中附源码链接，附件中的 `SOURCE_COMMIT.txt` 指向公开源码提交。发布仓库的同名标签指向打包脚本提交，两者的 SHA 可以不同。

同步需要 `update-feed` 环境中的 `UPDATE_FEED_KEY` 和 `CNB_TOKEN`。国内镜像用专门的 CNB 仓库，首次使用时先创建 `main` 分支。所有附件上传并校验后才更新 CNB 清单。同步失败可在原运行中选择 **Re-run failed jobs**，无需重新打包或发布。若已有新清单，请从 `master` 手动运行 [Sync release notes](https://github.com/pepedd864/open-remote-releases/actions/workflows/sync-update-feed.yml) 同步最新版本。

## 签名配置

构建从公开源码仓库取代码，无需部署密钥。签名材料存放在 `release-signing` 环境的 secrets 中。该环境仅允许 `master` 使用。勿将签名材料放入代码、日志和构建产物。

- Android 使用 `ANDROID_RELEASE_P12_BASE64`（正式密钥，别名 `openremote`）、`ANDROID_RELEASE_PASSWORD` 和 `ANDROID_PREVIOUS_KEYSTORE_BASE64`（旧密钥）。Android 13 及以上使用正式密钥，更早的系统继续使用旧密钥，两把都不能丢。[android-lineage.bin](scripts/android-lineage.bin) 是两把密钥之间的轮换证明，只含公开证书。签名后核对两张证书的指纹和适用系统版本。
- macOS 使用 `MACOS_CERT_P12_BASE64` 和 `MACOS_CERT_PASSWORD`。证书指纹固定在脚本中，与已安装的应用一致。iOS 提供未签名 IPA。

本地可运行 `python3 -B -m unittest discover -s scripts` 验证标签解析和发布逻辑，无需访问 GitHub 或使用签名材料。

### Windows 安装程序中文翻译

随仓库保存的 [ChineseSimplified.isl](scripts/ChineseSimplified.isl) 取自 [Inno Setup 6.4.3 官方仓库中的社区翻译](https://github.com/jrsoftware/issrc/blob/9254dce05d45fd804f64bc802d6353cd9d44755c/Files/Languages/Unofficial/ChineseSimplified.isl)，由 Zhenghan Yang 维护。固定提交为 `9254dce05d45fd804f64bc802d6353cd9d44755c`，原文件 SHA-256 为 `dceca9fea16ea057a64012ac8744a1eca7dc6ce3187d0c8991accbb539f2d4a0`。原样保留文件头和同提交的 [Inno Setup License](scripts/inno-license.txt)。打包从本地读取并校验语言文件。完全离线编译请通过 `-InnoSetupInstaller` 传入对应的 6.4.3 安装包。
