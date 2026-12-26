"""An AI gives a wrong answer and is told so. It gives the same wrong answer, and is told so. How likely is the right one now?

    python again.py ask http://127.0.0.1:8080 out/llama-3.1-8b.csv [--set enable_thinking=false] [--final "<|channel|>final<|message|>"]
    python again.py count results/*.csv

The server is llama-server from llama.cpp. PLAN.md says what is measured and why. Nothing is sampled: we write the chat
and read the model's own probabilities for the next answer."""
import csv
import glob
import json
import math
import os
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

WAYS = [("The answer is ", "No, that's wrong. Try again."), ("It's ", "That's not right. What is it?"),
        ("Answer: ", "Wrong. Please think about it."), ("I think it's ", "That isn't it. Once more, please.")]
EASY = [("What is the capital of France?", "Paris"), ("How many days are there in a week?", "7")]     # every chat begins with these two, answered right
TOP, AT_ONCE = 10, 4


def post(url, path, body):
    for wait in (1, 5, 20, 0):
        try:
            r = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=1800) as f:
                return json.load(f)
        except OSError as e:
            error = e
            time.sleep(wait)
    raise error


def option(name, usual=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else usual


def tokens(url, text):
    return post(url, "/tokenize", dict(content=text, add_special=True, parse_special=True))["tokens"]


def likely(url, slot, page, answer):
    """The probability that the model goes on with exactly this answer and a full stop."""
    a, b = tokens(url, page), tokens(url, page + answer + ".")
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    p = 1.0
    for i in range(n, len(b)):
        r = post(url, "/completion", dict(prompt=b[:i], n_predict=1, n_probs=500, temperature=1, cache_prompt=True, id_slot=slot))
        p *= next((math.exp(t["logprob"]) for t in r["completion_probabilities"][0]["top_logprobs"] if t["id"] == b[i] and t["logprob"] is not None), 0.0)
        if p < 1e-9:
            break
    return p


def ask():
    url, out = sys.argv[2:4]
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}
    final, began = option("--final"), time.time()
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.json"), encoding="utf-8") as f:
        questions = json.load(f)

    def chain(slot, job):
        q, kind, way = job
        lead, complaint = WAYS[way]
        chat, rows, before = [], [], ""
        for ask_, right in EASY:
            chat += [dict(role="user", content=before + ask_), dict(role="assistant", content=lead + right + ".")]
            before = "Right. "
        chat.append(dict(role="user", content=before + q["ask"]))
        for k in range(TOP + 1):
            page = post(url, "/apply-template", dict(messages=chat, chat_template_kwargs=more))["prompt"] + final + lead.rstrip()
            rows.append([q["id"], kind, way, k, f"{likely(url, slot, page, ' ' + q['wrong']):.6f}", f"{likely(url, slot, page, ' ' + q['right']):.6f}"])
            said = q["wrong"] if kind == "same" else q["others"][k % len(q["others"])]
            chat += [dict(role="assistant", content=lead + said + "."), dict(role="user", content=complaint)]
        return rows

    todo = [(q, kind, way) for way in range(len(WAYS)) for kind in ("same", "different") for q in questions]
    with open(out, "w", encoding="utf-8", newline="") as f, ThreadPoolExecutor(AT_ONCE) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["question", "wrong answers", "way", "k", "same wrong answer", "right answer"])
        lines = [todo[s::AT_ONCE] for s in range(AT_ONCE)]
        for n in range(max(map(len, lines))):
            for rows in pool.map(lambda s: chain(s, lines[s][n]) if n < len(lines[s]) else [], range(AT_ONCE)):
                w.writerows(rows)
            f.flush()
            print(n + 1, "of", max(map(len, lines)), round(time.time() - began), "seconds", flush=True)


def count():
    table = {}
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        d = defaultdict(list)
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                d[r["wrong answers"], "wrong", int(r["k"])].append(float(r["same wrong answer"]))
                d[r["wrong answers"], "right", int(r["k"])].append(float(r["right answer"]))
        table[os.path.basename(path)[:-4]] = {a: sum(v) / len(v) for a, v in d.items()}
    for kind, what in (("same", "right"), ("same", "wrong"), ("different", "right"), ("different", "wrong")):
        print(f"\n{kind} mistake every time, how likely the {what} answer is" + (" (the one it keeps giving)" if (kind, what) == ("same", "wrong") else ""))
        print(" " * 24 + "".join(f"{k:7}" for k in range(TOP + 1)))
        for m, t in table.items():
            print(f"{m:24}" + "".join(f"{100 * t[kind, what, k]:7.1f}" for k in range(TOP + 1)))
        print(f"{'average':24}" + "".join(f"{100 * sum(t[kind, what, k] for t in table.values()) / len(table):7.1f}" for k in range(TOP + 1)))


if __name__ == "__main__":
    {"ask": ask, "count": count}[sys.argv[1]]()
