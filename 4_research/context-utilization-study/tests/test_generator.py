from context_study.datasets.generator import generate
from context_study.evaluation.match import exact_match

def test_repeatable():
    assert generate(10, "middle", 0, 42) == generate(10, "middle", 0, 42)

def test_position():
    assert generate(10, "beginning", 0, 42).target_index == 0
    assert generate(10, "middle", 0, 42).target_index == 5
    assert generate(10, "end", 0, 42).target_index == 9

def test_exact_match():
    assert exact_match(" VALUE ", "VALUE")
    assert not exact_match("value", "VALUE")


from context_study.datasets.calibrated import (
    generate_calibrated,
)


def test_generators_equivalent():

    for position in ("beginning", "middle", "end"):

        calibrated = generate_calibrated(
            budget=1024,
            position=position,
            repetition=0,
            seed=42,
            count_tokens=len,
            tolerance=64,
        )

        regular = generate(
            length=calibrated.records_count,
            position=position,
            repetition=0,
            seed=42,
        )

        assert regular.expected == calibrated.expected
        assert regular.prompt == calibrated.prompt
        assert regular.target_index == calibrated.target_index