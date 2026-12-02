# 大模型自动化天线设计 Skill 和规则

面向大模型自动化天线 / 射频（RF）仿真与工程协作的 Skill 与规则集合仓库。后续新增或迭代的相关天线设计 Skill、检查脚本与工程规范都将统一维护在本仓库中。

## 已收录 Skill 清单

| Skill 名称 | 路径 | 适用范围与核心内容 |
| :--- | :--- | :--- |
| **`antenna-project-rules`** | `skills/antenna-project-rules/` | 天线 / 射频 / Ansys HFSS & PyAEDT 仿真项目总规则：强制 PyAEDT 控制、复用 `antenna-paper-agent` 与模型用量控制、一个物理结构一个版本、三槽位工程命名（`01_Initial` / `02_Working` / `03_Final`）、强制参数化建模、ASCII 路径与交付检查脚本 `scripts/check_antenna_rules.py`。 |
| **`hfss-design-pyaedt`** | `skills/hfss-design-pyaedt/` | PyAEDT 驱动 Ansys HFSS 建模、端口、扫频、S 参数、远场后处理与结果清理规范（禁止桌面自动化/UI 录制）。 |
| **`agent-workspace-hygiene`** | `skills/agent-workspace-hygiene/` | Windows 环境下受管 Agent 项目的目录卫生规范（`D:\work\<category>\<project>` 标准骨架、`01_src` / `02_results` / `03_input` / `04_docs` / `_tmp` / `MANIFEST.md`）、交付前只读审计脚本 `scripts/audit.py` 与授权删除流程。 |

## 目录结构

```text
skills/
├── agent-workspace-hygiene/
│   ├── SKILL.md
│   └── scripts/audit.py
├── antenna-project-rules/
│   ├── SKILL.md
│   ├── references/antenna-paper-agent.md
│   └── scripts/check_antenna_rules.py
└── hfss-design-pyaedt/
    └── SKILL.md
```

## 安装到 Antigravity / Codex / Claude 等支持 Skill 的 Agent

将 `skills/` 下的各个目录复制到你的全局 Skills 目录（以 Antigravity Windows 为例：`~/.gemini/config/skills/`）：

```powershell
git clone https://github.com/lan683010-spec/llm-antenna-design-skills-rules.git
Copy-Item -Path ".\llm-antenna-design-skills-rules\skills\*" -Destination "$HOME\.gemini\config\skills\" -Recurse -Force
```

## 后续更新约定

- 新增天线设计、仿真、优化、后处理或工程治理类 Skill 时，统一放入 `skills/<skill-name>/`（包含 `SKILL.md` 及可选 `scripts/`、`references/`），并同步更新本 `README.md` 的清单表格。
