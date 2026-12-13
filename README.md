# 法学期末复习与押题预测 Skill (`law-exam-review` v2.1)

[![CI Verification](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/ZHOUqiyue666/law-exam-review-skill/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v2.1.0-b8323e)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/tag/v2.1.0)
[![Live Demos](https://img.shields.io/badge/GitHub%20Pages-在线体验-162c4d)](https://zhouqiyue666.github.io/law-exam-review-skill/)

专为**中国高校法学本科及法硕期末考试**设计的开源 AI Agent Skill。把杂乱的**老师 PPT 课件、PDF/Word 教材讲义、课堂笔记、往年真题（含扫描件与照片）**交给 AI，自动完成多源解析与法条/真题信号统计、对齐任课老师学术立场，端到端产出三件高含金量期末复习装备：

> **在线零等待体验**：[**打开 GitHub Pages 演示门户**](https://zhouqiyue666.github.io/law-exam-review-skill/) ｜ [《民法总则与合同编》交互看板](https://zhouqiyue666.github.io/law-exam-review-skill/demo-civil.html) ｜ [《刑法总论》交互看板（徽墨横线版）](https://zhouqiyue666.github.io/law-exam-review-skill/demo-criminal.html) ｜ [下载 WorkBuddy / TRAE 安装包 (`law-exam-review.zip`)](https://github.com/ZHOUqiyue666/law-exam-review-skill/releases/latest/download/law-exam-review.zip)

1. **结构化复习手册 (`01_review_handbook.md`)**：含 `★★★/★★/★` 分级考点、核心法条白名单、**任课老师立场 vs 教材通说冲突预警表**、易混概念对比表、背诵口诀与开箱可渲染的 **Mermaid 全局思维导图**。
2. **考试题型预测与押题库 (`02_exam_prediction.md`)**：基于「PPT 密度 40% + 真题高频与隔年轮动 40% + 教材法条核心度 20%」三维加权模型预测题型分布与押题热力榜，生成覆盖名词解释、简答、论述、案例分析的全真预测题、**逐条踩分点参考答案**与 3 天冲刺路线。
3. **离线交互式 HTML 复习看板 v2.1 (`03_review_dashboard.html`)**：**零外部 CDN 依赖**、单文件双击即可打开的响应式学习工作台，集成 **「外观工坊 v2.1（10 套主题 × 10 种纸张质感 × 0–35% 护眼暖光 × WCAG 对比度守护 × 考试倒计时与就绪度圆环）」**、**`Ctrl+K` 全站速查与核心法条白名单**、**脑图拖拽/适应画布/掌握标记与个人笔记**、**3D 闪卡专注背诵与手机端手势切题**、**限时模考框架模板与错题复盘单导出** 以及 **零依赖导出中心（Anki CSV / 2× 高清 PNG / SVG / 备份恢复与 A4 浓缩打印）**。

---

## v2.1 实机效果预览（Chromium 桌面端 + 手机端实测截图）

### 1. 【天青汝窑 × 古籍雕版 (`celadon + woodblock`)】外观工坊 v2.1 + 护眼暖光 + 对比度守护
全新 **10 套主题 × 10 种纸张质感**，新增 **0–35% 护眼暖光滤镜**、**WCAG 正文对比度实时检测与一键修正 (`WCAG 15.3:1 ✓`)**、**考试日期倒计时 (`D-30 天`)**、**备考就绪度圆环** 与最多 **5 组本地皮肤方案收藏**：

![外观工坊 v2.1 与天青古籍雕版实拍](docs/screenshots/01-studio-v21-celadon-woodblock.png)

### 2. 【`Ctrl+K` 全站速查 × 核心法条白名单】条文引用频次聚合与一键直达跳转
按下 `Ctrl+K`（或 `/`）随时唤起双模式速查弹窗，在 **「核心法条白名单」** 中自动汇总全课程引用条文，高亮区分 **`资料明确` vs `待核对条文号`**，点击关联标签一键跳转到对应导图节点、闪卡或押题：

![全局速查与核心法条白名单实拍](docs/screenshots/02-quick-search-statutes.png)

### 3. 【深焙书房 × 硫酸描图 (`espresso + vellum`)】3D 闪卡沉浸专注模式
新增 **专注背诵模式**（一键隐去顶部导航与筛选栏，按 `Esc` 退出）及移动端左右滑动切题手势，同时修复「仅复习薄弱项」模式下标记掌握后的队列跳卡问题：

![深焙硫酸描图与专注闪卡实拍](docs/screenshots/03-flashcard-focus-espresso.png)

### 4. 【模考模板 + 踩分点计分 + 错题复盘导出】押题作答与备考就绪联动
在全真草稿区点击 **`＋ 三段论/请求权模板`** 或 **`＋ 四要件模板`** 一键填充结构框架；勾选踩分点自动更新自评得分与右上角备考就绪圆环，并通过 **「导出模考报告」** 生成含未掌握踩分点的 Markdown 复盘清单：

![限时模考模板与自评计分实拍](docs/screenshots/04-mock-exam-template-report.png)

### 5. 【GitHub Pages 交互式演示门户 (`docs/index.html`)】10 主题 × 10 质感 URL 直达预览
门户支持一键切换 **民法总则 / 刑法总论** 预览目标，并直接通过 `?theme=&texture=&font=&warmth=` URL 参数直达任意皮肤组合体验（已通过 `390×844` 手机端无横向溢出实测）：

![GitHub Pages v2.1 交互演示门户](docs/screenshots/05-pages-portal-v21.png)

---

## v2.1 核心升级一览

- **「外观工坊 v2.1」视觉系统与无障碍防护**：
  - **10 套自研零依赖主题**：`classic`（法典鎏金）、`minimal`（清岚极简）、`forest`（书院墨韵）、`rose`（蔷薇手账）、`dark`（暗夜星辰）、`ink`（徽墨宣纸）、`morandi`（莫兰迪雾蓝）、`obsidian`（黑金典藏）、`celadon`（天青汝窑）、`espresso`（深焙书房）。
  - **10 种纯 CSS / 内联 SVG 纸张质感**：`smooth`（丝滑釉面）、`paper`（宣纸书页）、`kraft`（羊皮卷宗）、`ruled`（横线法学本）、`dotgrid`（点阵康奈尔）、`grid`（方格手账）、`linen`（亚麻布纹）、`glass`（琉璃磨砂）、`vellum`（硫酸描图）、`woodblock`（古籍雕版双框边栏）。
  - **护眼与定量备考仪表盘**：`0–35%` 护眼暖光滤镜、`WCAG >= 4.5:1` 正文对比度实时自检与一键修复、考试倒计时 (`D-N` 天)、加权备考就绪圆环（闪卡 50% + 冲刺 30% + 模考 20%）、URL 只读预览参数 (`?theme=&texture=&font=&warmth=`) 与最多 **5 组方案收藏**。
- **高效法学备考闭环 v2.1**：
  - **`Ctrl+K` / `/` 全站检索与核心法条白名单**：毫秒级筛选考点/闪卡/押题，支持键盘 `↑↓` / `Enter` 直跳，并在法条索引视图集中过滤 `[资料明确]` / `[待核对条文号]`。
  - **脑图交互增强**：支持画布鼠标左键拖拽平移、`适应` 一键缩放匹配屏幕、节点关联闪卡全掌握时亮起绿色 `✓` 徽章，以及个人笔记实时本地保存 (`注`)。
  - **闪卡与模考闭环**：闪卡新增**沉浸专注模式**、手机左右滑动手势与 `fcWeakOnly` 标定不跳卡修复；模考草稿区内置**三段论/四要件快捷答题模板**，支持重置自评与导出未勾选踩分点复盘单 (`_mock_exam_report.md`)。
  - **深度文档解析 (`extract_materials.py`)**：PPTX 真实播放顺序 `p:sldIdLst` + 表格 + 批注、DOCX 高亮/标红/下划线/脚注/尾注/批注、中文条文数字归一化与同段裸条文语境推断、可选 LibreOffice 转换 `.doc`/`.ppt`。
  - **零外链导出中心**：UTF-8 BOM Anki CSV、2× 高清 PNG / SVG 思维导图、Markdown 个人提纲、JSON v2/v3 兼容备份恢复及 A4 浓缩考前条打印。

---

## 仓库目录结构

```text
law-exam-review-skill/
├── .github/workflows/
│   ├── ci.yml                                 # 自动化单元测试、Skill 打包与零 CDN 语法校验
│   └── release.yml                            # 推送 v* Tag 自动打包并发布 Release ZIP
├── docs/
│   ├── index.html                             # GitHub Pages 零外链交互式演示门户
│   ├── demo-civil.html                        # 《民法总则与合同编》在线交互体验版
│   ├── demo-criminal.html                     # 《刑法总论》在线交互体验版
│   └── screenshots/                           # 5 张 v2.1 Chromium 实机效果截图
├── packages/
│   └── law-exam-review.zip                    # 开箱即用的干净 ZIP 技能包（WorkBuddy/TRAE 直接导入）
├── scripts/
│   └── package_skill.py                       # 一键打包干净 Skill ZIP 的脚本
├── skills/
│   └── law-exam-review/                       # 独立标准化 Skill 包 (v2.1.0)
│       ├── SKILL.md                           # 主工作流、多平台元数据与法学铁律
│       ├── scripts/
│       │   ├── extract_materials.py           # 多格式资料深度提取与法条/真题信号统计
│       │   └── render_dashboard.py            # review_data.json 校验与离线看板渲染
│       ├── references/
│       │   ├── chinese-law-frameworks.md      # 民/刑/行政/诉讼/法理等部门法教义学框架
│       │   ├── exam-prediction-rubric.md      # 三维押题加权模型与主观题踩分点模板
│       │   └── output-templates.md            # Markdown 输出模板与 JSON Schema v2.1
│       └── templates/
│           └── dashboard-template.html        # 10 主题 × 10 质感 × 速查弹窗 × 专注模式交互模板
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
| **WorkBuddy 开放平台** | 目录结构与 YAML 字段（`display_name` / `description_zh` / `version: 2.1.0` / `author` / `examples_zh`）已按规范配置就绪，可直接上传 `packages/law-exam-review.zip`。 |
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

# 3. 渲染带自定义视觉、护眼暖光、考试倒计时与座右铭的离线交互看板 HTML
python3 skills/law-exam-review/scripts/render_dashboard.py \
  examples/criminal-law-demo/output/review_data.json \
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

当前包含 **14 项全链路测试**（覆盖 PPTX 播放重排与表格批注、DOCX 高亮/彩字/尾注/批注、中文条文数字归并与语境推断、XSS 防注入、全部 **10 主题 × 10 材质** 渲染、`default_warmth` 与 `exam_date` 校验及 CLI、WorkBuddy ZIP 洁净校验、以及民法 & 刑法端到端样例）。

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。
