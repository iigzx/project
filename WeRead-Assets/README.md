# WeRead-Assets

> 版本 **v1.0.0** · 微信读书 Android **10.3.1**（`com.tencent.weread`）

微信读书素材提取：阅读背景、字体、排版 CSS、RN bundle、隐藏资源。
附带可复用的接口文档、提取脚本、版本升级维护指南。

**一句话用法**：想要背景/字体 → 直接去 `assets/`；想下别的字体 → `python3 tools/extract.py fonts-list`；版本升级了 → 看 `docs/维护-版本升级后重新取素材.md`。

## 目录

```
├── AGENTS.md                       项目红线 + 速查
├── README.md                       本文件
├── CHANGELOG.md                    版本变更
├── VERSION                         当前版本号
├── WORKLOG.md                      进展 / 未解决问题
├── docs/
│   ├── API-素材提取接口.md           ★ 接口与映射唯一权威
│   ├── font_list_snapshot_*.json    字体列表 API 快照
│   ├── 素材提取报告.md               提取结果清单
│   ├── bundle反编译深挖.md           RN bundle 反编译结论
│   ├── 隐藏资源挖掘.md               APK 里未被展示的素材
│   └── 维护-版本升级后重新取素材.md   ★ 版本升级后照这篇重取
├── tools/
│   └── extract.py                   提取脚本（纯标准库）
└── assets/
    ├── 阅读背景/                     4 主题 × 4 色温，3180×3180 JPG
    │   ├── paper/  sky/  sand/  moon/
    │   └── 原始下载包/              官方 zip 原件
    ├── 字体/
    │   ├── (APK 内嵌 13 款)
    │   ├── 补字包/                   patch_*.ttf（非完整字体）
    │   ├── 云字体包/                 思源宋/黑、方正清刻本悦宋、EB Garamond
    │   └── CDN字体包地址清单.txt     dex 挖出的 34 个旧地址
    ├── 分享与笔记背景/               笔记纸 5 色 + 进度分享卡 + 藏书票
    ├── 主题CSS/                      wr.css / wr_mp.css / 编辑器样式
    ├── bundles_hbc/                  10.3.1 RN bundle（Hermes 字节码，39 个）
    ├── bundles_6.3.0/                6.3.0 RN bundle（明文 JS，74 个）
    ├── 隐藏资源/                     ★ APK 里有但界面未展示的素材（42 个）
    │   ├── 书摘卡背景/               10 种自然渐变
    │   ├── 藏书票/                   纸质卡片底 6 张
    │   ├── 刮刮卡/                   "刮一刮"活动卡 2 张
    │   └── 奖励卡背景/               金/蓝两套 24 张
    ├── _隐藏资源候选清单.txt          183 个候选全名单
    └── 预览/                         字体样张 + 背景预览拼图
```

> `bundles_*` 是 RN 页面资源，见 `docs/API-素材提取接口.md` §8。
> 接口 `feconfig/getBundles` 当前返回空清单，bundle 直接从 APK/data 取。

## 快速复用

```bash
python3 tools/extract.py fonts-list          # 拉最新字体清单
python3 tools/extract.py font syht           # 下载+解包思源黑体
python3 tools/extract.py backgrounds         # 下载 4 套阅读背景
python3 tools/extract.py embedded <APK路径>  # 从 APK 解内嵌字体/CSS
```

详见 `docs/API-素材提取接口.md`。

## 发布（Release）

| 版本 | 日期 | 下载 |
|---|---|---|
| v1.0.0 | 2026-12-15 | `WeRead-Assets-v1.0.0.zip`（见仓库 Releases） |

Release 压缩包**不含** `assets/bundles_decompiled/`（141MB 反编译 JS，可用 hermes-decomp 再生成）。

## 免责

素材版权归腾讯及各字体厂商所有，本项目仅记录提取方法与公开接口，产出的素材仅供个人学习研究，请勿商用或再分发。
