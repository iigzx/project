# WeRead-Assets · 微信读书素材提取

> 微信读书 Android 10.3.1 的阅读背景 / 字体 / CSS 素材提取项目。
> 不是改包项目，是「素材提取 + 接口记录」项目。

## 开工

1. 读 `README.md`（项目概览 + 素材目录导航）
2. 读 `docs/API-素材提取接口.md`（接口与映射的唯一权威）
3. 有未解决问题读 `WORKLOG.md`

## 红线

- **成品素材**在 `assets/`（阅读背景 / 字体 / 分享与笔记背景 / 预览 / 主题CSS），手机副本在 `/storage/emulated/0/MT2/mcp/微信读书_10.3.1_素材/`，两处保持一致。
- 中间解包物（dex、smali、zip）**不进本项目**；需要时用 `tools/extract.py` 重新拉。
- API 快照 `docs/font_list_snapshot_*.json` 是「当时返回值」，用前先重新请求核对（脚本 `fonts-list`）。
- 字体/背景授权归各字体厂商与腾讯；本项目只记录接口、判据与提取方法。

## 判据速查（详见 docs/API-素材提取接口.md）

- 阅读背景全页图 = CDN zip，**APK 内只有 750×108 预览条带**。
- 字体权威来源 = `GET https://weread.qq.com/feconfig/font/list?type=android`（28 款），非 dex 里 34 个旧硬编码地址。
- API 的 `Sha256` 既非 zip hash 也非内部 ttf hash ⇒ 只当版本号，校验用 `zipSize`。
- 背景中文名：知白=paper、碧落=sky、荒沙=sand、朔望=moon；背景 ID 与色调编号是两套。
