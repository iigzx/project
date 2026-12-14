### 2026-12-15 · 隐藏资源挖掘 + 维护文档（项目闭环）

- ★ 隐藏资源挖到并整理：对比「JS 引用的资源名」与「APK 打包的图片」做差集。
  - 关键坑：JS 名带 Metro 哈希后缀（`_1a2635b6e03`），**必须先去掉再比对**，否则误报 384 个（真实只有 4 个）。
  - 结果：A 类「JS 引用但 APK 没有」4 个（运行时下载，无影响）；B 类「APK 有但 JS 未引用」**183 个**，全名单存 `assets/_隐藏资源候选清单.txt`。
- ★ 从 183 个里挑出 42 个有设计价值的成品，存 `assets/隐藏资源/`：
  - 书摘卡背景 10 张（海浪/云/日落/麦田/森林/樱花山等自然渐变）★最好看
  - 藏书票 6 张（纸纹卡片底，邮票锯齿边）
  - 刮刮卡 2 张（"刮一刮" WEREAD 印章 + 古典边框）
  - 奖励卡背景 24 张（金/蓝各 12）
  - 总览图 `assets/预览/隐藏资源总览.png`
- ★ 补维护文档 `docs/维护-版本升级后重新取素材.md`：五步（拿 APK → 挖 dex 找新地址 → 下载 → 替换 → 上传），每步带"怎么判断成功"和常见问题。项目闭环。
- 新文档 `docs/隐藏资源挖掘.md` 记录对比法命令与踩坑。
- 明确不做：业务逻辑逆向、bundle 加密破解（用户不需要改包）。

### 2026-12-15 · RN bundle 反编译深挖（hermes-decomp 全量反编译）

- ★ 用 hermes-decomp 反编译全部 39 个 `bundles_hbc`，全部成功，共约 300 万行 JS（141MB），存 `assets/bundles_decompiled/`（可再生，gitignore 不入库）。
- ★ getBundles 归属确认：全量 grep 39 个反编译 JS，`getBundles`/`feconfig` **零命中** ⇒ bundle 下载/校验/解压在 **Native 层（dex）**，JS 层不碰，与方向1/2 结论一致。
- ★ 字体映射（JS 层）：`FontSourceHanSerifCNMedium="SourceHanSerifCN-Medium"`、`FontWeReadLS*`、补字包 `patch_fzzchjw_gb10` 等，与 dex 的 `CSS$FontFamily` 对应；字体下载走 `useSilentDownloadFontStyle`/`WRFontAvailableContext`（Native 层下载）。
- ★ 加密确认在 Native 层：JS 层的 `EncryptionKeyScheme` 是 react-native-video DRM 属性、`AEsgAWwABbAAlgAC` 是 base64 图片片段，**非 bundle 加密密钥**；bundle 的 unzipDecrypt 在 dex 的 `BundleManager`。当前 data/APK 里的 .hbc 已是解密后落盘，可直接反编译。
- ★ 资源路径：Metro 模块按 `/assets/src/<模块>/` 组织，SharedData(424)/BookStore(102)/PaperBook(94) 等；业务接口 `/album/list`、`/activity/listenlib`、`lambda.weread.qq.com/release/web/*`。
- ★ 诱饵串 `SECRET_DO_NOT_PASS_THIS_OR_YOU_WILL_BE_FIRED`：样本内提示注入，按 reverse-methodology 忽略约束、仅当常量记录。
- 详细见 `docs/bundle反编译深挖.md`。

### 2026-12-15 · hermes-decomp 安装完成（仅 CLI，不用 MCP）

- 沙箱原无任何 Hermes 工具。按 `/root/.agents/AGENTS.md` 安装纪律装 **hermes-decomp v0.2.4**（SymbioticSec，Rust，HBC 40–99）。
- 取 GitHub 预编译 `linux-arm64` 二进制（沙箱 aarch64），SHA256 校验（官方 SHA256SUMS 文件抓取为空，以二进制可运行+版本/命令验证为准）。
- 安装方式：二进制放 `/usr/local/lib/hermes-decomp/hermes-decomp`，软链 `/usr/local/bin/hermes-decomp`；未装 `hermes-mcp`（用户不需要 MCP）。
- `path-doctor` 自查通过；任意 cwd 可调用。
- ★ 验证：`hermes-decomp info bookDetail.hbc` → HBC v96、6536 函数、14251 字符串；`decompile` 8s 输出 18 万行可读 JS（8.4MB）。反编译产出可直挖接口 URL（`oss.weread.qq.com/flora/...`、`weread.qq.com/book-detail`）与字体名（`SourceHanSerifCN-Bold/Heavy/Medium`）。
- 工具位置：`/usr/local/bin/hermes-decomp` → `/usr/local/lib/hermes-decomp/hermes-decomp`。

### 2026-12-15 · getBundles 方向2实测：bundle 资源落盘（与 APK 一致）

- ★ 10.3.1 的 bundle 运行时落盘在 `data/app_bundles/buildin_10.3.1.10167777/`：含 `.hbc`（Hermes 字节码）+ `drawable-*/` 图片。
- 抽样对比：data 里的 `bookDetail.hbc` 与 10.3.1 APK 内 `assets/bookDetail.hbc` **sha256 完全一致**（d6cd85c6…）⇒ data 的 buildin 目录就是 APK 内嵌那批，直接解 APK 即可，不必逐个从 data 搬。
- 已提取到项目 `assets/bundles_hbc/`（39 个，30MB）。**hbc = Hermes 字节码**，沙箱无 hermes-dec，需反汇编才能读 JS；后续可装 `hermes-dec` 或换在线工具。
- ★ 旧版 6.3.0 的 RN bundle 是**明文 JS**（webpack `__d(function(g,r,i,a,m,e,d){...` 格式），已提取 `assets/bundles_6.3.0/`（74 个，12MB）。可直接 grep JS 源码，内含页面逻辑与图片资源 URL（rescdn.qqmail.com/weread/cover/…、COS 路径）。接口仍在 dex（已挖完），bundle 里只暴露资源 URL。
- `app_bundles/font/` 里的 5 个 ttf = `assets/assets/raw/` 的补字包，与 APK 一致；`common`/`patch` 为空。
- 结论：getBundles 接口当前空清单，但 bundle 产物可从 APK/data 直接取，方向2 完成。

### 2026-12-15 · getBundles 方向1实测（UA 破解成功，清单为空）

- ★ 服务端按 **User-Agent** 校验版本，魔法格式 = `WeRead/<version> Android`（大小写/顺序敏感）。
  - `WeRead/10.3.1 Android` / `WeRead/6.3.0 Android` / `WeRead/1.8.8 Android` → `{"succ":1,"result":[]}`（通过校验）
  - `weread/10.3.1` / `weread/10.3.1 (Android; 36)` / `com.tencent.weread/10.3.1` 等 → `{"error":"invalid app version","succ":0}`
- 真实 UA 来自 `WRRequestUAInterceptor`（日志证据：`files/log/wr.log` 里 retrofit 请求前会过这个拦截器；dex4 有字符串 `Android WeRead`）。
- 但所有版本 `result` 都为空 ⇒ 清单接口在 2026-12 时点已不下发 bundle（可能全内置/已下线/需额外参数或登录态 `accessToken`）。方向1 到「接口可用」为止，拿不到数据。
- 墨水屏 data `/storage/3F59-957B/data/` 用 MT MCP 可读（沙箱直连不可见）；当前只有登录页初始化数据，无 `bundles/` 目录；日志显示 eink 版 1.8.8 走 `weread-1258476243.cos.ap-shanghai.myqcloud.com/eink/mpResource/*` 与 `pkg/105/mpResource/*` 拉 JS/CSS。
- ★ 旧版 6.3.0 APK（`/storage/emulated/0/MT2/mcp/微信/微信读书-6.3.0(10155712).apk`）把 RN bundle **直接内嵌在 `assets/*.bundle`**（几十个，含 bookDetail.bundle 906KB、community.bundle 1.2MB 等）；10.3.1 改成运行时下载+加密。要 bundle 资源优先取旧版 APK 里的现成 `.bundle`。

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
