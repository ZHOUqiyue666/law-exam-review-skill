# 法学期末复习与押题预测 Skill (`law-exam-review`)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 Agent，自动完成法条与真题信号统计、对齐任课老师学术立场，端到端产出三件高含金量期末复习装备：

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀，以及开箱可渲染的 **Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题与**逐条踩分点参考答案**，并附 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 (`03_review_dashboard.html`)**：**零外部 CDN 依赖**、单文件双击即可打开的响应式 Web 工作台，内置**可折叠交互思维导图**、**记忆闪卡（支持翻面、快捷键与 `localStorage` 掌握度记忆）**、**踩分点折叠自测**与**浅色纸白/深色护眼双主题切换**。

---

## 核心特色

- **任课老师立场优先（Instructor-First）**：针对中国高校法学自主命题特点（如刑法四要件 vs 三阶层、表见代理是否要求本人可归责性、无权处分区分原则），自动比对老师 PPT 与教材分歧，显著标红预警并将老师口径设为考场首选答案。
- **法条零幻觉防线（Anti-Hallucination）**：所有从上传资料原文核验的法条均标注 `[资料明确]`；模型补充的关联制度若原文件未见条文号，强制标注 `[待核对条文号]` 或仅引用制度名称，杜绝考场误背错误条号。
- **零第三方依赖、跨平台通用**：脚本 `extract_materials.py` 与 `render_dashboard.py` 仅使用 Python 3.9+ 标准库；原生解析 `.pptx`（含页序修正、演讲者备注、加粗标红重点）、`.docx`（含标题层级、Markdown 表格还原、脚注）与 GB18030/UTF-8 文本，并将扫描版 PDF 与真题/板书图片列入视觉队列交由 Agent 原生多模态读图转录。

---

## 仓库目录结构

```text
law-exam-review-skill/
├── README.md                                  # 项目文档
├── LICENSE                                    # MIT License
├── .gitignore
├── skills/
│   └── law-exam-review/                       # 独立可安装的标准化 Skill 包
│       ├── SKILL.md                           # 主工作流与法学铁律规范
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料提取与法条/真题信号统计
│       │   └── render_dashboard.py            # review_data.json 校验与离线看板渲染
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema
│       └── assets/
│           └── dashboard-template.html        # 无外链 CDN 的单文件交互 HTML 模板
├── examples/
│   └── civil-law-demo/                        # 《民法总则与合同编》端到端完整样例
│       ├── input/                             # 真实 PPTX / DOCX / 近3年真题样例
│       └── output/                            # 生成的手册、押题卷、JSON 与交互看板
└── tests/
    └── test_scripts.py                        # 自动化单元测试与端到端校验
```

---

## 安装方式

### 方式一：Antigravity（项目级或全局）
将仓库中的 `skills/law-exam-review/` 复制到当前工作区的 `.agents/skills/` 目录即可自动发现：

```bash
mkdir -p .agents/skills
cp -r /path/to/law-exam-review-skill/skills/law-exam-review .agents/skills/law-exam-review
```

### 方式二：Claude Code / Cursor / Codex / 通用 `npx skills`
```bash
# 使用 skills CLI 直接从 GitHub 安装（发布后替换为你的仓库地址）
npx skills add <your-username>/law-exam-review-skill

# 或手动复制到 Claude Code / Cursor 全局或项目 skills 目录
mkdir -p ~/.claude/skills
cp -r /path/to/law-exam-review-skill/skills/law-exam-review ~/.claude/skills/law-exam-review
```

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
在支持 Agent Skills 的 AI 助手中直接发送：

> 请使用 `law-exam-review` 帮我整理 `my-criminal-law/` 目录下的《刑法总论》期末复习资料。我下周二闭卷考试，题型大概是名解、简答、论述和案例分析，请帮我生成复习手册、题型预测押题和交互式复习看板。

---

## CLI 工具独立运行说明

如果你希望先在本地单独提取资料文本或重新渲染 HTML 看板，也可以直接调用内附脚本（Python 3.9+ 标准库即可运行）：

```bash
# 1. 批量提取多源资料与信号统计
python3 skills/law-exam-review/scripts/extract_materials.py \
  examples/civil-law-demo/input \
  --out ./work

# 支持显式指定角色路径覆盖自动分类：
# python3 skills/law-exam-review/scripts/extract_materials.py \
#   --slides ./ppt/ --textbooks ./book.pdf --exams ./真题/ --notes ./笔记.md --out ./work

# 2. 校验 review_data.json 结构合法性
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json --validate-only

# 3. 生成零外链离线交互看板 HTML
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/civil-law-demo/output/review_data.json \
  --out ./03_review_dashboard.html
```

---

## 效果演示：`examples/civil-law-demo/`

仓库内置一套完整的《民法总则与合同编》端到端示范样例：
- **输入资料 (`examples/civil-law-demo/input/`)**：含 8 讲真实 `.pptx`（带讲师备注与标红立场）、`.docx` 教材节选（含对比表与脚注）及 2023–2025 三年期末真题。
- **生成产物 (`examples/civil-law-demo/output/`)**：
  - [`01_review_handbook.md`](./examples/civil-law-demo/output/01_review_handbook.md) — 含「表见代理本人可归责性」「第597条无权处分合同有效」立场预警与 Mermaid 全局思维导图。
  - [`02_exam_prediction.md`](./examples/civil-law-demo/output/02_exam_prediction.md) — 含近3年命题规律、三维押题榜、7道全真模拟踩分点答案与3天冲刺路线。
  - [`03_review_dashboard.html`](./examples/civil-law-demo/output/03_review_dashboard.html) — 可直接用浏览器打开体验的离线交互看板。

---

## 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
```

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
