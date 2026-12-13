# 法学期末复习与押题预测 Skill (`law-exam-review` v2.3)

[![CI Verification](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v2.3.1-b8323e)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/tag/v2.3.1)
[![Live Demos](https://img.shields.io/badge/GitHub%20Pages-在线体验-162c4d)](https://zhouqiyue666.github.io/law-exam-review-skill/)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 AI，自动完成多源解析与法条/真题信号统计、对齐任课老师学术立场，内置**六重法律合规与本地安全护盾**，端到端产出三件高含金量期末复习装备：

> **在线零等待体验**：[**打开 GitHub Pages 演示门户**](https://zhouqiyue666.github.io/law-exam-review-skill/) ｜ [《民法总则与合同编》交互看板](https://zhouqiyue666.github.io/law-exam-review-skill/demo-civil.html) ｜ [《刑法总论》交互看板（徽墨横线版）](https://zhouqiyue666.github.io/law-exam-review-skill/demo-criminal.html) ｜ [下载 WorkBuddy / TRAE 安装包 (`law-exam-review.zip`)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/latest/download/law-exam-review.zip)

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀与开箱可渲染的 **3–4 层细化 Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题、**逐条踩分点参考答案**与 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 v2.3 (`03_review_dashboard.html`)**：**严格 CSP 策略 · 零外部 CDN 依赖**、单文件双击即可打开的响应式学习工作台，集成 **「六重法律与安全护盾（法条原文交叉硬核验 + 已废止旧法警示 + 学术免责护栏）」**、**「4–5 层细化思维导图 + 节点内联小点」**、**「外观工坊（10 套主题 × 10 种纸张质感 × 0–35% 护眼暖光 × WCAG 对比度守护）」**、**`Ctrl+K` 全站速查与核心法条白名单**、**3D 闪卡专注背诵** 及 **全真模考与复盘单导出**。

---

## v2.3 实机效果预览（Chromium 桌面端 + 手机端实测截图）

### 1. 【4–5 层细化导图 × 节点内联小点 (`celadon + woodblock`)】分级展开 + 2D 平移 + 详情栏同步拆解
支持 **4–5 层细分知识架构** 与每张卡片内的 **内联细点 (`subpoints`)**，配合顶部 **`只看章节 / 考点骨架 / 展开细点`** 三级控制与 **`显示小点`** 勾选开关，双击节点卡片同步联动下方「细分要点拆解」与法条核验：

![4-5层细化思维导图与节点内联小点实拍](docs/screenshots/01-mindmap-v22-detailed-subpoints.png)

### 2. 【刑法总论大纲精读 (`ink + ruled`)】树状细点列表 × 四要件联动详情栏
切换 **「大纲精读」** 模式可在树状分支下同步展开虚线 **小点列表**，点击任意细点节点右侧实时对照「细分要点拆解」、`[资料明确]` 法条、关联闪卡与押题跳转标签：

![刑法总论大纲精读树状细点实拍](docs/screenshots/02-outline-subpoints-criminal.png)

### 3. 【`Ctrl+K` 全站速查 × 核心法条白名单】条文引用频次聚合与一键直达跳转
按下 `Ctrl+K`（或 `/`）随时唤起双模式速查弹窗，支持直接检索 **细点内部条款/关键词**，并在 **「核心法条白名单」** 中自动汇总全课程引用条文，高亮区分 **`资料明确` vs `待核对条文号` vs `已废止旧法提醒`**：

![全局速查与核心法条白名单实拍](docs/screenshots/02-quick-search-statutes.png)

### 4. 【深焙书房 × 硫酸描图 (`espresso + vellum`)】3D 闪卡沉浸专注模式
新增 **专注背诵模式**（一键隐去顶部导航与筛选栏，按 `Esc` 退出）及移动端左右滑动切题手势，同时修复「仅复习薄弱项」模式下标记掌握后的队列跳卡问题：

![深焙硫酸描图与专注闪卡实拍](docs/screenshots/03-flashcard-focus-espresso.png)

### 5. 【模考模板 + 踩分点计分 + 错题复盘导出】押题作答与备考就绪联动
在全真草稿区点击 **`＋ 三段论/请求权模板`** 或 **`＋ 四要件模板`** 一键填充结构框架；勾选踩分点自动更新自评得分与右上角备考就绪圆环，并通过 **「导出模考报告」** 生成含未掌握踩分点的 Markdown 复盘清单：

![限时模考模板与自评计分实拍](docs/screenshots/04-mock-exam-template-report.png)

---

## v2.3 核心升级一览

- **v2.3.1 稳定性与跨平台复现增强**：
  1. **Windows 中文终端 UTF-8 安全输出**：统一对 `stdout`/`stderr` 做 `utf-8` (`errors="replace"`) 重配置并使用跨终端安全告警前缀，消除默认 GBK 控制台编码报错。
  2. **`--vision-notes` 视觉转录法条并入核验**：支持把图片/扫描件的视觉转录文本并入 `--corpus --strict-legal` 交叉比对，避免图片中出现的真实法条被误拦截，并在未传入时主动提示。
  3. **导图深度与小点丰度提示 (`mindmap_quality`)**：`--validate-only` 新增导图层级、节点数与 `subpoints` 统计与 `[TIP]` 提醒，引导弱模型扩写完整 4–5 层细化导图。
- **六重法律合规与安全护盾 (v2.3.0)**：
  1. **法条原文交叉硬核验 (`--corpus --strict-legal`)**：强制检查所有 `statutes` 是否标注 `[资料明确]` / `[待核对条文号]`，并与原资料提取语料 `extracted_corpus.json` 交叉比对（含中文数字与连续/顿号条文归并），拦截凭空编造的虚假条文号。
  2. **已废止旧法自动预警**：内置《合同法》《物权法》《侵权责任法》《婚姻法》《继承法》《担保法》《收养法》《民法总则》《民法通则》《治安管理处罚条例》等已废止法律拦截清单（仅放行带 `原《` / `旧法` / `历史对比` 等语境的对比条目），同步在 `Ctrl+K` 法条白名单标红提示 `已废止旧法提醒`。
  3. **强制学术免责、版权与反作弊护栏**：缺省自动写入标准免责声明（仅供个人期末复习，不构成正式法律意见、请以国家法律法规数据库现行文本为准）；在 [`SKILL.md`](./skills/law-exam-review/SKILL.md) 与看板页脚明确课件版权边界与严禁闭卷考场作弊原则。
  4. **ZIP 炸弹 & XML 实体注入 (XXE) 防护**：[`extract_materials.py`](./skills/law-exam-review/scripts/extract_materials.py) 强制限制单 XML 解压 ≤ 10MB、整包解压 ≤ 100MB / 4000 条目，拒绝含 `<!DOCTYPE` / `<!ENTITY` 的恶意文档。
  5. **严格 `Content-Security-Policy` 浏览器内核防外连**：离线看板与展示页均内置 `default-src 'none'` 严格 CSP 元标签，从内核层面阻断网络请求与脚本外泄。
  6. **个人隐私自动扫描与一键脱敏 (`--redact-pii`)**：提取阶段自动统计身份证号、手机号、个人邮箱与学号/考号命中并在 `corpus_summary.md` 警示；开启 `--redact-pii` 自动替换为脱敏占位符，防止分享复习资料泄露隐私。
- **4–5 层多层级导图与「小点」拆解体系 (v2.2)**：
  - 支持 `depth-0..depth-4+` 多层视觉梯级与节点内联 `subpoints: string[]` 细分要点列表，配备 `显示小点`、`只看章节 / 考点骨架 / 展开细点` 三级掌控、2D 拖拽平移 (`max-height: 68vh; overflow: auto`) 及含细点矢量 **SVG / 2× PNG / Markdown** 导出。
- **「外观工坊」视觉系统与无障碍防护 (v2.1)**：
  - **10 套主题**（`classic` / `minimal` / `forest` / `rose` / `dark` / `ink` / `morandi` / `obsidian` / `celadon` / `espresso`）× **10 种纸张质感**（`smooth` / `paper` / `kraft` / `ruled` / `dotgrid` / `grid` / `linen` / `glass` / `vellum` / `woodblock`）+ `0–35%` 护眼暖光滤镜 + `WCAG >= 4.5:1` 对比度自检修正 + 考试倒计时 & 就绪度圆环。

---

## 仓库目录结构

```text
law-exam-review-skill/
├── .github/workflows/
│   ├── ci.yml                                 # 自动化单元测试、Skill 打包与零 CDN 语法校验
│   └── release.yml                            # 推送 v* Tag 自动打包并发布 Release ZIP
├── docs/
│   ├── index.html                             # GitHub Pages 严格 CSP 零外链交互式演示门户
│   ├── demo-civil.html                        # 《民法总则与合同编》在线交互体验版 (69节点 · 5层细化)
│   ├── demo-criminal.html                     # 《刑法总论》在线交互体验版 (47节点 · 4层细化)
│   └── screenshots/                           # Chromium 无头实机效果截图
├── packages/
│   └── law-exam-review.zip                    # 开箱即用的干净 ZIP 技能包（WorkBuddy/TRAE 直接导入）
├── scripts/
│   └── package_skill.py                       # 一键打包干净 Skill ZIP 的脚本
├── skills/
│   └── law-exam-review/                       # 独立标准化 Skill 包 (v2.3.1)
│       ├── SKILL.md                           # 主工作流、六重安全护栏与法学铁律
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料安全提取（ZIP/XXE 防护 & PII 脱敏）
│       │   └── render_dashboard.py            # review_data.json 校验、法条交叉审查与严格 CSP 渲染
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema v2.2+
│       └── templates/
│           └── dashboard-template.html        # 严格 CSP × 4-5级导图 × 10主题×10质感交互模板
├── examples/
│   ├── civil-law-demo/                        # 《民法总则与合同编》端到端示范样例 (69节点 · 5层)
│   └── criminal-law-demo/                     # 《刑法总论（四要件 vs 三阶层）》端到端示范样例 (47节点 · 4层)
└── tests/
    └── test_scripts.py                        # 19 项自动化单元测试与端到端安全/合规校验
```

---

## 多平台安装指南（国内 + 国际主流 AI Agent 全兼容）

| 平台 / 客户端 | 推荐安装方式 |
| :--- | :--- |
| **腾讯 WorkBuddy 客户端** | ① 在 Releases 下载 [`law-exam-review.zip`](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/latest/download/law-exam-review.zip)（或使用仓库 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)），在客户端左侧「**技能 → 添加技能 → 上传技能**」拖拽导入；<br>② 或将 `skills/law-exam-review/` 复制到 `~/.workbuddy/skills/law-exam-review/`（Windows：`%USERPROFILE%\.workbuddy\skills\law-exam-review\`）。 |
| **WorkBuddy 开放平台** | 目录结构与 YAML 字段（`display_name` / `description_zh` / `version: 2.3.1` / `author` / `examples_zh`）已按规范配置就绪，可直接上传 `packages/law-exam-review.zip`。 |
| **腾讯云 CodeBuddy IDE / CLI** | 将 `skills/law-exam-review/` 复制到全局目录 `~/.codebuddy/skills/law-exam-review/` 或当前项目 `.codebuddy/skills/law-exam-review/`。 |
| **字节跳动 TRAE / TraeWork** | ① 在「**设置 → 技能与命令**」上传 [`packages/law-exam-review.zip`](./packages/law-exam-review.zip)；<br>② 或复制到项目 `.trae/skills/law-exam-review/` / 全局 `~/.trae-cn/skills/law-exam-review/`，亦可启用 `.agents/skills/` 自动发现。 |
| **阿里 Qoder / 通用 Agent Skills** | 将 `skills/law-exam-review/` 复制到项目 `.agents/skills/law-exam-review/` 目录即可自动加载。 |
| **Antigravity / Claude Code / Cursor / Codex** | ```bash<br>npx skills add ZHOUqiyue666/law-exam-review-skill<br># 或复制到本地：<br>mkdir -p .agents/skills && cp -r skills/law-exam-review .agents/skills/law-exam-review<br># Claude Code 全局：<br>mkdir -p ~/.claude/skills && cp -r skills/law-exam-review ~/.claude/skills/law-exam-review<br>``` |

> **运行前提与格式避坑指南**：
> 1. **终端 + Python 3.9+**：生成完整的 270 KB 单文件 `03_review_dashboard.html` 需要客户端具备本地终端与 Python 3.9+；若使用纯网页无终端对话环境，Agent 会交付手册、押题与 `review_data.json`，你在本地执行一行 `render_dashboard.py` 即可渲染。
> 2. **PDF 与旧格式文件**：`.pptx`/`.docx`/`.md`/`.txt` 开箱即用零依赖；超长文字版 `.pdf` 建议本机运行 `pip install pypdf`（或装 `pdftotext`）提速；老式 `.ppt`/`.doc` 请先在 Office/WPS 中另存为 `.pptx`/`.docx`。
> 3. **图片/扫描件法条核验**：配合 `--vision-notes vision_notes.md` 可将视觉转录法条并入 `--strict-legal` 核验。

---

## CLI 独立运行示例

```bash
# 1. 批量提取多源资料并开启 PII 隐私自动脱敏（内置 ZIP 炸弹与 XXE 防护）
python3 skills/law-exam-review/scripts/extract_materials.py \
  examples/criminal-law-demo/input \
  --redact-pii \
  --out ./work

# 2. 校验 review_data.json 并对照原始语料执行严格法律合规审查（含可选视觉转录稿）
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/criminal-law-demo/output/review_data.json \
  --corpus ./work/extracted_corpus.json \
  [--vision-notes ./work/vision_notes.md] \
  --strict-legal \
  --validate-only

# 3. 渲染带严格 CSP、自选配色纹理、护眼暖光与倒计时的离线看板
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/criminal-law-demo/output/review_data.json \
  --corpus ./work/extracted_corpus.json \
  --strict-legal \
  --theme celadon \
  --texture woodblock \
  --warmth 10 \
  --exam-date 2027-01-15 \
  --motto "刑法总论 · 严格按四要件冲刺95+" \
  --out ./03_review_dashboard.html

# 4. 重新打包 WorkBuddy / TRAE 干净 ZIP 分发包
python3 scripts/package_skill.py
```

---

## 双部门法端到端演示样例

1. **《民法总则与合同编》(`examples/civil-law-demo/`)**
   - 突出「表见代理本人可归责性（诱因说）」「无权处分合同有效」立场对比，内置 **69 节点 · 5 层细化导图含小点**、12 张 3D 闪卡、7 道主观题与踩分点答案，全量通过 `--corpus --strict-legal` 法条交叉核验。
   - 输出目录：[`01_review_handbook.md`](./examples/civil-law-demo/output/01_review_handbook.md) ｜ [`02_exam_prediction.md`](./examples/civil-law-demo/output/02_exam_prediction.md) ｜ [`03_review_dashboard.html`](./examples/civil-law-demo/output/03_review_dashboard.html)
2. **《刑法总论》(`examples/criminal-law-demo/`)**
   - 突出 **「四要件耦合体系（老师首选） vs 三阶层递进体系（教材参照）」**、**「打击错误：法定符合说 vs 具体符合说」** 与 **「偶然防卫：防卫意识不要说」** 三大典型学说分歧，内置 **47 节点 · 4 层细化导图含小点**（69 条引用 100% 语料匹配验证）。
   - 输出目录：[`01_review_handbook.md`](./examples/criminal-law-demo/output/01_review_handbook.md) ｜ [`02_exam_prediction.md`](./examples/criminal-law-demo/output/02_exam_prediction.md) ｜ [`03_review_dashboard.html`](./examples/criminal-law-demo/output/03_review_dashboard.html)

---

## 运行自动化测试

```bash
python3 -m unittest discover -s tests -v
```

当前包含 **19 项全链路测试**（覆盖 PPTX 播放重排与表格批注、DOCX 高亮/彩字/尾注/批注、中文条文数字归并与语境推断、ZIP 炸弹/XXE 防注入、PII 隐私扫描与脱敏、法条原文交叉核验/`--vision-notes` 扫描件并入核验/废止旧法拦截/默认免责与严格 CSP 注入、Windows GBK 安全输出与导图丰度提示 `mindmap_quality`、XSS 防注入、4–5 层导图 `subpoints`、全部 **10 主题 × 10 材质** 渲染、WorkBuddy ZIP 洁净校验以及民法/刑法严格合规端到端样例）。

---

## 开源协议与免责说明

本项目基于 [MIT License](./LICENSE) 开源。所生成的复习材料与押题仅限个人法学课程学习参考，不构成正式法律意见或司法裁判依据；请尊重老师教学课件著作权，严禁用于任何考试作弊或未经授权商业转售。
