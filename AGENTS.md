# AIWorkflow Repository Rules (Codex)

本仓库是 `agy-codex-workflow`（v2）的源仓库。

- `scripts/wf.py` 与 `scripts/install.py` 必须保持纯 Python 3.10+ 标准库、UTF-8 编码，兼容 Windows 与 POSIX。
- 卸载 Windows Junction 严禁使用 `shutil.rmtree`（必须用 `os.rmdir` 仅移除联接点）。
- `schemas/*.schema.json` 必须满足 OpenAI strict schema 规则（每个 `object` 声明 `additionalProperties: false` 且 `required` 列出所有 `properties`）。
- 修改脚本后需运行 `python -m py_compile` 与冒烟测试验证。
