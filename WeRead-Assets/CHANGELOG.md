# CHANGELOG

## v1.0.0 — 2026-12-15

首次完整发布。微信读书 Android 10.3.1 素材提取完成。

### 新增

**阅读背景（重点）**
- 4 套主题 × 4 色温 = 16 张全页背景，3180×3180 JPG
  - 纸张（知白）/ 天空（碧落）/ 细沙（荒沙）/ 月色（朔望）
  - 色温：白色 / 黄色 / 绿色 / 深色
- 原始下载包 5 个 zip 一并保留

**字体**
- APK 内嵌 13 款（思源宋体 Medium 20.8MB / WeRead LS 三档 / Lora / Playfair Display / Times New Roman Italic / Sharp Grotesk 等）
- 云字体包 4 款（思源宋体 Regular、思源黑体 Heavy、方正清刻本悦宋、EB Garamond）
- 补字包 5 个
- CDN 字体地址清单 34 条 + 字体列表 API 快照（28 款）

**其它素材**
- 笔记纸背景 5 色、进度分享卡 4 张、藏书票 4 张
- 阅读排版 CSS（wr.css / wr_mp.css / epub / txt / 编辑器 / 深色模式）
- RN bundle：10.3.1 的 39 个（Hermes 字节码）+ 6.3.0 的 74 个（明文 JS）
- 隐藏资源 42 个（书摘卡背景 10、藏书票 6、刮刮卡 2、奖励卡背景 24）

**工具与文档**
- `tools/extract.py`：字体清单 / 单字体下载 / 背景下载 / APK 解包，四个子命令，纯标准库
- `docs/API-素材提取接口.md`：字体列表 API、背景 CDN 地址、ID 与中文名映射、字体族映射
- `docs/bundle反编译深挖.md`：39 个 bundle 反编译结论
- `docs/隐藏资源挖掘.md`：对比法找隐藏素材
- `docs/维护-版本升级后重新取素材.md`：★ 版本升级后照这篇重取
- `docs/素材提取报告.md`：素材清单

### 关键结论

- 阅读背景全页图不在 APK 里（APK 只有 750×108 预览条带），需从官方 CDN zip 下载
- 字体权威来源是 `GET https://weread.qq.com/feconfig/font/list?type=android`（28 款），不是 dex 里 34 个旧地址
- API 的 `Sha256` 既非 zip 也非 ttf 的 hash，只当版本号；校验用 `zipSize`
- 背景中文名与 ID：知白=paper=1、碧落=sky=2、荒沙=sand=3、朔望=moon=4
- 背景 ID 与色调编号（1=白/2=黄/3=绿/4=深）是两套编号
- `getBundles` 接口需 UA `WeRead/<ver> Android`，当前返回空清单；bundle 直接取 APK/data
- bundle 加密在 Native 层，JS 层无密钥

### 说明

- 本版本不包含 `assets/bundles_decompiled/`（141MB 反编译 JS，可再用 hermes-decomp 生成）
- 素材版权归腾讯及各字体厂商，仅供个人学习研究
