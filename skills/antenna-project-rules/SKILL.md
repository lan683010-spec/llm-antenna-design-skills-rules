---
name: antenna-project-rules
description: Apply to every antenna, RF (射频), or Ansys HFSS/PyAEDT simulation project, new or existing. Use when creating, modifying, reproducing, tuning, sweeping, solving, reviewing, auditing, or delivering antenna, array, or RF models and results.
---

# 天线项目规则

## HFSS 仅通过 PyAEDT 控制

- 打开、检查、建模、编辑、求解、读回、导出、保存和关闭 HFSS 均通过 Python 的 PyAEDT 完成。优先调用公开接口。缺少公开封装时，在同一个 PyAEDT 会话中调用经核实的 AEDT 原生对象接口。禁止 UI 自动化、直接 COM、独立 AEDT 宏及直接编辑 `.aedt` 内容。普通文件迁移、哈希和导出数据分析可用本地工具。
- 复用 `antenna-paper-agent` 时，任何实际 HFSS 操作都必须使用其 PyAEDT 后端。离线 demo、mock、scripted 后端只用于流程验证。PyAEDT 无法执行时记录阻塞并继续可做的离线阶段。

## 复用流程与模型用量

- 先查看项目清单、已有结果和 `antenna-paper-agent` 的缓存、运行记录及可用子命令。优先复用论文证据、建模计划、参数映射、预检、结果核验和报告工具。按当前缺失的阶段执行。仅在现有工具缺少所需能力时补最小的 PyAEDT 脚本。
- 先用本地确定性提取、关键词检索、参数校验和结果比较。只读取与问题相关的段落、图表和结构化摘要，复用匹配的已核验结果，按断点续跑。对输入和输出分别设定模型预算，优先给少量原始证据及页码，避免整篇论文、原始网格、完整日志或重复上下文进入模型。
- 确需调用模型 API 时，使用既有 Gemini 免费档。在兼容当前任务、接口且仍有免费额度的型号中，按任务表现从强到弱排列，先用第一项。遇到单模型不可用或额度耗尽时按顺序换下一项。账单状态不明、凭据无效或共用免费额度耗尽时继续离线并记录待核事项。付费模型、计费功能和未经核实的别名不得进入候选。密钥由现有环境或应用凭据加载器读取，日志和交付物不记录密钥。

按需查阅[本机 antenna-paper-agent 入口和证据复用规则](references/antenna-paper-agent.md)。

## 项目工作区

- 必须加载并遵循 `agent-workspace-hygiene`。所有天线新项目必须放在 `D:\work\` 的一级分类下。新建 HFSS 项目使用 ASCII 一级分类和项目名，例如 `D:\work\10_research_simulation\<ascii-project>\`。按任务选用已有合适分类。建立 `01_src/`、`02_results/`、`03_input/`、`04_docs/`、`_tmp/` 和 `MANIFEST.md`。
- 所有可运行的 HFSS `.aedt` 工程和同名 `.aedtresults` 目录直接放在 `01_src/`。将临时文件、缓存及求解临时路径指向 `_tmp/`，交付前更新 `MANIFEST.md` 并运行 `agent-workspace-hygiene` 的 `scripts/audit.py`。
- 以下 HFSS 三槽位命名是已批准的天线领域专门规则，与 `agent-workspace-hygiene` 同时执行。通用审计针对合法 `_03_Final.aedt` 名称的通用后缀告警按本规则核对。存量项目沿用既有布局。

## 一个物理结构一个版本

- 对每个天线，同一物理结构或拓扑严格只保留一个版本。只有物理结构或拓扑变化时才新建 `S1`、`S2` 等编号或清晰的 ASCII 结构简称。新增或移除金属柱、槽或寄生贴片，以及改变馈电拓扑、层数或阵列格点布局，均属于结构变化。
- 尺寸调优、扫频修改、网格细化和后处理更新一律归入当前结构版本。

## 每个结构版本最多三个 HFSS 工程

天线和结构标识使用有意义的 ASCII 字母、数字、下划线或短横线。同一版本的三个槽位共用文件名前缀。

| 文件名 | 用途 |
| --- | --- |
| `<Antenna>_<Structure>_01_Initial.aedt` | 初始建模基线。定稿后冻结，用于对照和回退。 |
| `<Antenna>_<Structure>_02_Working.aedt` | 唯一工作副本。优化、参数扫描和迭代一律原位更新、保存和复用。禁止另建 `_opt1`、`_opt2`、`_test3`、`_backup2`、`_copy`、`_v3` 等文件。 |
| `<Antenna>_<Structure>_03_Final.aedt` | 已收敛并经核验的最终交付工程。 |

迁移项目的历史和归档 `.aedt` 保留原名，重命名或清理须由用户明确授权。新项目及存量项目中的新结构一律从第一份工程起遵循三槽位规则。

## 强制参数化建模

- 所有关键几何尺寸、坐标与偏移、基板层厚、过孔或金属柱直径及间距、槽或缺口尺寸、端口尺寸和扫描角都必须定义为 HFSS Project/Design 变量。三维几何、端口和扫描设置引用相应变量表达式。HFSS CAD 与 PyAEDT 建模脚本中的几何和设置表达式禁止硬编码无名数值。初始值集中在具名参数定义中，并标明单位。
- 同结构的全部尺寸调优都在 `02_Working.aedt` 中改变量或运行 Optimetrics 参数扫描。禁止直接硬改非参数化几何或生成额外的 `.aedt`。
- 每个结构版本在 `04_docs/` 或 `02_results/` 保存 `Initial -> Final` 参数对照表，逐项记录变量、初值、终值和单位。

## HFSS 运行与交付核验

1. 传给 HFSS/PyAEDT 的打开、保存、求解、暂存和导出路径都必须是 ASCII 绝对路径。新建的 HFSS 工程直接放在物理全路径为 ASCII 的目录。新建含 HFSS 工程的项目时，在 `D:\work\` 下选择适用的一级 ASCII 分类和 ASCII 项目名，工程仍直接放在 01_src/。旧工程物理目录含中文时，使用已经核对目标、指向项目内同一份文件的 ASCII NTFS 目录联接。
2. 每次只运行一个 HFSS 实例，串行执行。退出后确认 `.aedt.lock` 遗留数为 0，孤立 `ansysedt` 和 `hf3d` 进程数为 0。
3. S 参数、方向图、增益、轴比（AR）和运行日志必须来自实际求解。交付前在独立会话重新打开 `03_Final.aedt`，确认配套结果可以读回，再关闭会话并复核退出状态。遵守项目根目录 `AGENTS.md` 约定的阵列求解上限（例如 `2×2` 有限阵列上限）。
4. 从已安装的本技能目录运行只读检查器。路径含中文的旧项目用 `--hfss-entrypoint "<ASCII-01_src-目录联接>"` 提供工程实际运行入口。仅对已确认的存量文件使用 `--legacy-file "<既有文件名.aedt>"`（可重复）。仅当全部工程均为存量时可用 `--legacy`。检查器检查路径、工程命名、锁文件和结果目录配对。结构变化、变量绑定、进程和求解证据仍需核对。

```powershell
python -B "<skill-dir>\scripts\check_antenna_rules.py" "<project-path>"
```
