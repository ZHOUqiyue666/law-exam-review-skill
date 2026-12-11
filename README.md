# 法学期末复习与押题预测 Skill (`law-exam-review`)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 AI，自动完成法条与真题信号统计、对齐任课老师学术立场，端到端产出三件高含金量期末复习装备：

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀，以及开箱可渲染的 **Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题与**逐条踩分点参考答案**，并附 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 (`03_review_dashboard.html`)**：**零外部 CDN 依赖**、单文件双击即可打开的编辑级响应式 Web 工作台；内置 **「外观工坊」全自由定制引擎（5 套预设皮肤 + 全颜色拾色器 + 6 种纸张/布纹/磨砂质感 + 浓淡滑块 + 字体/圆角微调）**、**「图形脑图 + 大纲精读」双模式思维导图**、**3D 翻转记忆闪卡**与**卷宗级踩分点自测**。

---

## 效果预览（外观工坊 × 全自由配色与质感实机截图）

### 1. 【外观工坊 & 宣纸书页 (`classic + paper`)】全自由取色 + 质感滑块
点击右上角「**外观工坊**」展开悬浮控制面板，可自由调节页面底色、卡片纸色、主题主色、强调预警、正文墨色及**脑图 4 支路颜色**，并实时调节质感浓淡（`0–100%`）与预览 **6 种纯离线质感**：

![外观工坊与宣纸书页质感](docs/screenshots/01-studio-paper.png)

### 2. 【古籍羊皮自定义配色 & 羊皮卷宗 (`custom + kraft`)】真 3D 翻转记忆闪卡
自选**古籍羊皮**温暖配色与「**羊皮卷宗**」双线卷轴框质感，正反面 **3D 翻转记忆卡片**配 `ANS` 水印编号与四态进度条（绿=已掌握 / 琥珀=模糊 / 红=待强化 / 灰=未刷），状态实时存入 `localStorage`：

![羊皮卷宗质感与自定义配色闪卡](docs/screenshots/02-custom-kraft-flashcards.png)

### 3. 【书院墨韵 & 方格手账 (`forest + grid + sharp`)】工程方格押题自测
温润青墨色调配合 **Hobonichi 风格方格手账格线** 与「利落直边」卡片形制，展开可见分值胶囊、`押题热度` 进度条、`【结论】/【论证】` 分区示范与逐条踩分点：

![方格手账质感与押题自测](docs/screenshots/03-grid-forest-predictions.png)

### 4. 【蔷薇手账 & 亚麻布纹 (`rose + linen + soft`)】装帧织纹双栏大纲精读
柔雾粉樱配色配合 **亚麻布纹双线虚线装帧边框**与「柔雾大圆」圆角，支持「全部展开/收起」与右侧吸顶深度详情面板联动：

![亚麻布纹质感与双栏大纲精读](docs/screenshots/04-linen-rose-outline.png)

### 5. 【自选薰衣草紫 & 琉璃磨砂 (`custom + glass`)】深空半透明立场与冲刺
暗夜模式下叠加 **琉璃磨砂毛玻璃材质（`backdrop-filter`）**与自选主色 `#A78BFA`，居中 `VS` 徽章直观对比「`师` 老师立场 vs `书` 教材通说」，下方 `DAY 01`–`DAY 03` 冲刺清单实时统计进度：

![琉璃磨砂质感与暗夜立场冲刺](docs/screenshots/05-glass-dark-conflicts.png)

---

## 核心特色

- **「外观工坊」全自由配色 + 6 大离线材质质感**：
  - **全自由拾色器**：支持自定义 **页面底色 (`bg`)、卡片纸色 (`surface`)、主题主色 (`primary`)、强调预警 (`accent`)、正文墨色 (`text`)** 与 **脑图四分支色 (`b0–b3`)**，并自动依据 WCAG 亮度对比度推导衍生色与深浅模式；另内置 5 套精选预设与 4 组灵感调色板。
  - **6 种纯 CSS/内联 SVG 材质（零外链 CDN）**：`smooth`（丝滑釉面）、`paper`（宣纸书页）、`kraft`（羊皮卷宗）、`grid`（方格手账）、`linen`（亚麻布纹）、`glass`（琉璃磨砂），支持质感浓淡滑块、`书卷衬线 / 现代黑体 / 柔和圆体` 字体与 3 档卡片圆角，全部配置离线持久化且可一键导出 CLI 参数。
- **双模式交互思维导图**：既可在「图形脑图」中以 MindNode 风格 SVG 平滑贝塞尔曲线树全局纵览、缩放 HUD、点击节点弹出右侧精读卡，也可无缝切回「大纲精读」双栏树逐条排查。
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
│   └── screenshots/                           # 5 张外观工坊 × 质感实机效果截图
├── packages/
│   └── law-exam-review.zip                    # 开箱即用的干净 ZIP 技能包（WorkBuddy/TRAE 直接导入）
├── scripts/
│   └── package_skill.py                       # 一键打包干净 Skill ZIP 的工具脚本
├── skills/
│   └── law-exam-review/                       # 独立标准化 Skill 包
│       ├── SKILL.md                           # 主工作流、多平台元数据与法学铁律
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料提取与法条/真题信号统计
│       │   └── render_dashboard.py            # review_data.json 校验与离线看板渲染（--theme/--texture/--palette）
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema
│       └── templates/
│           └── dashboard-template.html        # 无外链 CDN 的全自由配色与质感交互模板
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

如果你希望先在本地单独提取资料文本、指定视觉皮肤/质感/自定义色板渲染 HTML 看板或重新打包 ZIP，也可以直接调用内附脚本（Python 3.9+ 标准库即可运行）：

```bash
# 1. 批量提取多源资料与信号统计
python3 skills/law-exam-review/scripts/extract_materials.py \
  examples/civil-law-demo/input \
  --out ./work

# 2. 校验 review_data.json 结构合法性
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json --validate-only

# 3. 生成零外链离线交互看板 HTML（支持预设主题、6 种质感与自定义 Hex 色板）
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json \
  --theme forest \
  --texture kraft \
  --palette "bg=#f4ead5,primary=#6b2d1f,accent=#b45309" \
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
  - [`03_review_dashboard.html`](./examples/civil-law-demo/output/03_review_dashboard.html) — 内置「外观工坊」全自由配色与 6 种材质质感的离线交互看板。

---

## 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
