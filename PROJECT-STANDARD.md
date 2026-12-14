# /workspace/project 项目规范（新建项目照此执行）

> 本目录是**规范模板 + 新项目脚手架**，不是具体项目。
> 每个具体项目是 `/workspace/project/<项目名>/` 一个子目录；`/workspace/project` 整体不是 git 仓库。

## 1. 目录结构（强制）

```
/workspace/project/<项目名>/
├── AGENTS.md          ← ★ 唯一必备：红线 + 速查（开工第一个读）
├── README.md          ← 项目概览 + 目录导航
├── WORKLOG.md         ← 进展（最新在最上）+ 未解决的疑问
├── docs/              ← 主题文档集（一篇 = 一个主题）
│   ├── 00-索引.md     （文档多于 3 篇时建）
│   └── <主题>.md
├── tools/             ← 脚本（纯函数/契约写在模块首行 docstring）
├── assets/ 或 in/ out/← 素材 / 输入 / 输出（大文件按可再取回分类）
└── .gitignore
```

## 2. 命名

- 项目名自解释（`WeRead-Assets`、`EhViewer_CN_SXJ`），别用 `test`/`new`/`tmp1`。
- 文档文件名中文或英文均可，但**一篇 = 一个主题**；编号是稳定 ID，不复用不重排。
- 产物名自解释，后缀含义要写进 README。

## 3. 内容分层

| 内容 | 放哪 |
|---|---|
| 能改变行为的规则（红线、判据、速查） | `AGENTS.md` |
| 会过期的进展 / 版本号 / sha256 / 交付路径 | `WORKLOG.md`（**不进 Memory**） |
| 稳定结论 / 接口 / 映射表 | `docs/<主题>.md`（就地改写，不新建第二篇） |
| 用户偏好 / 环境事实 / 长期事实 | Memory（≤3 行项目指针进 `/areas/`） |

## 4. 工作流

1. 开工：读 `AGENTS.md` → `WORKLOG.md`（未解决阻塞）→ 命中文档。
2. 写 progress：新条目插到**上一条目之上**，写结论不写动作，未解决问题必须写进去。
3. 改文档：用 edit_file，禁用整篇 write_file；改完 `grep '^## '` 核对章节没丢。
4. 大文件：成品只在 `assets/` 和手机 `mcp/`，中间物放 `tmp/` 用完删。
5. 归档：只有用户明确说「归档」才跑归档脚本，不自动归档。

## 5. 上传到 GitHub（iigzx/project）

仓库 `https://github.com/iigzx/project` 是**多项目 monorepo**：每个项目是仓库根下的一个子目录（如 `WeRead-Assets/`），根目录放本规范文档。

```bash
# token 位置：/root/.gh_token_iigzx（只从文件读，不写进代码/提交）
TOKEN=$(cat /root/.gh_token_iigzx | tr -d '\n')
gh auth status                        # 确认 iigzx 为 active
# 用临时 clone 提交，避免在 /workspace/project 内直接 git init（会污染多项目容器）
git clone https://iigzx:$TOKEN@github.com/iigzx/project /tmp/project-push
cp -a /workspace/project/<项目名> /tmp/project-push/
cd /tmp/project-push
git add <项目名>/ && git commit -m "add <项目名>: <一句话>" && git push
```

⚠️ 不要 `git init` 在 `/workspace/project` 根；该目录是多项目容器，不是仓库。
⚠️ 上传前检查 `.gitignore` 是否排除了中间物 / 大文件 / 凭据。

## 6. 脚手架

```bash
mkdir -p /workspace/project/<项目名>/{docs,tools,assets}
cp /workspace/project/PROJECT-TEMPLATE/README.md /workspace/project/<项目名>/README.md
# 再按实际填 AGENTS.md（红线+速查）和 WORKLOG.md
```
