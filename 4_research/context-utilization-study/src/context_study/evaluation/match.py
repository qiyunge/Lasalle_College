import re


def exact_match(predicted: str, expected: str) -> bool:
    return predicted.strip() == expected


def retrieval_match(response: str, expected: str) -> bool:
    pattern = rf"(?<![A-Za-z0-9]){re.escape(expected)}(?![A-Za-z0-9])"
    return bool(re.search(pattern, response))
