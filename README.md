# Jiayi Huang · Personal Academic Homepage

**线上地址：https://onversion.github.io/jiayi_huang/**（仓库：https://github.com/Onversion/jiayi_huang ，GitHub Pages 自动部署）

个人学术主页。顶部导航栏（仅 Home / Scholars / Research 三个页面标签）参考 AcademicPages 风格；全站页面沿用原 GitHub 主页的视觉风格（Lato 字体、蓝色链接、1100px 居中单栏）。页面底部不显示页脚。

- **Home**：原 GitHub 个人主页内容（个人介绍、News、Research、带配图的论文列表）。
- **Scholars**：关注的 18 位学者，以三栏卡片墙展示（中等宽度变双栏，窄屏变单栏），支持按姓名、机构、研究方向搜索。
  - 点击**姓名** → 个人主页
  - 姓名下方显示机构和 2–3 个**研究方向**标签（取自 Google Scholar 关键词）
  - 点击 **"Recent research →"** → Google Scholar 主页
  - 点击**头像** → 站内学者详情页（显示该学者在 Research 中的论文）
- **Research**：顶部是单栏的 **Essential Readings** 固定栏（领域基础读物，书和论文都可以，每条配封面/首页图和简介，不受搜索影响）；下方是所关注学者的最新论文与新闻（OpenAlex + RSS 每周一自动更新），**每位关注学者只显示其最新一篇与 Statistical Inference 相关的论文**（见 `config/topic_filter.yml` 的 `per_scholar`），同一篇论文有多位关注学者合著时只显示一次并列出全部作者，支持搜索和按类型筛选。

## 本地预览

```bash
pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory site
```

打开 http://localhost:8000。本地预览时不会加载访客地图（见下文），这是正常的。Research 列表需要先运行更新（见“部署”）才会有内容。

## 如何修改内容

| 想改什么 | 改哪里 |
| --- | --- |
| 浏览器标签显示的姓名、访客地图 ID | `config/profile.yml` |
| Home 页内容（介绍、News、Research、论文） | `templates/home.html` |
| 关注的学者 | `config/scholars.yml` |
| 学者头像 | `assets/scholars/` |
| Research 页顶部的 Essential Readings | `config/books.yml`，封面图放 `assets/books/` |
| Research 列表的主题过滤（Statistical Inference） | `config/topic_filter.yml` |
| Scholars 卡片墙 / 学者详情页 / Research 列表的结构 | `templates/scholars.html`、`templates/detail.html`、`templates/feed.html`、`templates/items.html` |
| 全站样式（Scholars、Research 与 Home 风格一致） | `assets/style.css` |
| Home 页样式 | `assets/home/home.css` |
| 导航栏、访客地图等公共结构 | `templates/base.html` |
| Home 页图片（头像、论文配图） | `assets/home/images/` |

所有配置文件请以 UTF-8 编码保存。修改后重新运行 `python build.py`。

### `config/profile.yml`

- `name`：显示在浏览器标签标题中。
- `visitor_map`：MapMyVisitors 访客地图 ID（图片版嵌入代码中 `map.png?d=` 后面的值），留空则不显示访客地图；`visitor_map_link`：嵌入代码中 `<a href="...">` 的统计页链接。

### `config/scholars.yml`

学者按文件中的顺序显示。每位学者的字段：

| 字段 | 说明 |
| --- | --- |
| `id` | 唯一标识，只能用小写英文、数字或连字符，用作详情页网址 |
| `name` / `institution` / `position` | 姓名、机构、职位（职位可留空） |
| `photo` | 有权使用的 HTTPS 图片链接，或站内路径如 `assets/scholars/<id>.jpg`（建议 400×400 正方形）；留空显示首字母 |
| `website` | 个人主页，卡片上点击姓名跳转到这里；留空则改为跳转 Google Scholar |
| `scholar` | Google Scholar 主页链接，卡片上的 "Recent research →" 跳转到这里 |
| `interests` | 2–3 个研究方向，显示为卡片上的标签（建议参考 Google Scholar 关键词） |
| `openalex` | 经本人身份核验的 OpenAlex 作者 ID（A 开头）或作者 URL。同一人被 OpenAlex 拆成多个档案时用 `\|` 连接，如 `A1\|A2`。不确定时留空 |
| `rss` | 官方新闻 RSS/Atom 地址列表 |
| `funding` | 手工列出的基金名称；留空则卡片上不显示 |

#### 当前学者名单（18 位）

Osvaldo Simeone、Nicola Paoletti、Sangwoo Park、Amirmohammad Farzaneh、Michele Caprio、Samuel Kaski、Siu Lun Chau、Miguel Rodrigues、Gaojie Jin、Ying Jin、Emmanuel Candès、Matthew Wicker、Yao Xie、Anastasios N. Angelopoulos、Rina Foygel Barber、Aaditya Ramdas、Feng Liu、Adam Fisch。

- 18 位均已有头像、Google Scholar 链接和研究方向标签；17 位已填写 OpenAlex ID。
- 头像优先取自个人主页或机构主页；Sangwoo Park、Matthew Wicker、Anastasios N. Angelopoulos、Rina Foygel Barber 的头像取自其 Google Scholar 档案（原图 256px）。
- 研究方向取自 Google Scholar 关键词；关键词不足 3 个时（Rina Foygel Barber、Aaditya Ramdas）根据其代表作或个人主页补充。

需要注意的 OpenAlex 数据问题（详见 `scholars.yml` 中的注释）：

| 学者 | 情况 |
| --- | --- |
| Sangwoo Park | `openalex` 留空：其档案 A5118899957 混入了另一位同名作者（KAIST，LLM 方向）的大量论文 |
| Feng Liu | 档案 A5100639398 中约 1/5 的近期论文属于一位水文方向的同名作者，Research 页可能出现少量无关论文；介意可清空 |
| Aaditya Ramdas | 只用 A5032389695 和 A5158061644；同 ORCID 的 A5054501860 以材料科学论文为主，已排除 |
| Adam Fisch | 档案 A5130381508 已用 2017、2024 年两篇代表作核实，但只收录约 40 篇，可能有部分论文在其他档案中未被合并 |
| Osvaldo Simeone 等 | OpenAlex 把同一人拆成了多个档案，已用 `\|` 合并 |

其他：Matthew Wicker 暂无个人主页，卡片姓名链接到其 Google Scholar；Anastasios N. Angelopoulos 按要求标注为 UC Berkeley（其主页显示目前为 Arena 联合创始人兼 CEO，此前为 UC Berkeley 博士后）。

不要把私人笔记或密钥放入公开仓库。学者照片版权归本人或所在机构，公开发布前如有疑问请与本人确认。

#### 新增一位学者的步骤

1. 找到其 Google Scholar 主页，确认机构；关键词作为 `interests`（取 2–3 个）。
2. 头像存为 `assets/scholars/<id>.jpg`（400×400 正方形）。
3. 在 OpenAlex（https://api.openalex.org/authors?search=姓名）中找作者 ID：用 1–2 篇代表作反查（`/works?search=论文标题`，看作者列表里的 ID），并检查该档案最近的论文是否属于本人；同名作者混入严重时留空。
4. 在 `config/scholars.yml` 末尾按已有格式追加一条，运行 `python build.py` 预览。

### `config/books.yml`

Essential Readings 按文件中的顺序以单栏显示在 Research 页顶部。字段：`title`、`authors`、`publisher`（出版方或 arXiv 编号 + 年份）、`url`、`image`（封面图站内路径，如 `assets/books/<名称>.jpg`，可选）、`type`（如 Book / Paper，可选）、`description`（1–2 句简介，可选）。删除文件或清空内容则不显示该栏。书籍用出版社封面，论文用 PDF 首页截图。

当前 6 条：Machine Learning for Engineers（Simeone）、Probabilistic Machine Learning: An Introduction（Murphy）、Theoretical Foundations of Conformal Prediction（Angelopoulos, Barber, Bates）、Hypothesis Testing with E-values（Ramdas, Wang）、Conformal Prediction Through the Lens of Hypothesis Testing（Tibshirani, Barber, Ramdas）、Testing Statistical Hypotheses（Lehmann, Romano）。

### `config/topic_filter.yml`

决定 Research 列表（以及学者详情页）显示哪些论文。一篇论文满足以下**任一**条件即保留（不区分大小写）：

- 其 OpenAlex 子领域在 `subfields` 中（默认 `Statistics and Probability`）；
- 其 OpenAlex 主题 ID 在 `topics` 中（默认包含 Statistical Methods and Inference、Statistical Methods and Bayesian Inference 等）；
- 标题或 OpenAlex 关键词中包含 `terms` 里的任一词组（如 conformal、hypothesis test、e-value、selective inference、uncertainty quantification、calibrat、credal、pac-bayes 等）。

摘要不参与匹配（摘要中常见的 "inference" 会误伤 LLM 推理等无关论文）。RSS 的 Lab News 不过滤。`enabled: false` 关闭过滤；`label` 为 Research 栏说明文字中显示的主题名；`per_scholar` 为 Research 列表中每位学者最多显示的论文数（默认 1，取最新的；设为 0 则显示全部匹配论文）。学者详情页不受 `per_scholar` 限制，显示该学者全部匹配论文。修改此文件后只需重新 `python build.py`，无需重新抓取数据。

以 2026-12 的真实 OpenAlex 数据测试：18 位学者共 781 条记录，主题过滤后保留约一半；按 `per_scholar: 1` 后 Research 列表显示 16 条（Sangwoo Park 未配置 OpenAlex；Simeone 与 Farzaneh 的最新论文为合著，合并为一条）。被排除的主要是纯工程、系统、视觉等方向的论文，以及同名作者混入的无关论文。

## 访客地图（MapMyVisitors）

- 使用 MapMyVisitors 的**图片版平面地图**（不用 JavaScript 版或地球版）：浏览器加载 `map.png` 这一张图片时即完成计数，不依赖额外的统计接口。此前的地球插件请求能发出但后台不计数，因此已弃用。
- 地图显示在所有页面最底部的右下角（正文栏之外、贴近窗口右边缘），因此访问任何页面都会被统计；点击地图打开 MapMyVisitors 统计页。
- 仅在正式部署的网站上加载；本地 `file://` 或 `localhost` 预览不加载，避免记录虚假访问。
- `templates/base.html` 中的 `<meta name="referrer" content="no-referrer-when-downgrade">` 让浏览器向 MapMyVisitors 发送完整网址（而不只是 `onversion.github.io` 域名），以便与注册的网站地址 `https://onversion.github.io/jiayi_huang/` 匹配，请勿删除。
- 若以后更换网址或重新生成嵌入代码，在 MapMyVisitors 为新地址获取**图片版**地图代码，把 `map.png?d=` 后面的值填入 `visitor_map`，把 `<a href>` 链接填入 `visitor_map_link`。

## 部署

### 当前部署（已完成）

- 仓库 [Onversion/jiayi_huang](https://github.com/Onversion/jiayi_huang)，分支 `main`；Pages 的 Source 为 **GitHub Actions**；仓库 Secret 中已配置 `OPENALEX_API_KEY`。
- 工作流 `.github/workflows/deploy.yml`（Update and publish radar）每周一 06:17 UTC（可能延迟）或手动触发（Actions > Run workflow）时：`update.py` 抓取 OpenAlex → 有新数据时由 `radar-bot` 提交 `data/updates.json` → `build.py` 构建 → 发布到 Pages。普通推送到 `main` 只用现有数据重新构建并发布，不抓取新数据；想立即更新可手动触发。
- 运行记录在仓库的 Actions 页面查看；某次失败时旧网站保持不变，修复后可点 **Re-run all jobs** 重跑。

### 日常修改与发布

```bash
git pull            # 先拉取：radar-bot 每周一会向仓库提交新数据，不拉取会导致 push 被拒绝
# 修改文件，本地 python build.py 预览
git add -A
git commit -m "说明本次修改"
git push            # 推送后自动部署，约 1–3 分钟生效
```

### 从零部署到新仓库

1. 新建 GitHub 仓库，上传项目根目录的所有文件（包含 `.github` 隐藏目录），默认分支 `main`。
2. Settings > Pages > Source 选择 **GitHub Actions**。
3. Settings > Secrets and variables > Actions 添加 `OPENALEX_API_KEY`（在 https://openalex.org/settings/api 免费取得）。
4. Actions > Update and publish radar > Run workflow。成功后在部署步骤输出中查看网址。
5. 网址变化后，需在 MapMyVisitors 为新地址重新获取访客地图代码（见上文）。

仓库需允许 Actions 写入数据（工作流已声明 `contents: write`；若提交数据一步报权限错误，在 Settings > Actions > General 将 Workflow permissions 设为 Read and write）。公开 Pages 网站人人可见。网址固定带有 `onversion.github.io`，如需只显示个人名称，需要购买并绑定自定义域名。

## 数据说明

- OpenAlex 每次获取每位学者最近 50 篇论文（多个 ID 用 `|` 连接时合计 50 篇），并保存其 OpenAlex 主题、子领域和关键词供主题过滤使用；RSS 获取源中提供的新闻；旧记录按来源 ID 保留在 `data/updates.json`。主题过滤在 `build.py` 生成网页时进行，`data/updates.json` 中保存的是全部论文。
- 更新失败时工作流停止部署，保留旧网站。注意：目前任意一位学者抓取失败（如网络超时）都会使当天整个更新失败。
- 不带 API key 访问 OpenAlex 时，同一网络共享一个很小的每日免费额度，频繁查询会返回 429（Too Many Requests）；本地调试请自行申请 key，Actions 中使用仓库 Secret 里的 key。
- 没有 RSS 的普通网页不会自动抓取；Funding、研究方向、Essential Readings 需手动维护。
- 日期使用来源发表日期，无日期则显示 "Date unavailable"；数据不是实时更新的。
- API 密钥只在 Actions 中使用，不会进入网页。

## 项目结构

```
config/      profile.yml（姓名、访客地图 ID）、scholars.yml（关注学者）、books.yml（Essential Readings）、
             topic_filter.yml（Research 主题过滤）
templates/   base.html（导航栏与访客地图）、home.html（Home）、scholars.html（卡片墙）、
             detail.html（学者详情）、feed.html（Research 与 Essential Readings）、items.html（论文/新闻条目）
assets/      style.css、search.js、home/home.css、home/images/（Home 图片）、scholars/（学者头像）、books/（读物封面）
data/        updates.json（自动更新的论文与新闻）
build.py     生成静态网站到 site/
update.py    从 OpenAlex / RSS 拉取更新（每周一由 GitHub Actions 自动运行）
.github/     workflows/deploy.yml（每日更新 + 构建 + 发布到 GitHub Pages）
site/        build.py 的输出，每次构建都会删除重建，已在 .gitignore 中，不要手动修改
```

`assets/home/images/` 只保留 Home 页实际用到的 8 张图片；原主页的其余图片仍在原主页仓库中。`.gitignore` 忽略 `site/`、`.idea/`（PyCharm 本地配置）、`__pycache__/` 和 `.env`。
