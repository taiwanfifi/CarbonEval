# CarbonEval

**A benchmark for evaluating LLM-driven C++ code optimization.**

CarbonEval measures whether an LLM can take existing C++ code and produce a **correct, faster** version -- the core capability needed for semiconductor EDA, HLS, and performance-critical systems.

## Why CarbonEval?

Existing benchmarks (HumanEval, MBPP) test *code generation*. CarbonEval tests **code optimization** -- a harder task that requires understanding algorithms, data structures, memory layout, and I/O patterns.

| Benchmark | Task | Language | Measures |
|-----------|------|----------|----------|
| HumanEval | Generate from description | Python | Correctness |
| MBPP | Generate from description | Python | Correctness |
| PIE | Optimize existing code | C++ | Correctness + Speedup |
| SWE-Bench | Fix bugs in repos | Python | Correctness |
| **CarbonEval** | **Optimize existing C++** | **C++** | **Correctness + Speedup + Failure Taxonomy** |

## Benchmarks Included

### 1. CarbonBench (Algorithmic Optimization)

10 self-contained C++ tasks with known optimal algorithms. Each task generates its own data internally (no stdin dependency), enabling reliable speedup measurement.

| Task | Category | Naive Complexity | Optimal | Expected Speedup |
|------|----------|-----------------|---------|-----------------|
| matrix_mul | Loop reorder | O(N^3) cache-miss | O(N^3) cache-friendly | 2-5x |
| aos_to_soa | Memory layout | AoS | SoA | 2-4x |
| freq_count | Data structure | unordered_map | array | 3-8x |
| topk | Algorithm | full sort | partial_sort | 2-5x |
| char_freq | Data structure | map | array[256] | 5-15x |
| branchless | Branch | if/else | branchless | 2-4x |
| prefix_sum | Algorithm | O(N*Q) | O(N+Q) prefix | 100-1000x |
| list_to_vec | Data structure | std::list | std::vector | 3-10x |
| indirect_sort | Sort strategy | direct sort | index sort | 2-5x |
| two_pointer | Algorithm | O(N^2) | O(N) | 3-10x |

### 2. PIE-Cleaned (Competitive Programming Optimization)

A cleaned subset of the [PIE dataset](https://github.com/madaan/pie-perf) (ICLR 2024). We removed tasks with mismatched test cases and provide standardized evaluation.

- **Source**: PIE test split (978 C++ tasks from AtCoder)
- **Cleaning**: Removed tasks where test cases don't match src_code behavior
- **Test cases**: 3-5 per task from PIE's merged test cases
- **Metrics**: pass@1, pass@5, speedup vs src_code

## Quick Start

```bash
pip install carboneval

# Evaluate your model on CarbonBench
from carboneval import CarbonBench

bench = CarbonBench()
for task in bench.tasks():
    optimized_code = your_model.optimize(task.naive_code)
    result = bench.evaluate(task, optimized_code)
    print(f"{task.name}: pass={result.correct}, speedup={result.speedup:.1f}x")

# Evaluate on PIE-Cleaned
from carboneval import PIECleaned

pie = PIECleaned(max_tasks=100, seed=42)
for task in pie.tasks():
    optimized_code = your_model.optimize(task.src_code)
    result = pie.evaluate(task, optimized_code)
    print(f"{task.problem_id}: {result.tc_pass}/{result.tc_total} TC, speedup={result.speedup:.1f}x")
```

## Leaderboard

| Model | Size | CarbonBench pass@1 | CarbonBench Speedup | PIE pass@1 | PIE pass@5 | Method |
|-------|------|--------------------|--------------------|-----------|-----------|--------|
| CarbonCode (Qwen2.5-Coder) | 7B | 70% | 3.4x-1244x | 78% | ~90% | Two-pass + Fallback |
| GPT-4 (PIE paper) | ~1.7T | - | 3.56x | 69% (pass@4) | - | Direct |
| *Your model here* | | | | | | |

**Submit your results**: Open a PR adding your row to this table with a link to your evaluation script.

## Evaluation Metrics

### Correctness
- **pass@k**: Generate k solutions, report if any passes all test cases
- **Test cases**: Multiple inputs per task (not just one)
- **Output matching**: Tolerant of whitespace/timing differences

### Performance  
- **Speedup**: `naive_time / optimized_time` (median of 5 runs, warmup excluded)
- **No-regression guarantee**: Report % of tasks where optimized is slower than naive

### Failure Analysis
- **Stable pass**: Tasks that pass on every run (not luck)
- **Unstable**: Tasks that sometimes pass, sometimes fail (LLM randomness)
- **Hard fail**: Tasks that never pass regardless of attempts

## Key Findings from Our Evaluation

1. **7B local model matches GPT-4**: 78% pass@1 vs 69% pass@4, with proper scaffolding (two-pass pipeline, deterministic verification)
2. **36% of results are unstable**: Same model, same task, different output each run. Best-of-N is essential.
3. **Code length predicts failure**: Tasks >40 lines have 57% failure rate vs 35% for shorter code
4. **Different preprocessing helps different tasks**: Macro expansion saves 12 tasks but breaks 19. Combined Best-of-2 = 90%.
5. **Decompose pipeline unlocks algorithmic speedup**: 1244x on prefix sum (O(N*Q) → O(N+Q))

## Dataset Composition Analysis (PIE)

| Optimization Type | Tasks | % | Median Speedup |
|-------------------|-------|---|---------------|
| IO only (cin→scanf) | 8 | 1% | 4.28x |
| IO + Algorithm | 374 | 38% | 5.30x |
| Algorithm only | 565 | 58% | 1.80x |
| Minor refactor | 28 | 3% | 1.82x |

## Citation

```bibtex
@misc{carboneval2026,
  title={CarbonEval: A Benchmark for LLM-Driven C++ Code Optimization},
  author={William},
  year={2026},
  url={https://github.com/taiwanfifi/CarbonEval}
}
```

## Related Work

- [PIE: Performance Improvement Editing](https://github.com/madaan/pie-perf) (ICLR 2024)
- [TRACE: Execution Efficiency Benchmark](https://arxiv.org/abs/2603.16479) (2026)
- [MARCO: Multi-Agent Code Optimization](https://arxiv.org/abs/2XXX) (2025)
- [ChipNeMo: Domain-Adapted LLMs for Chip Design](https://arxiv.org/abs/2311.00176) (NVIDIA, 2023)

## License

MIT
