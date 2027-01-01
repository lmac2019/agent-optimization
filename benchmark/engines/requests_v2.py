"""Generate the matched Standard v2 streaming request payloads without a server."""

import hashlib
import json
import random

MODEL_ID = "phase2-qwen"
ENGINES = ("llama", "seppia")
SIZES = ("short", "5K", "16K", "32K")
STARTS = tuple((pair, engine) for pair in range(1, 7) for engine in ENGINES[::1 if pair % 2 else -1])
BANDS = {"short": (1, 256), "5K": (4300, 6500), "16K": (13000, 19000), "32K": (27000, 37000)}
ROWS = {"5K": 170, "16K": 520, "32K": 1040}


def req_data(messages, max_tokens):
    return {"model": MODEL_ID, "messages": messages, "max_tokens": max_tokens, "temperature": 0,
            "seed": 91, "reasoning_effort": "off", "chat_template_kwargs": {"enable_thinking": False}}


def user(text):
    return [{"role": "user", "content": text}]


def payload_hash(payload):
    return hashlib.sha256(json.dumps(payload, ensure_ascii=True).encode()).hexdigest()


def size_order(pair):
    # Every length starts a session. Short and 32K each start two matched pairs.
    shift = (0, 1, 2, 3, 0, 3)[pair - 1]
    return SIZES[shift:] + SIZES[:shift]


def score_case(pair, size):
    prefix = f"Record group {pair:02d}-{size}. "
    if size == "short":
        values = [f"Z{(index * 13 + pair * 17) % 97:02d}" for index in range(20)]
        prompt = (prefix + "Copy the 20 inventory codes in order, separated by commas. "
                  "Return only the codes. Inventory: " + " | ".join(values))
        return req_data(user(prompt), 100), values
    size_index = SIZES.index(size)
    count = ROWS[size]
    target = (count * (pair + 1)) // 8
    expected = f"MERLIN-{7000 + pair * 10 + size_index}"
    rng = random.Random(1921 + 100 * pair + size_index)
    rows = [f"sensor {index:04}: a={rng.randrange(10, 10000)}; b={rng.randrange(10, 10000)}; "
            f"c={rng.randrange(10, 10000)}; code={expected if index == target else 'NONE'}"
            for index in range(count)]
    question = f"Return only the code value of sensor {target:04} from the records below."
    return req_data(user(prefix + question + "\n" + "\n".join(rows)), 16), expected


def workload():
    return [
        {"pair": pair, "engine": engine,
         "requests": [{"size": size, "condition": condition,
                       "payload_sha256": payload_hash(stream_payload(pair, size)[0])}
                      for size in size_order(pair) for condition in ("fresh", "warm")]}
        for pair, engine in STARTS
    ]


def stream_payload(pair, size):
    payload, expected = score_case(pair, size)
    payload.update(stream=True, stream_options={"include_usage": True})
    return payload, expected
