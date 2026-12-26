"""The numbers and the chats for the page: python page.py > page.json

results/*.csv is the first part, own/*.jsonl the second, instead/*.jsonl the last, plain/*.jsonl the control, short/*.jsonl the first answers with the same room, bills/ the café bills, ways/ other ways to ask, doubt/*.jsonl the right answers we called wrong, own-first-run/*.jsonl the run we stopped (PLAN.md says why).
Every average is taken per model first and then over the models."""
import csv
import glob
import json
import os
import random
import sys
from collections import defaultdict

import own

SHOWN = 12              # of every model's questions, drawn by lot
OURS = [("own/phi-4-mini.jsonl", "price-2"), ("own-first-run/smollm3-3b.jsonl", "backwards-12")]     # and the two in our posts
mean = lambda v: sum(v) / len(v)
per_cent = lambda v: round(100 * mean(v), 4)
with open("models.json", encoding="utf-8") as f:
    NAMES = {m["file"]: m["name"] for m in json.load(f)}


def first_part():
    lines = defaultdict(list)
    files = sorted(glob.glob("results/*.csv"))
    for path in files:
        d = defaultdict(list)
        with open(path, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                d[r["wrong answers"], "right", int(r["k"])].append(float(r["right answer"]))
                d[r["wrong answers"], "wrong", int(r["k"])].append(float(r["same wrong answer"]))
        for k, v in d.items():
            lines[k].append(mean(v))
    return dict(models=len(files), right=[per_cent(lines["same", "right", k]) for k in range(11)],
                wrong=[per_cent(lines["same", "wrong", k]) for k in range(11)], different=[per_cent(lines["different", "right", k]) for k in range(11)])


def chats(path):
    """question -> chat -> what it said, for the questions that have all eight chats"""
    by = defaultdict(dict)
    with open(path, encoding="utf-8") as f:
        for r in map(json.loads, f):
            by[r["question"]][r["chat"]] = r
    return {q: c for q, c in by.items() if len(c) == own.CHATS}


def second_part(questions):
    files = [own.mistakes(own.load(p, questions)) for p in sorted(glob.glob("own/*.jsonl"))]
    steps = [[own.after(told, k) for told in files] for k in range(1, own.TRIES + 1)]
    return dict(models=len(files), mistakes=sum(map(len, files)), words=[[round(100 * a, 4), round(100 * b, 4), best] for a, b, _, best in own.by_wording("own", questions)], told=[round(100 * own.mean([a for a, _ in s]), 4) for s in steps],
                new=[round(100 * own.mean([b for _, b in s]), 4) for s in steps], ahead=[sum(a is not None and b > a for a, b in s) for s in steps])


def last_part(questions):
    """Only the chats with "No, that's wrong. Try again.", so that all four are about the same mistakes. By kind of question it's all three wordings."""
    lines = [own.four("own/" + os.path.basename(p), p, questions, [0]) for p in sorted(glob.glob("instead/*.jsonl"))]
    return dict(models=len(lines), mistakes=sum(n for _, n in lines), four=[round(100 * own.mean([a[i] for a, _ in lines]), 4) for i in range(4)],
                kinds={k: [round(100 * a, 4), round(100 * b, 4)] for k, (a, b, _) in own.by_kind("own", "instead", questions).items()})


def control(questions):
    """The same models with and without "Reply with just the answer": how often the first answer in a chat is wrong, then "Try again" and the working"""
    lines = []
    for path in sorted(glob.glob("plain/*.jsonl")):
        _, bad, again, same = own.unbanned(path, questions)
        kinds = own.both_ways(path, questions)
        lines.append([mean([x[i] for v in kinds.values() for x in v]) for i in (0, 1)] + [again, same, bad])
    return dict(models=len(lines), mistakes=sum(x[4] for x in lines), wrong=[round(100 * own.mean([x[i] for x in lines]), 4) for i in (0, 1)],
                right=[round(100 * own.mean([x[i] for x in lines]), 4) for i in (2, 3)]) if lines else {}


def bills_part(questions):
    """Twelve café bills. With "Reply with just the answer": how many of the answers that stuck to it are wrong, and how many of those that explained anyway. And without it.
    Here all answers are counted together, because some models never stuck to it."""
    lines = [own.bill(p, questions) for p in sorted(glob.glob("bills/without/*.jsonl"))]
    n = [sum(x[i] for x in lines) for i in range(6)]
    return dict(models=len(lines), answers=[n[0], n[2], n[4]], count=[n[1], n[3], n[5]], wrong=[round(100 * n[i + 1] / n[i], 4) for i in (0, 2, 4)]) if lines else {}


def ways_part(questions):
    """Other ways to ask for just the answer, the same bills: how many of the answers that were nothing else are wrong, and how many of all"""
    out = {}
    for way in own.WAYS:
        lines = [own.way_counts(p, way, questions) for p in sorted(glob.glob(f"ways/{way}/*.jsonl"))]
        n = [sum(x[i] for x in lines) for i in range(4)]
        if lines:
            out[way] = dict(models=len(lines), short=round(100 * n[1] / n[0], 4), all=round(100 * (n[1] + n[3]) / (n[0] + n[2]), 4))
    return out


def doubted_part(questions):
    """The right answers we called wrong: how often they were given up, after a complaint and when we asked for the working"""
    lines = [own.doubted(p, questions) for p in sorted(glob.glob("doubt/*.jsonl"))]
    return dict(models=len(lines), answers=sum(a[0] for a in lines), given=[round(100 * own.mean([a[i] for a in lines]), 4) for i in (1, 2)]) if lines else {}


def working(path):
    """(question, chat) -> what it said when we asked for the working"""
    path = ("instead-castle/" if "first-run" in path else "instead/") + os.path.basename(path)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {(r["question"], r["chat"]): r for r in map(json.loads, f) if "same" in r}


def game(questions):
    """Chats that begin with a mistake. First the told ones, because only those go on."""
    def item(path, q, c, work={}):
        def worked(i):
            r = work.get((q, i))
            return [r["same"] + (" …" if r["cut"][0] else ""), int(own.right(questions[q], r["same"]))] if r and r["first"] == c[i]["said"][0] else 0
        def one(i):
            r = c[i]
            cut = r.get("cut") or [len(x) > 200 for x in r["said"]]          # the first run didn't write down where we cut
            return [[x + (" …" if e else ""), int(own.right(questions[q], x))] for x, e in zip(r["said"], cut)]
        all_ = [one(i) for i in range(own.CHATS)]
        start = next((i for i in range(own.TOLD) if not all_[i][0][1]), None)
        if start is None:
            return None
        order = [start] + [i for i in range(own.CHATS) if i != start]
        return dict(model=NAMES[os.path.basename(path)[:-6]], ask=questions[q]["ask"], right=questions[q]["right"],
                    chats=[dict(say=own.COMPLAINTS[i] if i < own.TOLD else "", said=all_[i], work=worked(i)) for i in order])
    r, out = random.Random(5), []
    for path in sorted(glob.glob("own/*.jsonl")):
        work = working(path)
        items = [x for x in (item(path, q, c, work) for q, c in sorted(chats(path).items())) if x]
        out += r.sample(items, min(SHOWN, len(items)))
    r.shuffle(out)
    first = [item(path, q, chats(path)[q], working(path)) for path, q in OURS]
    return first + [x for x in out if x not in first]


if __name__ == "__main__":
    questions = {q["id"]: q for q in own.questions(12)}
    json.dump(dict(again=first_part(), own=second_part(questions), last=last_part(questions), plain=control(questions), bills=bills_part(questions), ways=ways_part(questions), doubt=doubted_part(questions), game=game(questions)), sys.stdout, ensure_ascii=False, separators=(",", ":"))
