# 法学期末复习与押题预测 Skill (`law-exam-review`)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 AI，自动完成法条与真题信号统计、对齐任课老师学术立场，端到端产出三件高含金量期末复习装备：

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀，以及开箱可渲染的 **Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题与**逐条踩分点参考答案**，并附 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 (`03_review_dashboard.html`)**：**零外部 CDN 依赖**、单文件双击即可打开的编辑级响应式 Web 工作台，内置 **5 套精选美学主题（法典鎏金 / 清岚极简 / 书院墨韵 / 蔷薇手账 / 暗夜星辰）**、**「图形脑图（MindNode 风格 SVG 贝塞尔曲线）+ 大纲精读」双模式思维导图**、**3D 翻转记忆闪卡**与**卷宗级踩分点自测**。

---

## 效果预览（5 套视觉主题 ×《民法总则与合同编》实测看板）

### 1. 【法典鎏金 (`classic`)】横向图形思维导图 & 老师立场标红
暖羊皮纸与赭金法典色调，横向 **MindNode 风格 SVG 贝塞尔连线脑图**配合右下角缩放 HUD，叶节点单行防断词排版与 `师` 冲突标记一目了然：

![法典鎏金主题与图形思维导图](docs/screenshots/01-mindmap-classic.png)

### 2. 【清岚极简 (`minimal`)】真 3D 翻转记忆闪卡 & 四态掌握度进度条
清透冷蓝高定风格，支持按章节/题型/星级筛选与「仅复习薄弱项」；正反面采用 **3D 翻转卡片**（含 `ANS` 编号水印、法条核验标签与背诵口诀），键盘 `Space` 翻面、`1/2/3` 标记 `已掌握 / 模糊 / 待强化` 并持久化到 `localStorage`：

![清岚极简主题与 3D 记忆闪卡](docs/screenshots/02-flashcards-minimal.png)

### 3. 【书院墨韵 (`forest`)】卷宗级押题热度条 & 三段论踩分点答案
温润竹墨书院质感，支持按题型过滤预测题，默认折叠答案方便闭卷自测；展开可见题型分值胶囊、`押题热度` 进度条、`【结论】/【论证】` 分区高亮与逐条踩分点清单：

![书院墨韵主题与押题自测](docs/screenshots/03-predictions-forest.png)

### 4. 【蔷薇手账 (`rose`)】双栏大纲精读 & 右侧吸顶详情卡
柔雾粉樱手账审美，支持「全部展开 / 全部收起」与即时关键词高亮，左侧分色枝点树与右侧吸顶深度详情面板联动展示老师备注与口诀：

![蔷薇手账主题与大纲精读](docs/screenshots/04-outline-rose.png)

### 5. 【暗夜星辰 (`dark`)】居中性微章 `VS` 立场对比 & 三日冲刺清单
深夜护眼琉璃星空模式，双栏卡片中置 `VS` 徽章直观对照「`师` 任课老师 PPT 首选立场 vs `书` 教材通说」，下方 `DAY 01`–`DAY 03` 冲刺任务清单实时统计完成率：

![暗夜星辰主题与立场冲突冲刺](docs/screenshots/05-conflicts-dark.png)

---

## 核心特色

- **5 套高定美学皮肤 + 吸顶毛玻璃导航**：内置「法典鎏金 (`classic`)」「清岚极简 (`minimal`)」「书院墨韵 (`forest`)」「蔷薇手账 (`rose`)」「暗夜星辰 (`dark`)」5 种风格，支持导出时通过 `--theme` 指定默认皮肤，也可在页面顶部随时一键切换；搭配紧致 Bento 考情条，主工作区首屏直观可见。
- **双模式交互思维导图**：既可在「图形脑图」中以 SVG 平滑贝塞尔曲线树全局纵览、滚轮/HUD 缩放、点击节点弹出右侧精读卡，也可无缝切回「大纲精读」双栏树逐条排查。
- **任课老师立场优先（Instructor-First）**：针对中国高校法学自主命题特点（如刑法四要件 vs 三阶层、表见代理是否要求本人可归责性、无权处分区分原则），自动比对老师 PPT 与教材分歧，显著标红预警并将老师口径设为考场首选答案。
- **法条零幻觉防线（Anti-Hallucination）**：所有从上传资料原文核验的法条均标注 `[资料明确]`；模型补充的关联制度若原文件未见条文号，强制标注 `[待核对条文号]` 或仅引用制度名称，杜绝考场误背错误条号。
- **零第三方依赖、跨平台通用**：脚本 `extract_materials.py` 与 `render_dashboard.py` 仅使用 Python 3.9+ 标准库；原生解析 `.pptx`（含页序修正、演讲者备注、加粗标红重点）、`.docx`（含标题层级、Markdown 表格还原、脚注）与 GB18030/UTF-8 文本，并将扫描版 PDF 与真题/板书图片列入视觉队列交由 Agent 原生多模态读图转录。
- **全平台兼容（国内 + 海外）**：严格遵循 WorkBuddy 开放平台、CodeBuddy、TRAE 及 Agent Skills 开放标准，同时内置「无 Python / 纯对话降级模式」，即使在无终端权限的客户端网页版也能照常生成完整三件套。

---

## 仓库目录结构

```text
law-exam-review-skill/
├── README.md                                  # 项目主文档与多平台安装指南
├── LICENSE                                    # MIT License
├── .gitignore
├── docs/
│   └── screenshots/                           # 5 套视觉主题实机效果截图
├── packages/
│   └── law-exam-review.zip                    # 开箱即用的干净 ZIP 技能包（WorkBuddy/TRAE 直接导入）
├── scripts/
│   └── package_skill.py                       # 一键打包干净 Skill ZIP 的工具脚本
├── skills/
│   └── law-exam-review/                       # 独立标准化 Skill 包
│       ├── SKILL.md                           # 主工作流、多平台元数据与法学铁律
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料提取与法条/真题信号统计
│       │   └── render_dashboard.py            # review_data.json 校验与离线看板渲染（支持 --theme）
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema
│       └── templates/
│           └── dashboard-template.html        # 无外链 CDN 的 5 主题编辑级交互 HTML 模板
├── examples/
│   └── civil-law-demo/                        # 《民法总则与合同编》端到端完整样例
│       ├── input/                             # 真实 PPTX / DOCX / 近3年真题样例
│       └── output/                            # 生成的手册、押题卷、JSON 与交互看板
└── tests/
    └── test_scripts.py                        # 自动化单元测试与端到端校验
```

---

## 多平台安装指南（国内 + 国际主流 AI Agent 全兼容）

| 平台 / 客户端 | 推荐安装方式 |
| :--- | :--- |
| **腾讯 WorkBuddy 客户端** | ① 下载 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)，在客户端左侧「**技能 → 添加技能 → 上传技能**」拖拽导入；<br>② 或将 `skills/law-exam-review/` 复制到 `~/.workbuddy/skills/law-exam-review/`（Windows：`%USERPROFILE%\.workbuddy\skills\law-exam-review\`）。 |
| **WorkBuddy 开放平台** | 目录结构（`SKILL.md` + `references/` + `scripts/` + `templates/`）与 YAML 字段（`display_name` / `description_zh` / `version` / `author` / `examples_zh`）已按官方规范配置就绪，可直接上传 `packages/law-exam-review.zip`。 |
| **腾讯云 CodeBuddy IDE / CLI** | 将 `skills/law-exam-review/` 复制到全局目录 `~/.codebuddy/skills/law-exam-review/` 或当前项目 `.codebuddy/skills/law-exam-review/`。 |
| **字节跳动 TRAE / TraeWork** | ① 在「**设置 → 技能与命令**」上传 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)；<br>② 或复制到项目 `.trae/skills/law-exam-review/` / 全局 `~/.trae-cn/skills/law-exam-review/`，亦可启用 `.agents/skills/` 自动发现。 |
| **阿里 Qoder / 通用 Agent Skills** | 将 `skills/law-exam-review/` 复制到项目 `.agents/skills/law-exam-review/` 目录即可自动加载。 |
| **Antigravity / Claude Code / Cursor / Codex** | ```bash<br>npx skills add ZHOUqiyue666/law-exam-review-skill<br># 或复制到本地：<br>mkdir -p .agents/skills && cp -r skills/law-exam-review .agents/skills/law-exam-review<br># Claude Code 全局：<br>mkdir -p ~/.claude/skills && cp -r skills/law-exam-review ~/.claude/skills/law-exam-review<br>``` |

> **无 Python / 纯网页端兼容说明**：若你使用的客户端未开启本地 Python/终端执行权限，`SKILL.md` 已内置降级指引，AI 会直接用内置文档/视觉能力读取资料，并直接基于 `templates/dashboard-template.html` 注入 JSON 输出可用的 `03_review_dashboard.html`。

---

## 使用方法

### 1. 整理你的课程资料文件夹
推荐把同门课程的材料放在同一目录下（文件可混放，也可按子目录归类，脚本会根据路径与文件名关键词自动识别角色）：

```text
my-criminal-law/
├── 第1-8讲课件.pptx
├── 刑法总论教材重点节选.pdf
├── 2023-2025期末真题.docx
└── 考前划重点板书.jpg
```

### 2. 对话触发示例
在支持 Agent Skills 的 AI 助手（WorkBuddy、TRAE、CodeBuddy、Antigravity、Claude Code 等）中直接发送：

> 请使用 `law-exam-review` 帮我整理 `my-criminal-law/` 目录下的《刑法总论》期末复习资料。我下周二闭卷考试，题型大概是名解、简答、论述和案例分析，请帮我生成复习手册、题型预测押题和交互式复习看板。

---

## CLI 工具独立运行说明

如果你希望先在本地单独提取资料文本、指定视觉皮肤渲染 HTML 看板或重新打包 ZIP，也可以直接调用内附脚本（Python 3.9+ 标准库即可运行）：

```bash
# 1. 批量提取多源资料与信号统计
python3 skills/law-exam-review/scripts/extract_materials.py \
  examples/civil-law-demo/input \
  --out ./work

# 2. 校验 review_data.json 结构合法性
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json --validate-only

# 3. 生成零外链离线交互看板 HTML（可选默认皮肤：classic / minimal / forest / rose / dark）
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json \
  --theme forest \
  --out ./03_review_dashboard.html

# 4. 重新打包干净的 ZIP 技能分发包
python3 scripts/package_skill.py
```

---

## 效果演示：`examples/civil-law-demo/`

仓库内置一套完整的《民法总则与合同编》端到端示范样例：
- **输入资料 (`examples/civil-law-demo/input/`)**：含 8 讲真实 `.pptx`（带讲师备注与标红立场）、`.docx` 教材节选（含对比表与脚注）及 2023–2025 三年期末真题。
- **生成产物 (`examples/civil-law-demo/output/`)**：
  - [`01_review_handbook.md`](./examples/civil-law-demo/output/01_review_handbook.md) — 含「表见代理本人可归责性」「第597条无权处分合同有效」立场预警与 Mermaid 全局思维导图。
  - [`02_exam_prediction.md`](./examples/civil-law-demo/output/02_exam_prediction.md) — 含近3年命题规律、三维押题榜、7道全真模拟踩分点答案与3天冲刺路线。
  - [`03_review_dashboard.html`](./examples/civil-law-demo/output/03_review_dashboard.html) — 支持 5 套高定美学皮肤、MindNode 风格图形脑图与 3D 记忆闪卡的离线交互看板。

---

## 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
