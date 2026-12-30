# ru-skydive Agent Adapter for Windows Agent Arena

Adapter integrating **[ru-skydive](https://github.com/uniteonline/ru-open-skydive)** (MIT, native Rust + Tauri v2) with Windows Agent Arena following [`docs/Develop-Agent.md`](../../../../docs/Develop-Agent.md).

## Paradigm & Reproducible Single-Pass Pass@1 Evaluation (154 Tasks)

- **Paradigm:** Hybrid native Windows agent combining OS/CLI/LibreOffice UNO, viewport-prioritized COM UI Automation, 40 ms offline PP-OCRv5 ONNX, and vision grounding (explicitly distinct from pure GUI-Only pixel-click baselines).
- **Official 154-Task Single-Pass Pass@1 Result (zero retries, zero score edits):**
  - **Official Mean (all 154 tasks):** `84.5%` (`129 / 154 = 83.8%` strict Pass@1)
  - **Valid-evaluator footnote (excluding 4 QEMU port-5000 / Edge SQLite harness exceptions `15f8de6e`, `0e763496`, `INF-cb130f`, `1376d5e7`):** `129 / 150` (`86.0%` Pass@1 · `86.7%` Mean)
  - **Frozen evaluation binary SHA256:** `C34487CFA5CCB079A6E074B293CF177314A0F5F4DA400D30F018F3D2761BBC9C`
  - **Full machine-readable 154-task JSON logs:** [`benchmarks/waa/results_v301_frozen_singlepass.json`](https://github.com/uniteonline/ru-open-skydive/blob/main/benchmarks/waa/results_v301_frozen_singlepass.json)

## Usage

1. Download `ru-skydive` v1.1.0 from [GitHub Releases](https://github.com/uniteonline/ru-open-skydive/releases/tag/v1.1.0) or build from source (`cargo build --release`).
2. Set `RU_SKYDIVE_BIN` to the compiled `ru-skydive.exe` path and configure your preferred OpenAI-compatible API endpoint or local Ollama in `%APPDATA%\ru-skydive\config.json`.
3. Instantiate `RuSkydiveAgent` from `mm_agents.ru_skydive`.
