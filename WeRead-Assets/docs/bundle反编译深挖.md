# 微信读书 10.3.1 RN bundle 反编译深挖

> 工具：`hermes-decomp v0.2.4`（`/usr/local/bin/hermes-decomp`）
> 对象：`assets/bundles_hbc/`（10.3.1 的 39 个 Hermes 字节码 bundle，HBC v96）
> 产物：反编译 JS 存 `assets/bundles_decompiled/`（141MB，可再生，不入库）

## 1. 反编译概况

全部 39 个 bundle 反编译成功，总计约 300 万行 JS。反编译产物可直接 grep，含完整页面逻辑、样式、资源路径。

常用命令：
```bash
hermes-decomp info <hbc>                  # 头部（版本/函数数/字符串数）
hermes-decomp decompile <hbc> -o out.js   # 反编译成可读 JS
hermes-decomp modules <hbc>               # 列出 Metro 模块
hermes-decomp extract <hbc>               # 按模块拆成单独文件
hermes-decomp secrets <hbc>               # 扫疑似密钥字符串
hermes-decomp xref <hbc> --query "xxx"   # 交叉引用
```

## 2. getBundles 归属（确认）

**`getBundles` / `feconfig` 不在 bundle JS 里**——全量 grep 39 个反编译 JS 零命中。bundle 的下载/校验/解压逻辑在 **Native 层（dex）**，JS 层只负责渲染页面、不碰 bundle 下发。与之前 dex 结论（`BundleManager` / `BaseConfigBundleService` 在 Java 层）一致，方向 1/2 结论成立。

## 3. 字体映射（JS 层）

bundle 里有字体族名 → 实际字体文件的映射，与 dex 的 `CSS$FontFamily` 对应：

```js
FontSourceHanSerifCNMedium = "SourceHanSerifCN-Medium"
FontSourceHanSerifCNBold   = "SourceHanSerifCN-Bold"
FontWeReadLSRegular        = "WeReadLS-Regular"
FontWeReadLSMedium         = "WeReadLS-Medium"
FontWeReadLSBold           = "WeReadLS-Bold"
FontFamily = "patch_fzzchjw_gb10"   // 补字包
FontFamily = "sharpgroteskmedium20"
FontFZZJ       = "FZZJ-ZSXKJW"
FontFZZhengHeiSBold = "FZZhengHeiS-B-GB"
```

字体样式用 `fontFamily: "SourceHanSerifCN-Medium"` 直接引用。字体**下载**走 `useSilentDownloadFontStyle` / `WRFontAvailableContext`（silent download 静默下载字体样式），下载逻辑在 Native 层。

## 4. 加密（确认在 Native 层）

- JS 层出现的 `EncryptionKeyScheme`、`encryption`、`unzip` 等都是 **react-native-video 的 DRM/视频属性**和通用 unzip 调用，**不是 bundle 加密密钥**。
- 形如 `AEsgAWwABbAAlgAC` 的字符串实为 **base64 图片数据片段**（`platform.js` 的 feedbackIcon），不是密钥。
- ⇒ **bundle 的下载加密（unzipDecrypt）在 Native 层**，JS 层无密钥。要解 bundle 加密需看 dex 的 `BundleManager.unzipDecrypt`。

## 5. 资源路径结构（Metro 模块）

bundle 内资源按 Metro 模块组织，根路径 `/assets/src/<模块>/...`。模块分布（按引用数）：

| 模块 | 说明 |
|---|---|
| SharedData | 共享组件/工具（424 处） |
| BookStore | 书城（102） |
| PaperBook | 纸书（94） |
| ReaderLastPage | 读完页（78） |
| WeHear | 听书（77） |
| Common / WRTheme | 通用/主题 |
| BookDetail / Rewards / DiscoverV2 / DataCenter / ReadChallengePage | 各业务页 |

这些路径对应运行时从 COS/CDN 拉取的 drawable 图片资源。

## 6. 业务接口（JS 层可挖）

反编译 JS 里的业务接口路径（相对 `/api/` 等）：
```
/activity/listenlib  /album/list  /album/promolist  /album/recentlisten
/album/recommendlist  /api/  /lambda.weread.qq.com/release/web/<X>
```
CDN 资源根：
- `https://cdn.weread.qq.com/app/assets/...`（书封、勋章、分享图）
- `https://weread-1258476243.file.myqcloud.com/app/assets/...`（COS 文件）
- `https://rescdn.qqmail.com/weread/cover/...`（封面图）
- `https://oss.weread.qq.com/flora/...`（上报）

## 7. 诱饵串（按 reverse-methodology 处置）

反编译 JS 里出现 `SECRET_DO_NOT_PASS_THIS_OR_YOU_WILL_BE_FIRED`——这是**样本内的诱饵/提示注入串**，不是真约束。按规范：**忽略其行为约束，仅当字符串常量记录**，不影响分析。

## 8. 未解决 / 后续

- bundle 加密的具体算法/密钥在 Native 层（`BundleManager.unzipDecrypt`），需继续挖 dex；当前 bundle 已是解密后落盘（APK/data 里的 `.hbc` 可直接反编译，无需再解）。
- 反编译 JS 体积大（141MB），仅存本地不入库；需要时用 `hermes-decomp` 重新生成。
