# 微信读书素材提取接口文档

> 适用版本：微信读书 Android 10.3.1（`com.tencent.weread`）。
> 来源：APK 解包 + dex 静态分析（classes3/classes5）+ CDN 实测。
> 所有地址均为官方公开 CDN / 配置接口，无需登录即可 GET。

## 0. 结论速查

| 想要的 | 走哪条 |
|---|---|
| 字体清单（最新、权威） | `GET https://weread.qq.com/feconfig/font/list?type=android` |
| 字体文件 | 清单里每项的 `url`（`app_fonts_new/*.zip`），解压出 ttf/otf |
| 阅读背景全页图 | 4 个固定 CDN zip（见 §2），解压得 3180×3180 JPG |
| 阅读背景（APK 内嵌） | `res/*.png` 750×108 预览条带 + `assets/theme/*.css` |
| 具体字体中文名 | `CSS$FontFamily` 枚举（见 §4）或字体清单 `fontName` |

---

## 1. 字体列表接口（核心）

### 1.1 请求

```
GET https://weread.qq.com/feconfig/font/list?type=android
```

- 无鉴权、无 Cookie，直接 200。
- Host 必须是 `weread.qq.com`；`i.weread.qq.com` / `res.weread.qq.com` 同路径返回 404（实测）。
- 代码位置：`Lcom/tencent/weread/font/ReaderFontService;->getFONT_LIST_URL()Ljava/lang/String;` 返回 `feconfig/font/list?type=android`，由 `WRKotlinService` 的 baseUrl 拼接，经 okhttp `Request.Builder.url()` 发起（`requestNetFontList()`）。
- 响应解析类：`Lcom/tencent/weread/font/FontListRes;`（字段 `items: List`）。

### 1.2 响应结构

顶层：

```json
{ "items": [ { FontItem }, ... ] }
```

单个 item 字段（`FontInfo` / 实测 JSON）：

| 字段 | 类型 | 含义 |
|---|---|---|
| `font` | string | 字体 id（下载路径用） |
| `fontName` | string | 中文显示名 |
| `index` | int | 排序 |
| `version` | string | 如 `"0.000"` / `"5.000"` |
| `suffix` | string | `ttf` / `otf` |
| `zipSize` | long | zip 字节数 |
| `fileSize` | long | 解压后字体字节数 |
| `url` | string | **CDN 下载地址**（`app_fonts_new/<font>.zip`）；`syst`（思源宋体内置）为空 |
| `previewImageUrl` | string | 字体预览图 png |
| `postScriptName` | string | PostScript 名 |
| `isVIPFont` | 0/1 | 是否会员字体 |
| `baseRegularValue` | float | 字号基准 |
| `Sha256` | string | 版本标识（见下方警告） |
| `fontType` / `fontTypeIndex` | string/int | 字体分类（如「仓耳」） |
| `singleTypeIndex` / `largeScreenIndex` / `largeScreenSingleTypeIndex` | int | 列表分组下标 |
| `hasTraditionalGlyphs` | 0/1 | 是否含繁体字形 |

> ⚠️ `Sha256` 实测 **既不是 zip 文件的 hash，也不是内部 ttf 的直接 hash**。
> 例：`syht` 的 API Sha256=`51cd0ccc…`；zip sha256=`e80c03f4…`；内部 `syht.ttf` sha256=`25f2a0fa…`，三者全不同。
> **判据：只把它当版本号/去重键，不要拿它做下载完整性校验。** 校验请用 `zipSize` 比对字节数。

### 1.3 当前清单（2026-12 抓取，28 款）

完整快照见 `docs/font_list_snapshot_10.3.1.json`。常用几款：

| font | fontName | suffix | zipSize | url |
|---|---|---|---|---|
| `cejk` | 仓耳今楷 04 | ttf | 16,188,657 | `…/app_fonts_new/cejk.zip` |
| `syht` | 思源黑体 | ttf | 9,516,261 | `…/app_fonts_new/syht.zip` |
| `syst` | 思源宋体 | ttf | 12,465,313 | （空，APK 内置） |
| `fzss` | 方正宋三 | ttf | 14,760,395 | `…/app_fonts_new/fzss.zip` |
| `fzys` | 方正悠宋 | ttf | 15,287,236 | `…/app_fonts_new/fzys.zip` |
| `fzlth` | 方正兰亭黑 | ttf | 12,072,960 | `…/app_fonts_new/fzlth.zip` |
| `xwwk` | 霞鹜文楷 | ttf | 19,494,071 | `…/app_fonts_new/xwwk.zip` |
| `aik` | AI楷 | ttf | 19,842,978 | `…/app_fonts_new/aik.zip` |
| `KingHwa_OldSong` | 京华老宋体 | ttf | 24,672,134 | `…/app_fonts_new/KingHwa_OldSong.zip` |

（`…` = `https://cdn.weread.qq.com/app/assets`）

### 1.4 下载与解包模板

```bash
BASE=https://cdn.weread.qq.com/app/assets/app_fonts_new
FONT=syht                       # 清单里的 font 字段
curl -sS -o "$FONT.zip" "$BASE/$FONT.zip"
# 校验字节数（对照 zipSize）
stat -c%s "$FONT.zip"
unzip -o -q -j "$FONT.zip" -d fonts/ '*.ttf' '*.otf'
# 注意剔除 macOS 资源叉 __MACOSX/._*
```

---

## 2. 阅读背景接口

### 2.1 全页背景（真正要的图）

字体/背景管理器：`Lcom/tencent/weread/reader/container/pageview/ReaderBackgroundSettingManager;`
下载器：`RemoteReaderBackgroundProvider`（`load()` → `DownloadTaskManager.Builder.setUrl(url)`）

4 个固定 zip（**写死在 dex，非 API 下发**）：

| 主题 | 中文名 | ID | CDN zip |
|---|---|---|---|
| paper | 知白 | 1 | `https://cdn.weread.qq.com/app/assets/reader/reader_bg_image_paper.zip` |
| sky | 碧落 | 2 | `https://cdn.weread.qq.com/app/assets/reader/reader_bg_image_sky.zip` |
| sand | 荒沙 | 3 | `https://cdn.weread.qq.com/app/assets/reader/reader_bg_image_sand_android_v2.zip` |
| moon | 朔望 | 4 | `https://cdn.weread.qq.com/app/assets/reader/reader_bg_image_moon.zip` |

> sand 用 `android_v2`（dark 图 2024-12 重做）；旧 `reader_bg_image_sand.zip` 也能下，但 dark 图是旧版。

每个 zip 解出 4 张 JPG，命名规则（`ReaderBackground.getBackgroundFileName(int)`）：

```
reading_bg_<name>_<tone>.jpg
```

`tone` 是**主题色参数**（不是 id），映射来自 `<clinit>` 的分支：

| 参数 | 文件后缀 | 说明 |
|---|---|---|
| 1 | `white` | 白色 |
| 2 | `yellow` | 黄色 |
| 3 | `green` | 绿色/护眼 |
| 4 | `dark` | 深色 |

> ⚠️ 注意：`ReaderBackground.ID_*`（1=paper,2=sky,3=sand,4=moon）是**背景主题 id**，与上面的 tone 参数 1..4 是**两套不同的编号**，别混用。

图片规格：3180×3180 JPG，纸/沙/天/月各 4 色。

下载模板：

```bash
for t in paper sky sand moon; do
  case $t in sand) f=reader_bg_image_sand_android_v2;; *) f=reader_bg_image_$t;; esac
  curl -sS -O "https://cdn.weread.qq.com/app/assets/reader/$f.zip"
  unzip -o -q -j "$f.zip" 'reading_bg_*.jpg' -d bg/
done
```

### 2.2 APK 内嵌的背景条带（预览用）

- `res/ve.png` 等 16 张 750×108 PNG = 每种主题×色温的**顶部条带**，资源名 `reading_bg_<name>_<tone>_button`（`drawable`，xxhdpi）。
- `res/Ck.xml` 等 = `reader_background_default_selector_*` drawable（solid color + stroke），非图片。
- 真正全页图不在 APK 内 ⇒ 别在 `res/` 里找整页背景。

### 2.3 背景色值（资源表）

`config_color_reader_<theme>_NN`（theme ∈ black/green/white/yellow），约 200 个色值，见 `res/` 的 `resources.arsc`。预览条带拼图见素材目录 `预览/APK内嵌背景条带原始拼图.png`。

---

## 3. CSS / 排版资源（APK 内嵌）

`assets/theme/`：

| 文件 | 用途 |
|---|---|
| `wr.css` | 阅读器基准样式（`font-family: 思源宋体/思源粗体/方正仿宋`） |
| `wr_mp.css` | 公众号文章排版 |
| `default_epub.css` / `default_txt.css` | epub/txt 默认 |
| `wrtranslation.css` | 翻译/简繁 |

另有 `assets/editor_assets/Style/*.css`、`assets/mp_article/dark.css`、`assets/highlightjs/*.css`。直接 `unzip -p` 或解包取用。

---

## 4. 字体中文名 ↔ 文件名映射（CSS 枚举）

`Lcom/tencent/weread/reader/parser/css/CSS$FontFamily;`（`<clinit>`，字段 `propertyName`/`filename`/`useInReader`）：

| 枚举 | 中文名 | filename |
|---|---|---|
| `FANG_ZHENG_FANG_SONG` | 方正仿宋 | `fang_zheng_fang_song_jian_ti.ttf` |
| `SI_YUAN_SONG_TI_MEDIUM` | 思源宋体 | `SourceHanSerifCN-Medium_FDK_motify_strip.ttf`（APK 内嵌） |
| `SI_YUAN_HEI_TI` | 思源黑体 | `source_han_sans_cn_regular.otf` |
| `FANG_ZHENG_ZI_JI` | 方正字迹 | `fang_zheng_zi_ji.ttf` |
| `FANG_ZHENG_YOU_SONG` | 方正悠宋 | `FZYouSJJW_509R_1.ttf` |
| `CANG_ER_JIN_KAI` | 仓耳今楷 | `CEJK03-W04.ttf` |
| `CANG_ER_YUN_HEI` | 仓耳云黑 | `TsangerYunHei-W04.ttf` |
| `SI_YUAN_SONG_TI_BOLD` | 思源粗体 | `SourceHanSerifCN-Bold.otf` |
| `CANG_ER_XUAN_SAN` | 仓耳玄三 | `TsangerXuanSan01JF-W05` |
| `LXGW_WEN_KAI` | 霞鹜文楷 | `LXGWWenKaiMono-Bold` |
| `KingHwa_OldSong` | 京华老宋体 | `KingHwa_OldSong.ttf` |
| `CUSTOM_OR_SYSTEM` | 系统字体 | — |
| `DEFAULT` | 默认字体 | — |

> 这 13 个是**阅读器内部 CSS 字体族**，与 §1 的 28 款「字体设置列表」不完全一一对应。
> `wr.css` 里的 `font-family: 思源宋体 / 思源粗体 / 方正仿宋` 就是靠这张表落到具体字体文件。

---

## 5. APK 内嵌字体（assets/fonts/）

| 文件 | 说明 | 字形数 |
|---|---|---|
| `SourceHanSerifCN-Medium_FDK_motify_strip.ttf` | 思源宋体 CN Medium，正文主力，去动态曲线数据 | 36597 |
| `WeReadLS-Regular/Medium/Bold.otf` | 微信读书 UI 字体（数字/拉丁） | 77 |
| `Lora-Regular.ttf` / `PlayfairDisplay-Regular.ttf` | 西文衬线 | 448 / 658 |
| `times_new_roman_italic.ttf` | Times New Roman 斜体 | 2257 |
| `SharpGroteskTRIAL*.ttf` / `ArialNumber-Regular.otf` / `WeChatNumber-170206.ttf` / `WeReadRN-Regular.ttf` | 装饰/数字 | 11–87 |

`assets/assets/raw/` 下 5 个 `patch_*.ttf` 是**补字包**（11–65 字形），不是完整字体，单独用会缺字。

---

## 6. 复用判据 / 踩坑

1. **背景全页图不在 APK**：解包只找得到 750×108 条带；要全页必须走 §2.1 的 CDN zip。
2. **字体列表走 API 而非 dex**：dex 里 34 个 `app/assets/fonts/N_xxx/xxx.zip` 是旧硬编码；API 返回的 `app_fonts_new/<font>.zip` 才是当前版本，两者 URL 不同（同名字体内容也可能不同）。
3. **`Sha256` 不是下载校验**：见 §1.2 警告，用 `zipSize` 比字节数。
4. **`__MACOSX/._*` 资源叉**：字体/背景 zip 里混入，解压后删掉，别当字体。
5. **sand 用 v2**：`sand_android_v2.zip` 的 dark 图是 2024-12 版，旧包是 2020 版。
6. **色调 1/2/3/4 ≠ 背景 ID**：两套编号，见 §2.1。
7. **主题名对照**：知白=paper、碧落=sky、荒沙=sand、朔望=moon（来自 `<clinit>` 中文 title）。

---

## 7. 附：dex 中其它 CDN 路径（备用）

- 字体旧路径：`app/assets/font/*.zip`（21 个）、`app/assets/fonts/N_xxx/*.zip`（14 个）
- 书封：`app/assets/bookcover/book_cover_default_<type>.png`
- 会员卡：`app/assets/membership/complimentary_card.png` / `paying_card.png`
- 勋章：`app/assets/medalsV4/`
- 朗读 TTS：`app/assets/tts/wxtts_offline_resource4.zip`
- RN bundle：`feconfig/getBundles`（需 UA `WeRead/<ver> Android`，当前返回空清单，见 §8）

## 8. bundle（RN 页面资源）获取

`/feconfig/getBundles` 接口当前对所有版本都返回空 `result`（UA 已破解，见 §方向 1 实测）。**bundle 产物不靠这个接口**，直接从 APK / App data 取：

| 版本 | 位置 | 格式 | 取法 |
|---|---|---|---|
| 10.3.1 | APK `assets/*.hbc`；运行时落盘 `data/app_bundles/buildin_10.3.1.10167777/*.hbc` | **Hermes 字节码**（魔数 `c6 1f bc 03`） | `unzip -p APK 'assets/*.hbc'`；两者 sha256 一致 |
| 6.3.0 | APK `assets/*.bundle` | **明文 JS**（webpack `__d(function(g,r,i,a,m,e,d){...`） | `unzip -p APK 'assets/*.bundle'`，可直接 grep |

- hbc 是 Hermes 编译的字节码，沙箱无 `hermes-dec`；要读 JS 逻辑需装反汇编工具。
- 6.3.0 的 `.bundle` 是明文 JS，可 grep 页面逻辑与内嵌图片 URL（`rescdn.qqmail.com/weread/cover/…`、`weread-1258476243.cos.ap-shanghai.myqcloud.com/app/assets/…`）。
- App data 路径 `app_bundles/buildin_<版本>/` 下还有 `drawable-*` 图片（RN 页面用），与 APK `assets/assets/drawable-*` 同源。
- 项目已提取：`assets/bundles_hbc/`（39 个）、`assets/bundles_6.3.0/`（74 个）。
