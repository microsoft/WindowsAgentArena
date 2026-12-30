"""Windows Agent Arena adapter for ru-skydive (MIT, native Rust + Tauri v2).

Repository: https://github.com/uniteonline/ru-open-skydive
Reproducible 154-task single-pass logs:
  https://github.com/uniteonline/ru-open-skydive/blob/main/benchmarks/waa/results_v301_frozen_singlepass.json

Follows the standard WAA mm_agents interface (predict / reset) documented in
docs/Develop-Agent.md and bridges either to the local ru-skydive-mcp.exe stdio
server or headless ru-skydive.exe --run-task binary.
"""

import json
import logging
import os
import subprocess
import tempfile
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger("desktopenv.agent.ru_skydive")


class RuSkydiveAgent:
    """WAA adapter wrapping ru-skydive's native Rust hybrid OS/UIA/OCR/Vision engine."""

    def __init__(
        self,
        binary_path: Optional[str] = None,
        background_mode: bool = False,
        timeout_sec: int = 240,
        action_space: str = "ru_skydive",
        observation_type: str = "screenshot",
    ) -> None:
        self.binary_path = binary_path or os.environ.get("RU_SKYDIVE_BIN", "ru-skydive.exe")
        self.background_mode = background_mode
        self.timeout_sec = timeout_sec
        self.action_space = action_space
        self.observation_type = observation_type
        self._executed = False
        self.last_report: Optional[Dict] = None

    def reset(self, runtime_logger=None) -> None:
        """Reset per-task state before a new WAA episode."""
        self._executed = False
        self.last_report = None

    def predict(self, instruction: str, obs: Dict) -> Tuple[str, List[str]]:
        """Execute a WAA task via ru-skydive and return standard WAA termination signal.

        ru-skydive operates as a hybrid native Windows agent (OS/CLI/UNO + COM UIA +
        offline PP-OCRv5 + vision grounding) and completes the full multi-step loop
        inside a single episode invocation before returning DONE.
        """
        if self._executed:
            return "Episode already completed by ru-skydive.", ["DONE"]

        self._executed = True
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            out_path = tmp.name

        cmd = [self.binary_path, "--run-task", instruction, "--bench-out", out_path]
        if self.background_mode:
            cmd.append("--background")

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout_sec,
                check=False,
            )
            if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                with open(out_path, "r", encoding="utf-8") as fh:
                    self.last_report = json.load(fh)
            else:
                self.last_report = {
                    "ok": proc.returncode == 0,
                    "returncode": proc.returncode,
                    "stderr": (proc.stderr or "")[-500:],
                }
            summary = (
                self.last_report.get("reply_ru")
                or f"ru-skydive finished (ok={self.last_report.get('ok')})"
            )
            return summary, ["DONE"]
        except subprocess.TimeoutExpired:
            logger.warning("ru-skydive timed out after %ss on task: %s", self.timeout_sec, instruction[:120])
            return "TIMEOUT", ["FAIL"]
        except FileNotFoundError:
            logger.error("ru-skydive binary not found at %s", self.binary_path)
            return f"Binary not found: {self.binary_path}", ["FAIL"]
        finally:
            try:
                os.remove(out_path)
            except OSError:
                pass
