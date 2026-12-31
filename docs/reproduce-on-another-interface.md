# Reproduce a comparison on another agent interface

1. **Define the task and acceptance gate.** Use a small set of representative tasks with known outcomes. Include a clean control and a case where filtering could hide relevant evidence, such as a failure buried in repeated test output. Score completion, exact output where required, and any unintended changes.
2. **Choose one intervention.** Compare the normal workflow with one change, such as passing the output of `cmdbrief.py` instead of the usual test output. Use the same model, prompts, tool permissions, task inputs and generation settings within each pair. If the platform adds its own truncation or system prompts, document them as part of the baseline.
3. **Pair and alternate runs.** Use fresh copies of mutable fixtures and fresh sessions when the test calls for them. Alternate which condition runs first. Record the run order and whether the model and caches were cold or warm. Keep conditions separate if you intend to measure both.
4. **Record outcomes and cost.** Log the interface and model versions, requested and observed reasoning settings when available, wall-clock time, tool calls, retries, failures and acceptance. Record total and cached input, evaluated input and generated tokens in separate fields where the backend reports them. Include summary requests and retry cost in the totals. Mark unavailable fields as unavailable. Treat different providers' counters as separate measurement definitions.
5. **Grade and interpret.** Apply the same predeclared gate to both conditions and verify tool outcomes against actual results. Report acceptance counts and paired timing and token differences. Check whether a single run drives the aggregate. Retain failures and missing measurements in the record. Repeat with held-out tasks before generalizing.

## Minimal recording columns

~~~text
pair_id,task_id,condition,run_order,interface,model,cache_state,effort_requested,effort_observed,attempts,tool_calls,elapsed_seconds,input_total,input_cached,input_evaluated,output_generated,accepted,failure_reason
~~~

The [Round 55 per-job table](../benchmark/round55/round55.csv) shows paired grading and corrections in one historical experiment. Its strict file permissions and small synthetic projects are part of the experimental setting. Use representative permissions and file layouts for your comparison.
