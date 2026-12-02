---
name: hfss-design-pyaedt
description: 通过 PyAEDT 脚本设计、建模、求解和后处理 Ansys HFSS 工程，包括天线、端口、扫频、S 参数、远场和结果清理。适用于 HFSS 工程的创建、修改、检查与批处理，禁止桌面操作。
---

# HFSS 设计与 PyAEDT

HFSS 工程的打开、建模、设置、验证、求解、后处理、清理和关闭全部通过 Python 中的 PyAEDT 完成。禁止鼠标键盘模拟、桌面自动化、菜单操作、界面录制和手动点击。优先使用 PyAEDT 公开接口，接口缺少所需参数时，使用同一 PyAEDT 会话的 `odesktop`、`odesign` 或 `GetModule` 调用已查证的 AEDT 原生脚本接口。

## 工程与求解路径

- 新建 HFSS 项目时，工程文件名、各级物理目录、同名 `.aedtresults`、求解工作目录、临时目录及传给 HFSS 的文件路径均使用 ASCII。启动前检查传给 AEDT 的每个绝对路径，例如检查 `str(path).isascii()`。
- 既有中文工作区使用明确指向该项目的 ASCII 目录联接。验证其目标后，将原联接路径传给 AEDT 和 PyAEDT。`resolve()` 仅用于核对归属。打开、保存、求解及导出统一走联接，避免因编码导致写入或结果读回失败。

## 会话与建模

- 查明项目根目录、AEDT 和 PyAEDT 版本、工程路径及设计名。批处理优先使用 `Desktop(non_graphical=True)`。操作已打开工程时，按 PID 或端口连接并核对工程和设计。结束时断开连接，按明确授权决定是否关闭工程或会话。
- 新建模型前确定单位、频段、材料、坐标、端口与边界。结合任务设置自适应和扫频。用 PyAEDT 读回关键尺寸、材料、端口、边界和分析设置。未经求解或收敛验证的模型按其实际状态报告。
- 先核对实际会话及锁的所有者。遇到活动会话锁时通过 PyAEDT 正常释放工程，或使用经授权的工作副本。将 `.aedt` 与同名 `.aedtresults` 配套移动。脚本、日志和结果按项目自身的目录约定保存。

## 结果与清理

- 对真实求解导出的 Touchstone 明确端口顺序、参考阻抗、频率范围和扫描或变量。远场区分 `GainTotal`、`RealizedGainTotal` 和方向性，记录激励、频率、坐标系、角度和归一化。按设计和已求解工况读回实际数值。
- 清理前读回待保留的 S 参数及适用的远场结果。保留 S 参数和远场、清理普通场与网格时，先在代表性副本验证当前 AEDT 支持 `odesign.DeleteFieldVariation(['All'], True, include_linked_data, True)`。第四个参数保留已存储的辐射场。`cleanup_solution()` 默认清除整个解，执行部分清理应明确使用合适的原生接口。
- 按用户授权的工程、设计和数据类型清理。清理后再读回保留结果，记录不可用或原本未求解的项目。需要时导出 `.sNp` 和远场数值或图，保持已有辐射场数据可在 HFSS 中重绘。

接口参数以本机版本或 [Ansys HFSS 脚本参考](https://ansyshelp.ansys.com/public/Views/Secured/Electronics/v261/en/Subsystems/HFSS/Subsystems/HFSS%20Scripting/Content/DeleteFieldVariation.htm) 为准。公开封装见 [PyAEDT HFSS API](https://aedt.docs.pyansys.com/version/stable/API/_autosummary/ansys.aedt.core.hfss.Hfss.html)。
