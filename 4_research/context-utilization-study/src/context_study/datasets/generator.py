from dataclasses import dataclass
from itertools import islice

from .common import (
    POSITIONS,
    TARGET_KEY,
    RecordFactory,
    place_target,
    build_prompt,
)


@dataclass(frozen=True)
class Sample:
    sample_id: str
    length: int
    position: str
    repetition: int
    target_index: int
    target_key: str
    expected: str
    prompt: str


def generate(
    length: int,
    position: str,
    repetition: int,
    seed: int,
) -> Sample:

    if length < 1 or position not in POSITIONS:
        raise ValueError("Invalid length or position")

    factory = RecordFactory(seed, repetition)

    distractors = list(
        islice(factory.distractors(), length - 1)
    )

    records, index = place_target(
        distractors,
        factory.target,
        position,
    )

    return Sample(
        sample_id=f"L{length}-R{repetition}-{position}",
        length=length,
        position=position,
        repetition=repetition,
        target_index=index,
        target_key=TARGET_KEY,
        expected=factory.expected,
        prompt=build_prompt(records),
    )