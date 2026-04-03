"""CarbonBench: 10 self-contained C++ optimization tasks."""

import os
import json
import subprocess
import time
import tempfile
from dataclasses import dataclass, field
from typing import List, Optional

TASKS_DIR = os.path.join(os.path.dirname(__file__), "tasks", "carbonbench")


@dataclass
class Task:
    name: str
    description: str
    naive_code: str
    category: str
    expected_speedup: str
    difficulty: str

    @property
    def naive_path(self):
        return os.path.join(TASKS_DIR, self.name, "naive.cpp")


@dataclass
class EvalResult:
    task_name: str
    correct: bool
    naive_time: float = 0.0
    optimized_time: float = 0.0
    speedup: float = 0.0
    compile_ok: bool = False
    output_match: bool = False
    errors: str = ""


class CarbonBench:
    """CarbonBench: evaluate C++ optimization capabilities of LLMs."""

    def __init__(self, tasks_dir: str = None):
        self.tasks_dir = tasks_dir or TASKS_DIR

    def tasks(self) -> List[Task]:
        """Load all benchmark tasks."""
        result = []
        if not os.path.isdir(self.tasks_dir):
            return result

        for task_name in sorted(os.listdir(self.tasks_dir)):
            task_dir = os.path.join(self.tasks_dir, task_name)
            meta_path = os.path.join(task_dir, "metadata.json")
            naive_path = os.path.join(task_dir, "naive.cpp")

            if not os.path.exists(meta_path) or not os.path.exists(naive_path):
                continue

            with open(meta_path) as f:
                meta = json.load(f)
            with open(naive_path) as f:
                naive_code = f.read()

            result.append(Task(
                name=task_name,
                description=meta.get("name", task_name),
                naive_code=naive_code,
                category=",".join(meta.get("dimensions", [])),
                expected_speedup=meta.get("estimated_speedup", "unknown"),
                difficulty=meta.get("difficulty", "medium"),
            ))

        return result

    def evaluate(self, task: Task, optimized_code: str,
                 runs: int = 5, timeout: float = 30.0) -> EvalResult:
        """Evaluate optimized code against naive baseline."""
        result = EvalResult(task_name=task.name)

        with tempfile.TemporaryDirectory() as tmpdir:
            # Compile and benchmark naive
            naive_time = self._compile_and_bench(
                task.naive_code, tmpdir, "naive", runs, timeout
            )
            if naive_time is None:
                result.errors = "Naive code failed to compile/run"
                return result
            result.naive_time = naive_time

            # Compile and benchmark optimized
            opt_result = self._compile_and_bench(
                optimized_code, tmpdir, "optimized", runs, timeout
            )
            if opt_result is None:
                result.errors = "Optimized code failed to compile/run"
                result.compile_ok = False
                return result

            result.compile_ok = True
            result.optimized_time = opt_result

            # Check output matches
            naive_out = self._run_once(os.path.join(tmpdir, "naive"), timeout)
            opt_out = self._run_once(os.path.join(tmpdir, "optimized"), timeout)

            if naive_out is not None and opt_out is not None:
                result.output_match = self._outputs_match(naive_out, opt_out)
            result.correct = result.output_match

            if result.optimized_time > 0:
                result.speedup = result.naive_time / result.optimized_time

        return result

    def _compile_and_bench(self, code, tmpdir, name, runs, timeout):
        src = os.path.join(tmpdir, f"{name}.cpp")
        binary = os.path.join(tmpdir, name)

        with open(src, "w") as f:
            f.write(code)

        # Compile
        r = subprocess.run(
            f"g++ -O2 -std=c++17 -march=native -o {binary} {src}",
            shell=True, capture_output=True, timeout=30
        )
        if r.returncode != 0:
            return None

        # Benchmark
        times = []
        for i in range(runs + 1):  # +1 warmup
            try:
                start = time.time()
                r = subprocess.run([binary], capture_output=True, timeout=timeout)
                elapsed = time.time() - start
                if r.returncode == 0 and i > 0:
                    times.append(elapsed)
            except subprocess.TimeoutExpired:
                return None

        if not times:
            return None
        times.sort()
        return times[len(times) // 2]  # median

    def _run_once(self, binary, timeout):
        try:
            r = subprocess.run([binary], capture_output=True, timeout=timeout)
            if r.returncode == 0:
                return r.stdout.decode("utf-8", errors="replace").strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        return None

    def _outputs_match(self, naive_out, opt_out):
        """Tolerant output matching (ignores timing lines)."""
        import re

        def clean(s):
            lines = s.strip().split("\n")
            lines = [l.strip().lower() for l in lines
                     if not re.match(r"(?i)\s*(time|elapsed|throughput)", l.strip())]
            return "\n".join(lines)

        return clean(naive_out) == clean(opt_out)
