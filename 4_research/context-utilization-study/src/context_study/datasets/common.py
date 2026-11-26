import random
import string

POSITIONS = ("beginning", "middle", "end")

TARGET_KEY = "TARGET_KEY"

PREFIX = (
    f"Retrieve the value associated with {TARGET_KEY} "
    "from the records below. "
    "Return ONLY the exact value, without explanation.\n\n"
)

SUFFIX = "\n\nAnswer:"



class RecordFactory:

    def __init__(self, seed: int, repetition: int):
        self.rng = random.Random(f"{seed}:{repetition}")
        self.alphabet = string.ascii_uppercase + string.digits

        self.target_key = "TARGET_KEY"
        self.expected = self._token(12)
        self.target = f"{self.target_key}: {self.expected}"

    def _token(self, n: int) -> str:
        return "".join(
            self.rng.choices(self.alphabet, k=n)
        )

    def distractors(self):
        i = 0

        while True:
            key = f"KEY_{i:05d}"
            value = self._token(12)

            yield f"{key}: {value}"

            i += 1

def place_target(
    distractors: list[str],
    target: str,
    position: str,
) -> tuple[list[str], int]:

    n = len(distractors)

    index = {
        "beginning": 0,
        "middle": (n + 1) // 2,
        "end": n,
    }[position]

    records = distractors.copy()
    records.insert(index, target)

    return records, index


def build_prompt(records: list[str]) -> str:
    return PREFIX + "\n".join(records) + SUFFIX