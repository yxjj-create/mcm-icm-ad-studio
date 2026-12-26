# mcm-icm-ad-studio

面向 **MCM Problem A（连续型）** 与 **ICM Problem D（运筹与网络科学）** 的美赛 Agent Skill，聚焦从赛题拆解、子领域建模架构、数据与守恒校验、三层反模板灵敏度分析、真实数据视觉选型、科研绘图、克制期刊风 LaTeX 排版到 PDF 前端与局部放大视觉 QA 的全流程规范。

> **说明**：本目录为待审发布副本，仅包含 Skill 本体文件（不含比赛论文、原始数据、其他 Skill 源码或临时产物）。尚未选定或附带许可证，公开发布前请自行补充授权决定。

---

## 核心功能

- **双赛道子领域路由**：
  - Problem A：`A1`（物理/力学/几何与反演）、`A2`（生态与种群动力学）
  - Problem D：`D1`（物理基础设施网络与动态控制）、`D2`（城市空间/多式联运 GIS 网络）、`D3`（抽象因果/协同权衡网络）
- **四阶段工作流与双轻量门禁**：
  - Phase A：输出 `prompt_rubric_map.md` 与 `storyboard.md`（Gate 1 确认逻辑与图谱）
  - Phase B：建立 `metrics_truth.json` 单一真相源，执行防泄露/守恒校验与三层灵敏度分析
  - Phase C：用真实项目数据生成 3 方案 Lookbook 选型板（Gate 2 确认），按统一低饱和语义色板出图
  - Phase D：基于克制风 LaTeX 模板组装论文（正文+Memo ≤ 25 页，参考文献与 AI 使用报告后置），执行前端自动体检与 2.2× 放大镜切片 QA
- **Fast-Track 模式**：在对话中说明 `fast-track` 时，可直接套用对应子领域默认预设，跳过门禁暂停。

---

## 目录结构

```text
mcm-icm-ad-studio/
├── README.md                                   # 本说明文件
├── SKILL.md                                    # Skill 主控说明与 YAML 元数据
├── references/
│   ├── track-a-blueprint.md                    # A1/A2 叙事骨架、数值校验与必画图谱
│   ├── track-d-blueprint.md                    # D1/D2/D3 叙事骨架、公平性升维与必画图谱
│   ├── validation-and-sensitivity.md           # 单一真相源、守恒/防泄露检查与三层灵敏度协议
│   ├── frontend-aesthetics-and-deai.md         # 期刊极简审美基线、A/D 色板、去 AI 腔指南
│   └── summary-and-memo-craft.md               # 摘要公式、双段标题、Memo 与 AI 使用报告规范
├── scripts/
│   ├── plot_theme_kit.py                       # Matplotlib 主题包与叙事图层（可选联动 figqa.py）
│   ├── make_lookbook_grid.py                   # 真实数据 2–6 方案对比拼图生成器
│   ├── audit_paper_frontend.py                 # PDF 前端体检脚本（页数/匿名/留白/字号/AI 腔/中文残留）
│   └── crop_visual_qa.py                       # 多页自动切片与 2.2× 放大镜质检拼图脚本
└── assets/
    ├── o_prize_preamble.tex                    # 单栏 12pt Palatino/NewTX 导言区模板
    └── o_prize_snippets.tex                    # Summary、成对假设、三线表、算法框、Memo 与 AI 报告片段
```

---

## 安装与使用方法

### 安装位置
将整个 `mcm-icm-ad-studio` 文件夹（包含 `SKILL.md` 及 `references/`、`scripts/`、`assets/`）复制到支持 `SKILL.md` 发现机制的目录之一：
- **全局安装**：`~/.gemini/config/skills/mcm-icm-ad-studio/`
- **工作区安装**：`<your-workspace>/.agents/skills/mcm-icm-ad-studio/`

### 对话调用示例
- 拆解新题或练手：`使用 mcm-icm-ad-studio 帮我拆解这道 MCM A / ICM D 题`
- 快速推进模式：加上 `fast-track`
- 体检已编译 PDF：`使用 mcm-icm-ad-studio 检查我的 solution.pdf`

### 独立调用脚本（从 Skill 根目录执行）
四个 Python 脚本均支持 `--self-test` 冒烟自测参数（**本说明不包含任何预先声称的运行测试结果**）：

```powershell
python ./scripts/plot_theme_kit.py --self-test
python ./scripts/make_lookbook_grid.py --self-test
python ./scripts/audit_paper_frontend.py --self-test
python ./scripts/crop_visual_qa.py --self-test
```

常用业务命令示例：

```powershell
# 拼接 3 方案真实数据 Lookbook（格式：Title|Subtitle|image_path）
python ./scripts/make_lookbook_grid.py --out lookbook_board.png --title "Real-Data Visual Lookbook" --item "S1: Deep Navy|Sub-domain default|s1.png" --item "S2: Sage + Slate|Calm journal feel|s2.png" --item "S3: Minimal Mono|High-restraint style|s3.png"

# 前端与匿名/去 AI 腔体检
python ./scripts/audit_paper_frontend.py <solution.pdf> --max-body-pages 25 --anonymous --scan-cliches

# 生成多页 2.2x 视觉 QA 放大镜拼图
python ./scripts/crop_visual_qa.py <solution.pdf> --out qa_magnifier.png
```

---

## 依赖说明

### Python 依赖（未附带 `requirements.txt`）
脚本除 Python 标准库外，静态引用以下第三方包：
- `numpy`（`audit_paper_frontend.py`、`plot_theme_kit.py`）
- `pymupdf`（以 `import pymupdf as fitz` 导入：`audit_paper_frontend.py`、`crop_visual_qa.py`、`make_lookbook_grid.py`）
- `Pillow`（`PIL`：`crop_visual_qa.py`、`make_lookbook_grid.py`）
- `matplotlib`（`plot_theme_kit.py`）

### LaTeX 依赖（用于 `assets/*.tex`）
需要 `pdflatex` 环境（TeX Live / MiKTeX / Overleaf）及以下宏包：
`xcolor`, `geometry`, `fontenc`, `inputenc`, `mathpazo`（或 `newtxtext` + `newtxmath`）, `helvet`, `microtype`, `amsmath`, `amssymb`, `amsthm`, `bm`, `mathtools`, `graphicx`, `subcaption`, `wrapfig`, `float`, `booktabs`, `multirow`, `array`, `tabularx`, `enumitem`, `algorithm2e`, `caption`, `titlesec`, `fancyhdr`, `tcolorbox`, `hyperref`。

---

## Windows 字体与平台限制

- `scripts/make_lookbook_grid.py` 与 `scripts/crop_visual_qa.py` 当前硬编码了 Windows 系统字体路径：`C:/Windows/Fonts/msyhbd.ttc`、`msyh.ttc`、`segoeuib.ttf`、`segoeui.ttf`、`arialbd.ttf`、`arial.ttf`。
- 在 Linux、macOS 或缺少上述字体的 Windows 环境中运行这两个脚本会抛出 `FileNotFoundError`，需按本地字体路径自行调整 `FONT_BOLD_CANDIDATES` / `FONT_REG_CANDIDATES`。
- `scripts/plot_theme_kit.py` 英文模式默认字体栈为 `['Arial', 'DejaVu Sans', 'Liberation Sans']`；中文模式（`lang="zh"`）依次查找 `SimHei`、`Microsoft YaHei`、`Arial`、`DejaVu Sans`。

---

## 可选外部 Skill 协作与来源署名

本副本不包含任何其他 Skill 的源码，仅在工作流说明或可选接口中引用：

- **`mathodology-award-gates`（可选外部 Skill）**：负责阶段门禁、Handoff 契约与三席盲审。`scripts/plot_theme_kit.py` 运行时会尝试从 `~/.gemini/config/skills/mathodology-award-gates/scripts` 动态导入 `figqa.py` 进行图像碰撞检测；若未安装，则打印提示并跳过该检测，不影响正常导出。
- **`paper-polisher`（可选外部 Skill）**：负责完稿后的英文润色、Hedging 校准、夸大表述检查与符号表核对。
- **`scientific-literature` 插件（可选外部插件）**：负责文献检索与引用真实性核验。
- **来源/改编署名**：`scripts/make_lookbook_grid.py` 及 `references/frontend-aesthetics-and-deai.md` 中部分工程化设计模式（如真实资产 Lookbook 对比图板与去 AI 腔检查思路）改编自 `academic-poster-studio`；语义色板规范注明参考了 Nature 风格兼容配色原则与 `mathodology-award-gates/nature-figure-guide.md`。公开发布前请自行核对上游项目的许可条款并完成相应署名或调整。

---

## 许可状态

本目录为待审副本，**暂未附带 `LICENSE` 文件，也未在 `SKILL.md` 中指定许可证**。
