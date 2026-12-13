---
name: law-exam-review
display_name: 法学期末复习与押题助手
display_name_en: Law School Final Exam Review
description: >-
  中国高校法学期末复习与押题预测助手（Law School Final Exam Review & Prediction）。
  当用户提供法学教材、讲义、老师 PPT、课堂笔记、往年真题或扫描件，要求整理期末复习知识点总结、
  高频考点分级、法条/学说对比、考试题型预测与押题、踩分点参考答案、Mermaid 思维导图或交互式复习闪卡看板时激活本技能。
description_zh: 专为中国高校法学期末备考打造：自动汇总PPT、教材与真题，生成分级考点手册、三维押题踩分点、Mermaid导图与离线交互闪卡看板。
description_en: End-to-end Chinese law school final exam review skill generating tiered handbooks, weighted exam predictions with scoring points, Mermaid mind maps, and offline interactive flashcard dashboards.
version: 2.3.1
author: ZHOUqiyue666
user-invocable: true
examples_zh:
  - "帮我把这门《民法总则》的老师PPT、教材和近3年真题汇总成期末复习手册、押题卷和交互闪卡看板"
  - "分析我上传的《刑法分论》课件和往年试卷，标出老师立场与教材的区别并预测今年大题"
  - "把这些拍下来的板书照片和课堂笔记整理成《行政法》期末思维导图和名词解释/简答背诵卡片"
examples_en:
  - "Summarize my Civil Law slides, textbook excerpt, and past exam papers into a review handbook, predictions, and interactive dashboard"
---

# 法学期末复习与押题预测助手 (`law-exam-review`)

本技能专为中国高校法学本科及法硕期末考试设计。兼容 **腾讯 WorkBuddy / CodeBuddy / 字节跳动 TRAE / 阿里 Qoder / Antigravity / Claude Code / Cursor** 等海内外主流 AI Agent 平台。通过自动解析多源课件与真题资料、对齐任课老师学术立场、应用法教义学体系与三维押题模型，一次性生成可直接背诵、刷题和可视化导图的完整期末复习包。

## 核心资源导航

- 资料提取脚本：[extract_materials.py](./scripts/extract_materials.py)
- 看板渲染脚本：[render_dashboard.py](./scripts/render_dashboard.py)
- 交互看板模板：[dashboard-template.html](./templates/dashboard-template.html)
- 部门法教义学框架与防幻觉规范：[chinese-law-frameworks.md](./references/chinese-law-frameworks.md)
- 三维押题模型与踩分点标准：[exam-prediction-rubric.md](./references/exam-prediction-rubric.md)
- 输出文件模板与 JSON Schema：[output-templates.md](./references/output-templates.md)

---

## 铁律原则（生成任何内容前必守）

1. **任课老师立场优先（Instructor-First Rule）**：期末考试由任课老师出题与阅卷。凡老师 PPT 课件、演讲者备注或课堂笔记中明确采纳的学说（例如刑法四要件 vs 三阶层、无权处分效力模式、表见代理是否要求本人可归责性等）与统编教材、法考通说存在分歧时，**必须单独列出「立场冲突预警」**，并将**老师立场确立为考场首选答题口径**，教材/通说作为补充参照。
2. **法条零幻觉防线（Anti-Hallucination Rule）**：
   - 上传资料（PPT、教材、笔记、真题）中明确出现的法条号，引用时标注 `[资料明确]`。
   - 若基于法学常识补充关联法条但当前上传资料原文未出现该条文号，**禁止编造具体数字条文号**；必须标注 `[待核对条文号]` 或仅引用制度名称（如“《民法典》关于情势变更的规定”）。
   - 渲染时支持通过 `--corpus <extracted_corpus.json> [--vision-notes <vision_notes.md>] --strict-legal` 自动进行**法条来源交叉核验 + 已废止旧法拦截**。
3. **跨载体无损读取**：扫描版 PDF 与真题/板书图片不得跳过，必须经视觉模型转录后再并入考点统计与预测。

---

## 法律合规、版权与安全护栏（v2.3+ 硬防线）

- **非法律意见声明**：本技能产出内容**仅供个人法学课程期末备考学习**，不构成正式法律意见、司法裁判依据或律师执业咨询；正式法律实务请以全国人大「国家法律法规数据库」现行有效文本为准。
- **版权与学习边界**：用户上传的老师课件、教材与校内真题受著作权与教学纪律保护，生成产物**仅限个人自用复习**，不得公开转售或擅自对外传播商业盈利。
- **学术诚信与严禁考场作弊**：明确**拒绝实时辅助闭卷考场答题、远程替考或任何违背考场纪律的请求**；所有预测押题均基于公开学术重点分布，仅用于考前知识盲区排查。
- **全链路文档安全与隐私保护**：
  - `extract_materials.py` 内置 **ZIP 炸弹限额**（单 XML ≤ 10MB / 总解压 ≤ 100MB / ≤ 4000 条目）与 **`DOCTYPE`/`ENTITY` XXE 拒绝机制**；
  - 自动扫描身份证号、手机号、邮箱与学号/考号，传 `--redact-pii` 可在提取阶段直接脱敏；
  - `render_dashboard.py` 输出看板默认写入强制学术免责声明，并注入严格 **`Content-Security-Policy`（禁止外连、仅允许内联交互与本地 PNG/SVG 导出）**，全部笔记与刷题记录均仅存本地 `localStorage`；脚本已统一 UTF-8 标准输出保护，兼容 Windows 中文终端。

---

## 多平台运行前提、格式适配与无 Python 降级模式

- **标准完整模式（生成单文件交互看板必备）**：生成内置 270 KB 交互前端的完整 `03_review_dashboard.html` **需要具备本地终端与 Python 3.9+ 运行环境的客户端**（如 Antigravity、腾讯 WorkBuddy 本地工作台、腾讯云 CodeBuddy、字节跳动 TRAE、Claude Code、Cursor 等），按下方流水线运行 `./scripts/extract_materials.py` 与 `./scripts/render_dashboard.py`。
- **格式读取前提与避坑提示**：
  - `.pptx`、`.docx`、`.md`、`.txt` 均通过 Python 标准库**开箱即用零依赖提取**；
  - 大体量文字版 `.pdf` 建议本机预装 `pypdf`（`pip install pypdf`）或 `pdftotext`，可避免退回多模态逐页读图导致耗时或上下文受限；
  - 老式二进制 `.ppt` / `.doc` 若未安装 LibreOffice (`soffice`)，请先在 Office / WPS 中「另存为 `.pptx` / `.docx`」后再导入。
- **无终端 / 纯网页对话降级模式**：由于 `./templates/dashboard-template.html` 体积约 270 KB，纯网页对话环境通常无法在单轮回复内无损输出完整 HTML 文件。若当前宿主没有终端或 Python 执行权限：
  1. 直接使用宿主内置文档读取与视觉能力解析上传资料；
  2. 严格按 `./references/*.md` 规范交付 `01_review_handbook.md`（含 Mermaid 全局导图）、`02_exam_prediction.md`（含踩分点答案）以及完整结构化的 `review_data.json`；
  3. 明确告知用户在本地安装 Python 3.9+ 后，执行一行 `python3 <skill_dir>/scripts/render_dashboard.py review_data.json --out 03_review_dashboard.html` 即可一键生成完整交互看板。

---

## 六步端到端执行流水线

### 第 1 步：资料盘点与考情确认
1. 盘点用户提供的输入目录或文件列表（如 `slides/`、`textbooks/`、`past_exams/`、`notes/` 或混放目录）。
2. 明确课程名称（如《民法总则与合同编》《刑法分论》《行政法与行政诉讼法》）、考试范围（章/编）与闭卷/开卷形式。
3. 若用户未明确试卷题型分值，先向后看真题提取结果自动推断（中国高校法学常见组合：名词解释、简答题、论述题、案例分析题，部分含单选/多选/辨析）。

### 第 2 步：多源资料提取与视觉补全
1. 运行零依赖提取脚本汇总文本、安全与隐私扫描（若含师生敏感信息建议加 `--redact-pii`）：
   ```bash
   python3 <skill_dir>/scripts/extract_materials.py <inputs> --out <work_dir> [--redact-pii]
   ```
   （可使用 `--slides`、`--textbooks`、`--exams`、`--notes` 显式覆盖角色归类，详见脚本 `--help`。）
2. 阅读生成的 `<work_dir>/corpus_summary.md` 与 `<work_dir>/extracted_corpus.json`，重点检查：
   - PPTX 真实播放顺序（`p:sldIdLst`）、内嵌对比表格、演讲者备注、批注与加粗/主题色/下划线/高亮重点；
   - DOCX 标题层级、Markdown 表格、高亮/彩色/下划线、脚注、尾注与批注；
   - 中文条文数字归一化（如 `第一百七十二条` -> `第172条`）、段落语境裸条文归属推断与真题年份/题型统计。
3. **处理视觉队列 (`vision_queue`) 并保留转录核验稿**：若 `extracted_corpus.json` 的 `vision_queue` 中存在 `needs_vision: true` 的文件（如扫描版 PDF、手写笔记照片、真题图片），使用原生多模态读图工具（如 `view_file` 或客户端内置读图能力）逐页转录题干、板书、红笔批注与引用的法条，**将全部视觉转录结果整理保存为 `<work_dir>/vision_notes.md`**，以便后续并入考点统计并在第 6 步通过 `--vision-notes` 参加严格法条核验。

### 第 3 步：部门法框架映射与立场对齐
1. 读取 [chinese-law-frameworks.md](./references/chinese-law-frameworks.md)，匹配本课程所属部门法的骨架逻辑（如民法请求权基础检索、刑法犯罪论/分则对比、行政法合法性六维度、诉讼法程序救济链）。
2. 对照老师 PPT（含备注与重点标注）、教材与往年真题，完成两项校验：
   - **冲突排查表**：梳理所有「老师 PPT vs 教材/法考通说」分歧点，确定考场优先答案口径。
   - **法条核验表**：建立本课程核心法条白名单，确认哪些条文属于 `[资料明确]`，其余一律标记 `[待核对条文号]`。

### 第 4 步：生成 `01_review_handbook.md`（结构化复习手册）
严格参照 [output-templates.md](./references/output-templates.md) 的模板结构输出 `01_review_handbook.md`：
1. **课程概况与资料覆盖审计**：列明分析的文件、字数、缺漏/已视觉转录项。
2. **任课老师立场 vs 教材通说冲突预警表**（核心高亮区）。
3. **全局知识体系思维导图（Mermaid）**：
   - 使用 `flowchart LR` 或 `flowchart TD`，建议组织为 **3–4 层精细结构**（课程总纲 → 章/编 → 核心考点 → 要件/情形/例外小点）；
   - **语法铁律**：所有含中文括号 `（）`、英文括号 `()`、冒号 `:`、星号 `★`、顿号/斜杠 `/` 的节点文字必须使用双引号包裹，例如 `A1["法律行为效力阶梯（★★★）"]`；严禁在节点标签内写 HTML 标签（如 `<br>`）。
4. **分章分级高频考点精讲**：
   - 按 `★★★ 必背` / `★★ 重点` / `★ 了解` 标注；
   - 每个核心考点包含：概念定义、构成要件/法律特征、关联法条（附来源标签）、历年真题考情、记忆口诀。
5. **跨章节易混概念对比表**（Markdown 表格呈现，如无效 vs 可撤销 vs 效力待定、不可抗力 vs 情势变更、违约金 vs 定金）。

### 第 5 步：生成 `02_exam_prediction.md`（题型预测与押题库）
严格参照 [exam-prediction-rubric.md](./references/exam-prediction-rubric.md) 与 [output-templates.md](./references/output-templates.md) 输出 `02_exam_prediction.md`：
1. **往年真题统计与题型分值预测**：汇总近年题型、分值占比、章节分布与命题偏好（如偏实务案例或偏法理学说辨析）。
2. **三维加权押题热力榜**：按「PPT 密度与强调度（40%）+ 真题高频与隔年轮动（40%）+ 教材与法条核心度（20%）」给出综合分、预测星级与入选理由。
3. **全真模拟预测题与踩分点答案**：
   - 覆盖预测试卷的所有主要题型（名词解释、简答题、论述题、案例分析题等）；
   - 每道题给出**逐条拆分的踩分点（如 `【踩分点1：2分】`）**、完整参考答案与常见失分避坑提示；
   - 案例分析题必须遵循：**结论先行 -> 法律依据/学理大前提 -> 结合案情小前提逐要件涵摄 -> 法律效果总结**。
4. **考前冲刺时间表**（如考前 3 天分层背诵与刷题计划）。

### 第 6 步：生成 `review_data.json` 并渲染 `03_review_dashboard.html`
1. 依据 [output-templates.md](./references/output-templates.md) 的 JSON Schema 生成 `review_data.json`，确保覆盖：
   - **至少 4 层细颗粒度 `mindmap` 树**（课程根节点 → 章/编 → 核心考点 → **细分要件/期限/例外子分支 `children`**，必要时延展第 5 层），并为关键节点配备精炼的 `subpoints` 小点数组、摘要、法条、老师立场提醒、真题年份与口诀，确保思维导图可直接背诵；
   - 高质量 `flashcards` 记忆闪卡（覆盖名词解释、要件简答、易混对比、案例核心结论）；
   - `predictions` 押题自测题（与 `02_exam_prediction.md` 保持一致）；
   - `conflicts` 立场冲突卡片与 `sprint_plan` 冲刺清单。
2. 校验并渲染离线交互看板（支持 `--theme`、`--texture`、`--palette`、`--font`、`--radius`、`--font-size`、`--density`、`--warmth`、`--exam-date` 与 `--motto`；若存在视觉转录文件请传入 `--vision-notes <work_dir>/vision_notes.md` 避免图片中的合法法条被误拦；**校验时须检查输出中的 `mindmap_quality.quality_warnings`，若为空列表方可进入最终渲染，否则请先把导图细化至 ≥4 层并补齐 `subpoints`**）：
   ```bash
   python3 <skill_dir>/scripts/render_dashboard.py <work_dir>/review_data.json --validate-only --corpus <work_dir>/extracted_corpus.json [--vision-notes <work_dir>/vision_notes.md] --strict-legal
   python3 <skill_dir>/scripts/render_dashboard.py <work_dir>/review_data.json --corpus <work_dir>/extracted_corpus.json [--vision-notes <work_dir>/vision_notes.md] --strict-legal --theme classic --texture paper --out <out_dir>/03_review_dashboard.html
   ```

---

## 交付前自检清单

在向用户交付产物前，确认以下事项全部通过：
- [ ] 所有视觉队列中的扫描件/图片均已读取写入 `<work_dir>/vision_notes.md` 并融入笔记、押题与 `--vision-notes` 核验；
- [ ] `01_review_handbook.md` 中的 Mermaid 代码块节点全部使用双引号包裹特殊字符，无 HTML 标签；
- [ ] 凡存在「老师 PPT vs 教材」分歧的知识点，均已在手册、押题答案和看板中保持**老师立场优先**；
- [ ] 所有法条引用均有 `[资料明确]` 或 `[待核对条文号]` 标识，已废止旧法仅在历史对照上下文出现，无无依据编造条文号；
- [ ] 若原资料含敏感个人隐私且需向外分享，已运行 `--redact-pii` 脱敏；
- [ ] `render_dashboard.py --validate-only --corpus ... --strict-legal` 返回 `legal_audit.status == "pass"` 且 `mindmap_quality.quality_warnings == []`，`03_review_dashboard.html` 成功生成且具备严格 `Content-Security-Policy` 元标签与零外部 CDN 依赖。
