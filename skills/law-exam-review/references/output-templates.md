# 输出模板、Mermaid 规范与 Dashboard JSON Schema

本文件定义了 `law-exam-review` Skill 产出的三类最终成果的标准结构与校验规范。

---

## 一、`01_review_handbook.md` 标准结构

```markdown
# 《<课程名称>》期末复习手册

> 适用范围：<考试范围与闭/开卷说明> | 资料来源：<PPT/教材/真题/笔记统计>

## 一、资料覆盖与考情总览
- 资料盘点表格（文件名、角色、页数/字数、法条提取数、备注/视觉转录说明）

## 二、任课老师立场 vs 教材/通说冲突预警（考场必看）
| 争议主题 | 任课老师 PPT 立场（考场首选） | 教材/法考通说立场 | 考场稳妥作答建议 |
| :--- | :--- | :--- | :--- |

## 三、全局知识体系思维导图
（附安全语法 Mermaid `flowchart LR` 或 `flowchart TD` 代码块）

## 四、核心法条速查白名单
- 区分 `[资料明确]` 与 `[待核对条文号]`。

## 五、分章分级高频考点精讲
### 第 X 章 <章节名>
#### 1. <考点名称> `★★★ 必背`
- **核心概念**：...
- **构成要件 / 核心规则**：...
- **规范依据**：... `[资料明确]`
- **真题与老师提醒**：...
- **记忆口诀**：...

## 六、跨章节易混概念对比表
| 对比维度 | 概念 A | 概念 B |
| :--- | :--- | :--- |
```

### Mermaid 思维导图语法安全检查清单
1. **仅使用 `flowchart LR` 或 `flowchart TD`**（兼容性最好，GitHub / Typora / Obsidian / Antigravity 均可原生渲染）。
2. **所有节点文本强制加双引号**：凡包含中文括号 `（）`、英文括号 `()`、冒号 `:`、星号 `★`、顿号/斜杠 `/` 的标签，必须写成 `nodeId["节点名称（★★★）"]`，严禁裸写 `nodeId[节点名称（★★★）]`。
3. **禁止在 Mermaid 标签内写 HTML 标签**（如 `<br>`、`<b>`），如需换行请用简短标题或拆分节点。
4. **节点 ID 使用纯 ASCII 字母数字下划线**（如 `C1`, `C1_1`, `K_effect`）。

---

## 二、`02_exam_prediction.md` 标准结构

```markdown
# 《<课程名称>》期末考试题型预测与押题库

## 一、往年真题分布与命题规律分析
- 题型与分值分布表（历年真题对照 + 本次预测分值）
- 高频常青考点与隔年轮动规律总结

## 二、三维加权押题热力榜
| 排名 | 预测考点 | PPT信号(40%) | 真题轮动(40%) | 教材核心(20%) | 综合分 | 预测星级 | 建议题型 | 入选依据 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

## 三、分题型全真模拟押题与踩分点答案
### （一）名词解释预测（建议 4–5 分/题）
### （二）简答题预测（建议 8–10 分/题）
### （三）论述题预测（建议 15–20 分/题）
### （四）案例分析题预测（建议 12–18 分/题，含三段论踩分点）

## 四、考前冲刺复习路线（3 天分层方案）
```

---

## 三、`review_data.json` Schema 与示例

`render_dashboard.py` 会严格校验以下字段结构（任意必填字段缺失或类型错误会返回明确报错信息）：

### 字段约束表
- `meta` (object, **required**):
  - `course_name` (string, **required**, non-empty)
  - `semester` (string, optional)
  - `exam_format` (string, optional, e.g. `"闭卷笔试 · 120分钟"`)
  - `sources_summary` (array of strings, optional)
  - `disclaimer` (string, optional)
  - `default_theme` (string, optional, `"classic"` | `"minimal"` | `"forest"` | `"rose"` | `"dark"` | `"ink"` | `"morandi"` | `"obsidian"` | `"celadon"` | `"espresso"`)
  - `default_texture` (string, optional, `"smooth"` | `"paper"` | `"kraft"` | `"ruled"` | `"dotgrid"` | `"grid"` | `"linen"` | `"glass"` | `"vellum"` | `"woodblock"`)
  - `default_font` (string, optional, `"serif"` | `"sans"` | `"rounded"`)
  - `default_radius` (string, optional, `"sharp"` | `"balanced"` | `"soft"`)
  - `default_font_size` (string, optional, `"sm"` | `"md"` | `"lg"`)
  - `default_density` (string, optional, `"compact"` | `"balanced"` | `"spacious"`)
  - `default_warmth` (integer, optional, 0–35，护眼暖光滤镜强度百分比)
  - `exam_date` (string, optional, `YYYY-MM-DD`，期末考试倒计时目标日期)
  - `study_motto` (string, optional, 个人考前座右铭，最多 80 字)
  - `custom_colors` (object, optional, 允许键 `bg`/`surface`/`primary`/`accent`/`text`/`b0`/`b1`/`b2`/`b3`，值为 `#RRGGBB` 十六进制色值)
- `stats` (object, **required**):
  - `question_types` (array of objects, **required**, non-empty):
    - `type` (string, **required**, e.g. `"案例分析"`)
    - `count` (number/string, optional)
    - `weight_pct` (number, **required**, 0–100)
    - `points_each` (number/string, optional)
  - `priority_counts` (object, optional — 若省略，渲染脚本将按 `mindmap` 节点自动统计 `high`/`medium`/`low`)
- `mindmap` (object, **required**, 递归树节点，支持 4–5 层细化结构):
  - `id` (string, **required**, 全树唯一)
  - `title` (string, **required**)
  - `priority` (string, **required**, 枚举值仅限 `"high"` | `"medium"` | `"low"`)
  - `summary` (string, optional)
  - `subpoints` (array of strings, optional — 节点内细化背诵小点列表，建议每条 1 句核心要件/数字期限/例外规则)
  - `statutes` (array of strings, optional, 含 `[资料明确]` / `[待核对条文号]` 标识)
  - `instructor_note` (string, optional, 老师立场提示)
  - `exam_history` (string, optional, 如 `"2023简答 / 2025案例"`)
  - `mnemonic` (string, optional, 记忆口诀)
  - `question_types` (array of strings, optional)
  - `children` (array of child mindmap nodes, optional)
- `flashcards` (array of objects, **required**, non-empty):
  - `id` (string, **required**, unique)
  - `chapter` (string, **required**)
  - `question_type` (string, **required**)
  - `priority` (`"high"` | `"medium"` | `"low"`, **required**)
  - `front` (string, **required**, 正面问题/考点)
  - `back_points` (array of strings, **required**, non-empty, 背面踩分点清单)
  - `statutes` (array of strings, optional)
  - `pitfall` (string, optional, 避坑提示/老师立场提醒)
- `predictions` (array of objects, **required**, non-empty):
  - `id` (string, **required**, unique)
  - `question_type` (string, **required**)
  - `title` (string, **required**)
  - `priority` (`"high"` | `"medium"` | `"low"`, **required**)
  - `probability` (number, optional, 0–100)
  - `score_hint` (string, optional, e.g. `"15分"`)
  - `rationale` (string, **required**, 押题依据)
  - `question` (string, **required**, 模拟题干)
  - `scoring_points` (array of strings, **required**, non-empty, 逐条踩分点)
  - `model_answer` (string, **required**, 参考答案全文)
  - `statutes` (array of strings, optional)
- `conflicts` (array of objects, optional):
  - `topic` (string, **required**)
  - `instructor_view` (string, **required**)
  - `textbook_view` (string, **required**)
  - `exam_advice` (string, **required**)
- `sprint_plan` (array of objects, optional):
  - `day` (string, **required**, e.g. `"Day 1（考前第3天）"`)
  - `focus` (string, **required**)
  - `tasks` (array of strings, **required**)

### 最小合法 JSON 结构示例

```json
{
  "meta": {
    "course_name": "民法总则与合同编",
    "semester": "2026年秋季学期期末",
    "exam_format": "闭卷笔试 · 120分钟",
    "sources_summary": ["老师课件PPT(8讲)", "教材节选(DOCX)", "2023-2025期末真题"],
    "disclaimer": "标注[待核对条文号]的内容请以现行《民法典》正式条文核对为准。"
  },
  "stats": {
    "question_types": [
      {"type": "名词解释", "count": 5, "points_each": 4, "weight_pct": 20},
      {"type": "简答题", "count": 4, "points_each": 8, "weight_pct": 32},
      {"type": "论述题", "count": 1, "points_each": 18, "weight_pct": 18},
      {"type": "案例分析", "count": 2, "points_each": 15, "weight_pct": 30}
    ]
  },
  "mindmap": {
    "id": "root",
    "title": "民法总则与合同编",
    "priority": "high",
    "summary": "以法律行为效力阶梯与请求权基础为主线。",
    "children": [
      {
        "id": "ch1",
        "title": "法律行为与代理",
        "priority": "high",
        "summary": "区分成立与生效、狭义无权代理与表见代理。",
        "children": [
          {
            "id": "ch1_1",
            "title": "表见代理",
            "priority": "high",
            "summary": "无权代理人具有代理权外观且相对人善意无过失时，发生有权代理效果。",
            "subpoints": [
              "前提：行为人客观上无代理权（无权/越权/代理权终止后）",
              "核心分歧：老师PPT第3讲明采本人可归责性（诱因说）为必备要件"
            ],
            "statutes": ["《民法典》第172条 [资料明确]"],
            "instructor_note": "老师PPT明确采「本人可归责性（诱因说）」为必备要件，答题务必写出此点。",
            "exam_history": "2023简答 / 2025案例",
            "mnemonic": "外观+善意无过失+本人可归责=有效代理",
            "question_types": ["简答题", "案例分析"],
            "children": [
              {
                "id": "ch1_1_1",
                "title": "客观要件：权利外观与本人可归责性",
                "priority": "high",
                "summary": "需具备公章、空白介绍信或未收回授权等可归责于本人的授权表征。"
              },
              {
                "id": "ch1_1_2",
                "title": "主观要件：相对人善意且无过失",
                "priority": "high",
                "summary": "相对人不知且不应知无权，已尽合理交易审查注意义务。"
              }
            ]
          }
        ]
      }
    ]
  },
  "flashcards": [
    {
      "id": "fc_01",
      "chapter": "法律行为与代理",
      "question_type": "简答题",
      "priority": "high",
      "front": "表见代理的构成要件（按任课老师讲授立场）",
      "back_points": [
        "1. 行为人客观上无代理权（包括无代理权、越权或代理权终止后）。",
        "2. 客观上存在使相对人相信其有代理权的权利外观。",
        "3. 相对人主观上善意且无过失（已尽合理审查注意义务）。",
        "4. 【老师核心强调】被代理人（本人）对权利外观的形成具有可归责性（诱因要件）。"
      ],
      "statutes": ["《民法典》第172条 [资料明确]"],
      "pitfall": "若仅答三要件而漏掉「本人可归责性」，在本课程阅卷中可能扣 2 分。"
    }
  ],
  "predictions": [
    {
      "id": "pred_01",
      "question_type": "简答题",
      "title": "表见代理与狭义无权代理的界分",
      "priority": "high",
      "probability": 92,
      "score_hint": "8分",
      "rationale": "老师PPT第3讲占2页并标红「本人可归责性」，且2024年简答轮空后具强隔年轮动信号。",
      "question": "简述表见代理的构成要件及其与狭义无权代理在法律效果上的核心区别。",
      "scoring_points": [
        "【2分】准确界定表见代理与狭义无权代理同属广义无权代理。",
        "【4分】分条列明表见代理四要件（特别突出本人可归责性）。",
        "【2分】对比法律效果：表见代理直接归属本人（有权代理效果）；狭义无权代理效力待定（本人追认权与相对人催告/撤销权）。"
      ],
      "model_answer": "表见代理与狭义无权代理在前提上均属行为人欠缺代理权而实施的代理行为……",
      "statutes": ["《民法典》第171条 [资料明确]", "《民法典》第172条 [资料明确]"]
    }
  ],
  "conflicts": [
    {
      "topic": "表见代理是否以本人可归责性为构成要件",
      "instructor_view": "必须具备本人可归责性（诱因说），即本人行为与外观形成有牵连，否则不构成表见代理。",
      "textbook_view": "部分教材及法考观点倾向单一要件说（主要看外观与相对人善意无过失），对可归责性仅作考量因素。",
      "exam_advice": "期末考试务必以「四要件（含本人可归责性）」作为主结论，可附注一句“另有学说采单一要件说”展示视野。"
    }
  ],
  "sprint_plan": [
    {
      "day": "Day 1（考前第3天）",
      "focus": "搭建思维导图骨架 + 攻克全部 ★★★ 必背与立场冲突点",
      "tasks": [
        "通读《复习手册》Conflict 冲突预警表，锁定考场口径",
        "刷完交互看板中全部 high 优先级记忆闪卡"
      ]
    }
  ]
}
```
