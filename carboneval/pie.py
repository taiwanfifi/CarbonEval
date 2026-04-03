"""PIE-Cleaned: Cleaned subset of PIE benchmark for C++ optimization."""

import os
import json
import random
import subprocess
import tempfile
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(__file__), "tasks", "pie_cleaned")


@dataclass
class PIETask:
    problem_id: str
    src_code: str
    tgt_code: str
    test_cases: List[Tuple[str, str]]  # [(stdin, expected_stdout), ...]
    src_runtime: float = 0.0
    tgt_runtime: float = 0.0


@dataclass
class PIEResult:
    problem_id: str
    correct: bool
    tc_pass: int = 0
    tc_total: int = 0
    speedup: float = 0.0
    errors: str = ""


class PIECleaned:
    """PIE-Cleaned benchmark for C++ code optimization."""

    def __init__(self, data_file: str = None, tc_dir: str = None,
                 max_tasks: int = 100, seed: int = 42):
        self.data_file = data_file or os.path.join(DATA_DIR, "test_cleaned.jsonl")
        self.tc_dir = tc_dir or os.path.join(DATA_DIR, "test_cases")
        self.max_tasks = max_tasks
        self.seed = seed

    def tasks(self) -> List[PIETask]:
        """Load PIE tasks."""
        if not os.path.exists(self.data_file):
            raise FileNotFoundError(
                f"PIE data not found at {self.data_file}. "
                "Download from: https://github.com/taiwanfifi/CarbonEval#setup"
            )

        raw_tasks = []
        with open(self.data_file) as f:
            for line in f:
                d = json.loads(line)
                src = d.get("src_code", "")
                if not src or "#include" not in src:
                    continue
                if not d.get("tests"):
                    continue
                raw_tasks.append(d)

        # Sample
        rng = random.Random(self.seed)
        if len(raw_tasks) > self.max_tasks:
            raw_tasks = rng.sample(raw_tasks, self.max_tasks)

        # Convert to PIETask
        tasks = []
        for d in raw_tasks:
            pid = d.get("problem_id", "unknown")
            test_cases = []
            for idx in d.get("tests", [])[:5]:
                inp, out = self._load_tc(pid, idx)
                if inp is not None:
                    test_cases.append((inp, out.strip()))

            tasks.append(PIETask(
                problem_id=pid,
                src_code=d["src_code"],
                tgt_code=d.get("tgt_code", ""),
                test_cases=test_cases,
                src_runtime=d.get("src_agg_runtime", 0),
                tgt_runtime=d.get("tgt_agg_runtime", 0),
            ))

        return tasks

    def evaluate(self, task: PIETask, optimized_code: str,
                 timeout: float = 30.0) -> PIEResult:
        """Evaluate optimized code against test cases."""
        result = PIEResult(problem_id=task.problem_id)

        with tempfile.TemporaryDirectory() as tmpdir:
            src = os.path.join(tmpdir, "solution.cpp")
            binary = os.path.join(tmpdir, "solution")

            with open(src, "w") as f:
                f.write(optimized_code)

            # Compile
            r = subprocess.run(
                f"g++ -O2 -std=c++17 -o {binary} {src}",
                shell=True, capture_output=True, timeout=30
            )
            if r.returncode != 0:
                result.errors = f"Compile error: {r.stderr.decode()[:200]}"
                return result

            # Test
            for stdin_data, expected in task.test_cases:
                result.tc_total += 1
                try:
                    r = subprocess.run(
                        [binary], input=stdin_data.encode(),
                        capture_output=True, timeout=timeout
                    )
                    if r.returncode == 0:
                        actual = r.stdout.decode("utf-8", errors="replace").strip()
                        if self._output_match(expected, actual):
                            result.tc_pass += 1
                except subprocess.TimeoutExpired:
                    pass

            result.correct = result.tc_total > 0 and result.tc_pass == result.tc_total

        return result

    def _load_tc(self, problem_id, test_idx):
        inp_f = os.path.join(self.tc_dir, problem_id, f"input.{test_idx}.txt")
        out_f = os.path.join(self.tc_dir, problem_id, f"output.{test_idx}.txt")
        if os.path.exists(inp_f) and os.path.exists(out_f):
            return open(inp_f).read(), open(out_f).read()
        return None, None

    def _output_match(self, expected, actual):
        """Tolerant matching: ignore timing lines, whitespace."""
        import re

        def clean(s):
            lines = s.strip().split("\n")
            lines = [l.strip() for l in lines
                     if not re.match(r"(?i)\s*(time|elapsed)", l.strip())]
            return "\n".join(lines)

        if clean(expected) == clean(actual):
            return True

        # Number comparison fallback
        exp_nums = re.findall(r"-?\d+\.?\d*", clean(expected))
        act_nums = re.findall(r"-?\d+\.?\d*", clean(actual))
        return exp_nums and exp_nums == act_nums
