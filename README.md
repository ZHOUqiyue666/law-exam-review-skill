# 法学期末复习与押题预测 Skill (`law-exam-review` v2.0)

[![CI Verification](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v2.0.0-b8323e)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/tag/v2.0.0)
[![Live Demos](https://img.shields.io/badge/GitHub%20Pages-在线体验-162c4d)](https://zhouqiyue666.github.io/law-exam-review-skill/)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 AI，自动完成多源解析与法条/真题信号统计、对齐任课老师学术立场，端到端产出三件高含金量期末复习装备：

> **在线零等待体验**：[**打开 GitHub Pages 演示门户**](https://zhouqiyue666.github.io/law-exam-review-skill/) ｜ [《民法总则与合同编》交互看板](https://zhouqiyue666.github.io/law-exam-review-skill/demo-civil.html) ｜ [《刑法总论》交互看板（徽墨横线版）](https://zhouqiyue666.github.io/law-exam-review-skill/demo-criminal.html) ｜ [下载 WorkBuddy / TRAE 安装包 (`law-exam-review.zip`)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/latest/download/law-exam-review.zip)

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀与开箱可渲染的 **Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题、**逐条踩分点参考答案**与 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 v2.0 (`03_review_dashboard.html`)**：**零外部 CDN 依赖**、单文件双击即可打开的编辑级响应式学习工作台，集成 **「外观工坊 v2（8 套主题 × 8 种纸张质感 × 全自由取色 × 字号疏密 × 个人座右铭 × 方案收藏）」**、**脑图个人笔记与跨模块跳转**、**3D 闪卡乱序与薄弱优先**、**限时模考自评计分** 以及 **零依赖导出中心（Anki CSV / 2× 高清 PNG / SVG / 备份与浓缩打印）**。

---

## v2.0 实机效果预览（Chromium 无头实测截图）

### 1. 【徽墨宣纸 × 横线法学本 (`ink + ruled`)】外观工坊 v2 + 个人座右铭 + 脑图节点笔记
全新 **8 套主题 × 8 种纸张质感**（2×4 紧凑宫格预览），支持调整正文字号、排版疏密、顶部铭牌座右铭，以及收藏最多 **3 组个人皮肤方案**；在脑图节点写下随堂笔记，节点即刻亮起绿色 `注` 徽章并显示 **「⚡ 关联闪卡 / 🎯 关联押题」** 一键直达按钮：

![外观工坊 v2 与徽墨横线法学本](docs/screenshots/01-studio-v2-ink-ruled.png)

### 2. 【古籍羊皮 × 羊皮卷宗 (`parchment + kraft`)】全真限时模考倒计时、草稿默写与踩分点计分
押题库新增 **30/60/120 分钟模考倒计时**、每题可折叠 **本地实时保存草稿框**，以及 **逐条踩分点勾选框**，自动解析分值并实时汇总 `自评得分：3 / 72 分`：

![限时模考与踩分点计分](docs/screenshots/02-mock-exam-kraft.png)

### 3. 【莫兰迪雾蓝 × 点阵康奈尔 (`morandi + dotgrid`)】闪卡乱序抽考 + 零依赖导出中心
支持**乱序抽考**与**薄弱优先排序**；右上角 **「导出 ▾」** 一键本地生成 **Anki 记忆闪卡（UTF-8 BOM CSV）**、**2× 高清导图 PNG**、**矢量导图 SVG**、**Markdown 个人笔记提纲**、**JSON 进度/配色全量备份与恢复** 以及 **A4 浓缩考前条省纸打印**：

![莫兰迪点阵与零依赖导出中心](docs/screenshots/03-export-morandi-dotgrid.png)

### 4. 【黑金典藏 × 琉璃磨砂 (`obsidian + glass`)】刑法立场冲突预警 (`VS`) 与 3 日冲刺
在深色毛玻璃质感下对照**「任课老师首选口径（如刑法四要件 / 法定符合说 / 防卫意识不要说）VS 教材通说」**，下方 3 日冲刺清单打卡实时联动顶部进度条：

![黑金典藏与刑法立场冲刺](docs/screenshots/04-obsidian-glass-criminal.png)

### 5. 【GitHub Pages 在线门户 Showcase (`docs/index.html`)】开箱即览双科示范与安装直达
仓库自带零外链展示门户，集成民法、刑法双科交互看板入口与实机截图画廊：

![GitHub Pages 展示门户](docs/screenshots/05-pages-portal.png)

---

## v2.0 核心升级一览

- **「外观工坊 v2」全自由视觉与个性化引擎**：
  - **8 套自研零依赖主题**：`classic`（法典鎏金）、`minimal`（清岚极简）、`forest`（书院墨韵）、`rose`（蔷薇手账）、`dark`（暗夜星辰）、`ink`（徽墨宣纸）、`morandi`（莫兰迪雾蓝）、`obsidian`（黑金典藏）。
  - **8 种纯 CSS / 内联 SVG 纸张质感**：`smooth`（丝滑釉面）、`paper`（宣纸书页）、`kraft`（羊皮卷宗）、`ruled`（横线法学本，带左侧红色装订竖线）、`dotgrid`（点阵康奈尔）、`grid`（方格手账）、`linen`（亚麻布纹）、`glass`（琉璃磨砂）。
  - **全自由取色 + 排版个性化**：9 通道色板取色（含脑图 4 支路颜色）、质感浓淡滑块、3 档字体与圆角、**正文字号 (`sm/md/lg`)**、**卡片疏密 (`compact/balanced/spacious`)**、**个人考前座右铭**、**最多 3 组方案收藏** 与 **一键复制 / 粘贴导入 CLI 或 JSON 参数**。
- **解析引擎升级 (`extract_materials.py`)**：
  - **PPTX 深度解析**：依据 `ppt/presentation.xml` `p:sldIdLst` 按**真实幻灯片播放顺序**读取（即使内部重排过 `slideN.xml`），自动转换内嵌 `a:tbl` 对比表为 Markdown 表格、提取 `a:schemeClr` 主题重点/高亮/下划线与 `ppt/comments/` 幻灯片批注。
  - **DOCX 深度解析**：除标题层级、Markdown 表格与 `footnotes.xml` 脚注外，新增识别高亮底纹 (`w:highlight`)、彩色标红 (`w:color`)、下划线 (`w:u`)、尾注 (`word/endnotes.xml`) 与批注 (`word/comments.xml`)。
  - **法条中文数字归并 + 段落语境推断**：自动将 `《民法典》 第一百七十二条` / `《刑法》第二十条` 规范化为 `《民法典》第172条` / `《刑法》第20条` 合并统计频次，并根据段落主法典自动推断同段裸条文归属（如承接前文的 `第21条`）。
  - **旧版 `.doc` / `.ppt` 转换兼容**：若系统安装了 LibreOffice (`soffice`)，自动无头转换后解析，否则优雅移交多模态视觉队列。
- **备考学习闭环 + 零外链导出中心**：
  - 脑图节点支持**个人笔记实时本地保存 (`注` 徽章)** 与 **关联闪卡 / 押题跨模块直达跳转**。
  - 记忆闪卡支持**乱序抽考**与**薄弱优先排序**（待强化 > 模糊 > 未刷 > 已掌握）。
  - 押题库内置 **限时模考倒计时 (30/60/120m)**、**默写草稿箱**与**踩分点勾选计分器**。
  - 顶部 **导出中心** 纯本地导出 Anki CSV（UTF-8 BOM 兼容中文 Excel/Anki）、2× HiDPI 思维导图 PNG / 矢量 SVG、Markdown 提纲、JSON 进度全量备份恢复及 A4 省纸浓缩打印。

---

## 仓库目录结构

```text
law-exam-review-skill/
├── .github/workflows/
│   ├── ci.yml                                 # 自动化单元测试、Skill 打包与零 CDN 语法校验
│   └── release.yml                            # 推送 v* Tag 自动打包并发布 Release ZIP
├── docs/
│   ├── index.html                             # GitHub Pages 零外链在线门户
│   ├── demo-civil.html                        # 《民法总则与合同编》在线交互体验版
│   ├── demo-criminal.html                     # 《刑法总论》在线交互体验版
│   └── screenshots/                           # 5 张 v2.0 Chromium 实机效果截图
├── packages/
│   └── law-exam-review.zip                    # 开箱即用的干净 ZIP 技能包（WorkBuddy/TRAE 直接导入）
├── scripts/
│   └── package_skill.py                       # 一键打包干净 Skill ZIP 的脚本
├── skills/
│   └── law-exam-review/                       # 独立标准化 Skill 包 (v2.0.0)
│       ├── SKILL.md                           # 主工作流、多平台元数据与法学铁律
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料深度提取与法条/真题信号统计
│       │   └── render_dashboard.py            # review_data.json 校验与离线看板渲染
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema v2
│       └── templates/
│           └── dashboard-template.html        # 8 主题 × 8 质感 × 导出中心离线交互模板
├── examples/
│   ├── civil-law-demo/                        # 《民法总则与合同编》端到端示范样例
│   └── criminal-law-demo/                     # 《刑法总论（四要件 vs 三阶层）》端到端示范样例
└── tests/
    └── test_scripts.py                        # 14 项自动化单元测试与端到端校验
```

---

## 多平台安装指南（国内 + 国际主流 AI Agent 全兼容）

| 平台 / 客户端 | 推荐安装方式 |
| :--- | :--- |
| **腾讯 WorkBuddy 客户端** | ① 在 Releases 下载 [`law-exam-review.zip`](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/latest/download/law-exam-review.zip)（或使用仓库 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)），在客户端左侧「**技能 → 添加技能 → 上传技能**」拖拽导入；<br>② 或将 `skills/law-exam-review/` 复制到 `~/.workbuddy/skills/law-exam-review/`（Windows：`%USERPROFILE%\.workbuddy\skills\law-exam-review\`）。 |
| **WorkBuddy 开放平台** | 目录结构与 YAML 字段（`display_name` / `description_zh` / `version: 2.0.0` / `author` / `examples_zh`）已按规范配置就绪，可直接上传 `packages/law-exam-review.zip`。 |
| **腾讯云 CodeBuddy IDE / CLI** | 将 `skills/law-exam-review/` 复制到全局目录 `~/.codebuddy/skills/law-exam-review/` 或当前项目 `.codebuddy/skills/law-exam-review/`。 |
| **字节跳动 TRAE / TraeWork** | ① 在「**设置 → 技能与命令**」上传 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)；<br>② 或复制到项目 `.trae/skills/law-exam-review/` / 全局 `~/.trae-cn/skills/law-exam-review/`，亦可启用 `.agents/skills/` 自动发现。 |
| **阿里 Qoder / 通用 Agent Skills** | 将 `skills/law-exam-review/` 复制到项目 `.agents/skills/law-exam-review/` 目录即可自动加载。 |
| **Antigravity / Claude Code / Cursor / Codex** | ```bash<br>npx skills add ZHOUqiyue666/law-exam-review-skill<br># 或复制到本地：<br>mkdir -p .agents/skills && cp -r skills/law-exam-review .agents/skills/law-exam-review<br># Claude Code 全局：<br>mkdir -p ~/.claude/skills && cp -r skills/law-exam-review ~/.claude/skills/law-exam-review<br>``` |

---

## CLI 独立运行示例

```bash
# 1. 批量提取多源资料（支持 PPTX 播放顺序/表格/批注、DOCX 高亮/尾注与条文中文数字归并）
python3 skills/law-exam-review/scripts/extract_materials.py \
  examples/criminal-law-demo/input \
  --out ./work

# 2. 校验 review_data.json 结构合法性
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/criminal-law-demo/output/review_data.json --validate-only

# 3. 渲染带自定义视觉与座右铭的离线交互看板 HTML
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/criminal-law-demo/output/review_data.json \
  --theme ink \
  --texture ruled \
  --font serif \
  --font-size md \
  --density balanced \
  --motto "刑法总论 · 严格按四要件冲刺95+" \
  --out ./03_review_dashboard.html

# 4. 重新打包 WorkBuddy / TRAE 干净 ZIP 分发包
python3 scripts/package_skill.py
```

---

## 双部门法端到端演示样例

1. **《民法总则与合同编》(`examples/civil-law-demo/`)**
   - 突出「表见代理本人可归责性（诱因说）」「无权处分合同有效」立场对比，内置 20 节点思维导图、12 张 3D 闪卡、7 道主观题与踩分点答案。
   - 输出目录：[`01_review_handbook.md`](./examples/civil-law-demo/output/01_review_handbook.md) ｜ [`02_exam_prediction.md`](./examples/civil-law-demo/output/02_exam_prediction.md) ｜ [`03_review_dashboard.html`](./examples/civil-law-demo/output/03_review_dashboard.html)
2. **《刑法总论》(`examples/criminal-law-demo/`)**
   - 突出 **「四要件耦合体系（老师首选） vs 三阶层递进体系（教材参照）」**、**「打击错误：法定符合说 vs 具体符合说」** 与 **「偶然防卫：防卫意识不要说」** 三大典型学说分歧；输入包含真实错序 `p:sldIdLst` PPTX 与带批注/尾注/高亮 DOCX。
   - 输出目录：[`01_review_handbook.md`](./examples/criminal-law-demo/output/01_review_handbook.md) ｜ [`02_exam_prediction.md`](./examples/criminal-law-demo/output/02_exam_prediction.md) ｜ [`03_review_dashboard.html`](./examples/criminal-law-demo/output/03_review_dashboard.html)

---

## 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
```

当前包含 **14 项全链路测试**（覆盖 PPTX 播放重排与表格批注、DOCX 高亮/彩字/尾注/批注、中文条文数字归并与语境推断、XSS 防注入、全部 8 主题 × 8 材质渲染、WorkBuddy ZIP 洁净校验、以及民法 & 刑法端到端样例）。

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
