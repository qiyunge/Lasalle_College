from dataclasses import dataclass

from .common import (
    POSITIONS,
    TARGET_KEY,
    PREFIX,
    RecordFactory,
    place_target,
    build_prompt,
)


@dataclass(frozen=True)
class CalibratedSample:
    sample_id: str
    length: int
    position: str
    repetition: int
    target_index: int
    target_key: str
    expected: str
    prompt: str
    measured_tokens: int
    target_token_fraction: float
    target_token_offset: int
    records_count: int


def generate_calibrated(
    budget,
    position,
    repetition,
    seed,
    count_tokens,
    tolerance=24,
):
    if budget < 128 or position not in POSITIONS:
        raise ValueError("Invalid budget or position")

    factory = RecordFactory(seed, repetition)

    distractors = []

    for candidate in factory.distractors():

        trial = distractors + [candidate]

        max_tokens = max(
            count_tokens(
                build_prompt(
                    place_target(
                        trial,
                        factory.target,
                        pos,
                    )[0]
                )
            )
            for pos in POSITIONS
        )

        if max_tokens > budget:
            break

        distractors = trial

    records, index = place_target(
        distractors,
        factory.target,
        position,
    )

    prompt = build_prompt(records)

    measured = count_tokens(prompt)

    if not 0 <= budget - measured <= tolerance:
        raise ValueError(
            f"Cannot calibrate budget {budget}: "
            f"measured {measured}"
        )

    before_target = (
        "\n".join(records[:index]) + "\n"
        if index else ""
    )

    data_tokens = count_tokens("\n".join(records))
    within_data = count_tokens(before_target)

    return CalibratedSample(
        sample_id=f"T{budget}-R{repetition}-{position}",
        length=budget,
        position=position,
        repetition=repetition,
        target_index=index,
        target_key=TARGET_KEY,
        expected=factory.expected,
        prompt=prompt,
        measured_tokens=measured,
        target_token_fraction=(
            within_data / max(data_tokens, 1)
        ),
        target_token_offset=count_tokens(
            PREFIX + before_target
        ),
        records_count=len(records),
    )