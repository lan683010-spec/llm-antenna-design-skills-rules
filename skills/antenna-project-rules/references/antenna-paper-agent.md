# 本机 antenna-paper-agent 复用入口

- 若本机已安装或存在 `antenna-paper-agent` 源库（建议放在 `D:/work/<分类>/<项目>/antenna-paper-agent`），优先使用已经验证的 Python 环境和已安装的 `antenna-agent`。使用源码时临时让 `PYTHONPATH` 指向该源库的 `src`，用 `python -B -m antenna_agent --help` 验证入口。工具源码目录和任务数据工作区分别核对，传给 HFSS/PyAEDT 的路径使用项目内的 ASCII 入口。
- 查找已有证据先用 `inventory`、`retrieve`（优先 keyword）、`paper-evidence` 或 `evidence-plan`，按 case、页码和变量缩小范围。建模前复用 `modeling-plan`、`geometry-map`、`modeling-build` 的预检和支持范围。工程已有计划或求解时，优先读回并核验，比较用 `verified-compare` 关联可信 run_id 和实际导出。整条新流程才使用 `pipeline-run`。运行前查相应子命令的 `--help`，保留工具已有的 live 求解审批与验证条件。
- 文本证据不足且允许外发时，复用 `antenna_agent.papers.vision_extract` 的页面定位、渲染、裁剪和 `OpenAICompatibleVisionClient`。只送相关表格或图的最小裁剪。检查账号项目的免费档和当前模型资格，使用既有 `GEMINI_API_KEY` 或应用凭据加载器，并为 `provider="gemini"` 显式传入选中的模型 ID。

## Gemini 免费档模型顺序

2026-11-29 核对的通用推理和论文图表提取候选，按工程任务的预期表现排列。使用前根据官方定价、模型能力、调用接口和当前项目额度核对候选。若官方更新了免费档或发布了表现更好的兼容型号，按同一规则调整。

1. `gemini-4-hydrogen`
2. `gemini-3.8-flash`
3. `gemini-3.5-flash-lite`
4. `gemini-3.1-flash-lite`

只尝试已确认免费且满足当前输入与输出要求的型号。单模型下线、接口不兼容或该模型免费额度不足时进入下一项，并记录实际型号和切换原因。项目级额度耗尽、凭据或账单异常时停止外部调用。本地可继续提取，标出待核值。费用与接口按 [Gemini API 定价](https://aistudio.google.com/docs/pricing)、[模型选择指南](https://aistudio.google.com/docs/choosing-a-model)和 [OpenAI 兼容接口](https://aistudio.google.com/docs/openai)核对。

## 缓存和证据

- 可按论文哈希、页码、裁剪范围、模型和提取规则版本识别可复用的证据。可按工程与设置指纹识别可复用的运行结果。优先保存参数值、单位、页码、可信 run_id、求解状态和下一检查点。对照原文或 PyAEDT 读回后再将值用于建模或交付。
