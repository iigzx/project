### 2026-12-15 · 项目规范化 + GitHub 上传

- 项目从 `/workspace/RE/微信读书素材提取` 迁到 `/workspace/project/WeRead-Assets/`（多项目容器下的一个标准项目子目录）。
- 结构：AGENTS.md / README.md / WORKLOG.md / docs(3 篇) / tools/extract.py / assets(5 类成品)；中间解包物未入库。
- 手机素材目录 `/storage/emulated/0/MT2/mcp/微信读书_10.3.1_素材/` 与 `assets/` 保持一致。
- `getBundles` 结论：是 RN bundle 清单接口，`getBundles$default` 默认参数 `(appVersion="10.3.1", platform="android", ...)`；裸调/试常见参数名均返回 `{"error":"invalid app version","succ":0}`，需要特定参数/签名，与素材提取无关，不再追。
- 新建 `/workspace/project/PROJECT-TEMPLATE/README.md` 作为后续新项目规范（目录结构/命名/分层/GitHub 上传流程/脚手架）。
- 上传目标：GitHub `iigzx/project`（多项目 monorepo，本项目为 `WeRead-Assets/` 子目录）。

# WORKLOG · 微信读书素材提取

## 2026-12-15 · 接口深挖 + 文档化

### 新增可复用结论（对应 docs/API-素材提取接口.md）

- ★ 找到字体列表权威接口 `GET https://weread.qq.com/feconfig/font/list?type=android`（无需鉴权，返回 28 款字体，含 url/version/zipSize/previewImageUrl/Sha256/VIP 标记）。解析类 `FontListRes.items`，代码在 `ReaderFontService.getFONT_LIST_URL()`；host 必须是 `weread.qq.com`（i./res. 子域 404）。快照存 `docs/font_list_snapshot_10.3.1.json`。
- ★ 判据：API 的 `Sha256` **不是** zip hash，也**不是**内部 ttf hash（syht 实测 zip=e80c03f4…、ttf=25f2a0fa…、API=51cd0ccc…，三者不同）⇒ 只当版本号，校验用 `zipSize` 比字节数。
- ★ 阅读背景中文名与 ID：知白=paper=1、碧落=sky=2、荒沙=sand=3、朔望=moon=4（来自 `ReaderBackgroundSettingManager.<clinit>`）；背景 ID 与色调参数 1=white/2=yellow/3=green/4=dark 是两套编号，勿混。
- ★ 背景文件命名 `reading_bg_<name>_<tone>.jpg`（`ReaderBackground.getBackgroundFileName`）；下载目录 `filesDir/reader_bgs/<name>/`（新）与 `reader_bgs/1`（旧，`getOldImageDir`）。
- ★ CSS 字体族→文件名映射：`CSS$FontFamily.<clinit>` 13 项（思源宋体/思源粗体/方正仿宋/仓耳今楷/霞鹜文楷…）；`wr.css` 的 `font-family` 靠此表落文件。
- 字体真来源是 API 的 `app_fonts_new/<font>.zip`，非 dex 里 34 个旧 `fonts/N_xxx/xxx.zip` 硬编码；同名内容可能不同。

### 产物

- 素材目录（手机）：`/storage/emulated/0/MT2/mcp/微信读书_10.3.1_素材/`（75 文件，78 MB），含 `README-提取清单.md` + 4 张预览图。
- 接口文档：`docs/API-素材提取接口.md`（本文件所述全部细节）。
- 提取脚本：`tools/extract.py`（fonts-list / font / backgrounds / embedded 四个子命令，纯标准库）。
- 工作副本：`/workspace/RE/tmp/wxread/`（解包 + 反编译中间物，可被清理；正式产物已复制到手机素材目录）。

### 仍未解决

- `feconfig/getBundles` 返回 50 字节，未解析内容（RN bundle 配置，非本次素材目标）。
- 背景图无 API 下发，4 个 zip 是 dex 写死；若版本升级地址可能变，需重新挖 dex 或观察 `reader_bg_image_*.zip` 字符串。

### [上一条目锚点]
（无更早条目）
