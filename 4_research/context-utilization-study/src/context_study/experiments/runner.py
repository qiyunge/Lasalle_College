import csv
import json
from pathlib import Path
from context_study.datasets.generator import generate, POSITIONS
from context_study.datasets.calibrated import generate_calibrated
from context_study.tokenization import make_counter
from context_study.evaluation.match import retrieval_match as match

async def run(config: dict, sampler) -> Path:
    out = Path(config["output_dir"])
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    calibrated = config.get("length_unit") == "tokens"
    counter = make_counter(config) if calibrated else None
    fields = ["sample_id", "length_unit","target_length", "position", "repetition", "target_index",
              "expected", "predicted", "correct", "prompt_chars", "input_tokens", "output_tokens", "prompt", "error", "measured_tokens", "target_token_fraction", "target_token_offset", "records_count"]
    path = out / "samples.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for length in config["lengths"]:
            for repetition in range(config["repetitions"]):
                for position in config["positions"]:
                    sample = (generate_calibrated(length, position, repetition, config["seed"], counter, config.get("token_tolerance", 24))
                              if calibrated else generate(length, position, repetition, config["seed"]))
                    predicted, error = "", ""
                    input_tokens, output_tokens = "", ""
                    try:
                        predicted = await sampler.sample_text(sample.prompt)
                        print(f"response:{predicted}")
                        usage = getattr(sampler, "last_usage", None)
                        if usage is not None:
                            input_tokens = usage.prompt_tokens
                            output_tokens = usage.completion_tokens
                    except Exception as exc:
                        error = f"{type(exc).__name__}: {exc}"
                    
                    writer.writerow(dict(
                        sample_id=sample.sample_id, 
                        length_unit=config.get("length_unit", "records"), 
                        target_length=length,
                        position=position, 
                        repetition=repetition, 
                        target_index=sample.target_index,
                        expected=sample.expected, 
                        predicted=predicted,
                        correct=int(not error and match(predicted, sample.expected)),
                        prompt_chars=len(sample.prompt), 
                        input_tokens=input_tokens,
                        output_tokens=output_tokens, 
                        prompt=sample.prompt, 
                        error=error,
                        measured_tokens=getattr(sample, "measured_tokens", ""),
                        target_token_fraction=getattr(sample, "target_token_fraction", ""),
                        target_token_offset=getattr(sample, "target_token_offset", ""),
                        records_count=getattr(sample, "records_count", length)))
    return path
