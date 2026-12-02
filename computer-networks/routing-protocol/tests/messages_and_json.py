"""Compares the JSON of src/services/message.c with the json module of Python, in both directions.

python3 tests/messages_and_json.py build/messages
"""

from __future__ import annotations

import json
import random
import subprocess
import sys

ALPHABET = 'ab"\\/{}[]:,\n\t\x01\x7f áç€🦫'


def message(payload: str, time_to_live: int = 32) -> dict[str, object]:
    header = {"destination_router_id": "6", "origin_router_id": "1", "type": "MESSAGE_DATA"}
    return {"header": {**header, "time_to_live": time_to_live}, "payload": payload}


def ask(program: str, texts: list[str]) -> list[str]:
    result = subprocess.run([program, "answer"], input="\0".join(texts).encode(), capture_output=True, check=True)
    return result.stdout.decode().split("\0")[:-1]


def main() -> int:
    program = sys.argv[1]
    choose = random.Random(89)
    messages = [message("".join(choose.choices(ALPHABET, k=choose.randrange(40))), i % 1000) for i in range(2000)]
    # As Python writes them, with and without \\uXXXX for what is not ASCII, and with other spaces and another order.
    texts = [
        json.dumps(
            item if i % 2 else dict(reversed(item.items())),
            ensure_ascii=i % 3 == 0,
            indent=None if i % 5 else 3,
        )
        for i, item in enumerate(messages)
    ]
    wrong = sum(json.loads(answer) != item for answer, item in zip(ask(program, texts), messages, strict=True))
    print(f"{wrong} of {len(messages)} random messages changed on the way through the program and back")

    good = json.dumps(message("oi"))
    refused = [
        "",
        "oi",
        "[]",
        "{}",
        good + good,
        good.replace('"oi"', '"oi'),
        good.replace('"oi"', "7"),
        good.replace('"oi"', '"\\u12"'),
        good.replace('"oi"', '"\\u0000"'),
        good.replace('"oi"', '"\\ud800"'),
        good.replace('"oi"', '"\\udc00\\ud800"'),
        good.replace('"oi"', '"\\x41"'),
        good.replace('"oi"', '"a\nb"'),
        good.replace("32", "-1"),
        good.replace("32", "1000000"),
        good.replace("32", '"32"'),
        good.replace('"payload"', '"cargo"'),
        good.replace('"payload": "oi"', '"payload": "oi", "payload": "oi"'),
        good.replace(', "time_to_live": 32', ""),
        good.replace('"header"', '"header": {"type": "x"}, "header"'),
    ]
    accepted = [text for text, answer in zip(refused, ask(program, refused), strict=True) if answer != "refused"]
    print(f"{len(accepted)} of {len(refused)} wrong messages were accepted", *accepted)
    return 1 if wrong or accepted else 0


if __name__ == "__main__":
    sys.exit(main())
