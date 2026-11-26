# Context Utilization Study

Independent RQ1 (position) and RQ2 (length × position) synthetic key–value retrieval experiment. Calls an OpenAI-compatible API directly; **no Agent Harness**.

## Setup (Windows PowerShell)

```powershell
uv sync --extra test --extra analysis
uv run context-study
uv run pytest -q
```

By default, `backend` is `mock` so the pipeline runs without credentials. For actual inference change `configs/experiment.json` to `"backend": "api"`.

### Local vLLM

Default API config targets `http://localhost:8000/v1`, model `qwen-1.5b`. Ensure your vLLM server is running and the served model name matches. For local vLLM, the API key defaults to `EMPTY`.

### Cloud API

Set `api.base_url` to `null`, `api.model` to your supported model ID, and set `OPENAI_API_KEY` in your environment. Do not commit secrets. Temperature=0 may not be supported by every model; adjust the configuration as needed.

## Outputs

`results/latest/samples.csv` records prompts, expected values, responses, errors, exact match and API-reported token usage (when available). `summary.csv` aggregates accuracy. `config.json` preserves experiment settings.

## Important experimental limitations

- `lengths` currently means **number of KV records**, not token length. API usage records actual input tokens, including chat formatting. For a paper reporting token length as an independent variable, add token-budget calibration before final runs.
- For each `(length, repetition)`, the distractors and target are identical across position conditions; only the target insertion point changes.
- The API may introduce model-specific chat templates. Record model/version, provider and sampling parameters in the paper.
- Mock scores are pipeline checks, **not** scientific results.
- A failure is recorded as an error and not silently treated as a correct response; inspect error rates before interpreting accuracy.

## Token-calibrated pilot (new)

Install with `uv sync --extra test --extra calibration`, then run
`uv run context-study --config configs/pilot-tokens.json`.
Change `backend` to `api` when ready to use the configured real model.

The pilot uses budgets of 512, 1024, and 2048 *prompt-content tokens*, with
10 paired repetitions and three target positions. The generator uses identical
distractors across positions at each budget and repetition; it reports the
measured content tokens and actual target token fraction. `tiktoken` with
`cl100k_base` is appropriate only for models using that encoding. For local
Qwen/vLLM, switch to `{"kind":"huggingface","model":"Qwen/Qwen2.5-1.5B-Instruct"}`
and install `transformers`; this estimates the model's content tokens more
faithfully. Chat-template/system tokens are **not** included in these counts.
Use API `input_tokens` as an additional measurement. A strict full-request
budget requires formatting messages through the model's actual chat template.
Do not claim these budgets are exact complete-request lengths. The model's
configured maximum context length must exceed prompt plus generation budget.

No real model results are included. Check the output CSV for API errors before
calculating accuracy. Inference parameters and model/version should be recorded
for the final paper.
