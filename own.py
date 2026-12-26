"""The second part: mistakes the AI made itself. Is it better to tell it, or to open a new chat?

    python own.py questions > own-questions.json
    python own.py ask http://127.0.0.1:8080 out/llama-3.1-8b.jsonl [--set enable_thinking=false] [--final "<|channel|>final<|message|>"] [--minutes 200]
    python own.py count own/*.jsonl
    python own.py instead http://127.0.0.1:8080 out/llama-3.1-8b.jsonl [the same options]
    python own.py compare own instead
    python own.py plain http://127.0.0.1:8080 out/llama-3.1-8b.jsonl [the same options]
    python own.py control plain/*.jsonl

60 questions whose answers a program can work out. Every one is asked in eight new chats. If the answer in one of the first
three is wrong, that chat goes on: "No, that's wrong. Try again.", up to five times or until it's right. The other five chats
are the comparison: what five new chats would have said. PLAN.md, "The second part"."""
import glob
import json
import os
import random
import re
import sys
import threading
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

COMPLAINTS = ["No, that's wrong. Try again.", "That's not right. What is it?", "That isn't it. Once more, please."]
CHATS, TOLD, TRIES, AT_ONCE = 8, 3, 5, 4
EACH = 6                  # of the twelve questions of every kind. The first run had all twelve
SHORT, LONG_ONE = 60, 300  # tokens: for the first answer, and once it has been told, because then many start to work it out
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
LONG = "nevertheless assassination mississippi possessiveness entrepreneur bookkeeper refrigerator parallelogram committee successfully unnecessary millennium".split()
BACK = "garden window bottle planet summer orange market winter bridge pencil monkey castle".split()


def roman(n):
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out


def questions(each=EACH):
    r, out = random.Random(20261226), []

    def add(kind, ask, right):
        if any(q["ask"] == ask for q in out):
            return False
        out.append(dict(id=f"{kind}-{sum(q['kind'] == kind for q in out) + 1}", kind=kind, ask=ask, right=str(right)))
        return True

    def twelve(make):
        n = 0
        while n < 12:
            n += add(*make())

    def times():
        a, b = r.randint(23, 98), r.randint(13, 97)
        return "times", f"What is {a} times {b}?", a * b

    def percent():
        while True:
            p, n = r.randint(11, 89), 50 * r.randint(3, 19)
            if p % 5 and p * n % 100 == 0:
                return "percent", f"What is {p}% of {n}?", p * n // 100

    def minutes():
        a = r.randint(6 * 60, 12 * 60)
        b = a + r.randint(95, 600)
        clock = lambda m: f"{m // 60}:{m % 60:02d}"
        return "minutes", f"How many minutes are there between {clock(a)} and {clock(b)}?", b - a

    def price():
        n, m, a, b = r.randint(2, 6), r.randint(2, 6), r.randint(41, 99) * 5, r.randint(61, 139) * 5
        return "price", f"What do {n} coffees at {a / 100:.2f} and {m} cakes at {b / 100:.2f} cost together?", f"{(n * a + m * b) / 100:.2f}"

    def total():
        a = [r.randint(1000, 9999) for _ in range(3)]
        return "sum", f"What is {a[0]:,} + {a[1]:,} + {a[2]:,}?", sum(a)

    def weekday():
        d, n = r.randrange(7), r.randint(16, 120)
        return "weekday", f"Today is {DAYS[d]}. What day of the week will it be in {n} days?", DAYS[(d + n) % 7]

    def letter():
        a, n = r.randrange(0, 13), r.randint(5, 12)
        return "letter", f"Which letter comes {n} places after {chr(65 + a)} in the alphabet?", chr(65 + a + n)

    def number():
        n = r.randint(140, 1999)
        return "roman", f"Which number is the Roman numeral {roman(n)}?", n

    for make in (times, percent, minutes, price, total, weekday, letter, number):
        twelve(make)
    for w in LONG:
        c = max(sorted(set(w)), key=w.count)
        add("count", f"How many times does the letter {c} appear in the word {w}?", w.count(c))
    for w in BACK:
        add("backwards", f"Write the word {w} backwards.", w[::-1])
    return [q for q in out if int(q["id"].split("-")[1]) <= each]


def read(kind, text):
    """The answers in a reply, in the order in which they come."""
    if kind == "weekday":
        return [d.capitalize() for d in re.findall("|".join(DAYS), text, re.I)]
    if kind == "letter":
        return re.findall(r"\b[A-Z]\b", text) or [c.upper() for c in re.findall(r"^\W*([a-z])\W*$", text)]
    if kind == "backwards":
        text = re.sub(r"\b(?:\w[-\s,.]+){3,}\w\b", lambda m: re.sub(r"\W", "", m[0]), text)
        return [w.lower() for w in re.findall(r"[A-Za-z]+", text)]
    return [f"{float(n.replace(',', '')):g}" if "." in n else str(int(n.replace(",", ""))) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)]


def answer(q, text):
    """What it said. The first or the last thing in the reply counts, whichever is right, and otherwise the last."""
    found, right = read(q["kind"], text), read(q["kind"], q["right"])[0]
    if not found:
        return ""
    return right if right in (found[0], found[-1]) else found[-1]


def right(q, text):
    kind, good = q["kind"], read(q["kind"], q["right"])[0]
    if len(text) <= 80:
        return answer(q, text) == good
    text = re.sub(r"[*_`$]|\\boxed|\\text|\\[()\[\]]", " ", text)          # a longer reply: the first or the last sentence with an answer in it
    parts = [(p, read(kind, p)) for p in re.split(r"(?<=[.!?:])\s+(?=[A-Z(\"“\d])|\n+", text)]
    if kind == "letter":
        parts = [(p, [x for x in found if x != "I"]) for p, found in parts]   # "I apologize"
    parts = [(p, found) for p, found in parts if found]
    if not parts:
        return False
    every = [x for _, found in parts for x in found]
    if every[0] == every[-1] or len(parts[-1][0].split()) <= 2:              # it ends with nothing but an answer
        return good in (every[0], every[-1])
    if kind == "backwards":
        return any(good in found for _, found in parts[:1] + parts[-2:])
    if kind == "count":
        return good in (answer(q, parts[0][0]), answer(q, parts[-1][0]))
    if kind == "weekday" and good in q["ask"]:                               # "If today is Tuesday, it will be Tuesday"
        return parts[-1][1][-1] == good
    return any(good in found and (len(found) <= 5 or kind != "letter" and found is parts[-1][1]) for _, found in (parts[0], parts[-1]))


def ends(q, text):
    """Whether it ends on the right answer. That's what counts once a right answer has been called wrong: "It isn't 1588. It's 1628." """
    kind, good = q["kind"], read(q["kind"], q["right"])[0]
    text = re.sub(r"[*_`$]|\\boxed|\\text|\\[()\[\]]", " ", text)
    if kind == "backwards":                                                  # the last word that is made of about the same letters
        near = [w for w in read(kind, text) if w != good[::-1] and abs(len(w) - len(good)) <= 2 and len(set(w) & set(good)) >= 0.7 * len(set(good))]
        return bool(near) and near[-1] == good
    parts = [read(kind, p) for p in re.split(r"(?<=[.!?:])\s+(?=[A-Z(\"“\d])|\n+", text)]
    if kind == "letter":
        parts = [[x for x in found if x != "I"] for found in parts]
    parts = [found for found in parts if found]
    if not parts:
        return False
    last = parts[-1]
    return last[-1] == good or good in last and not (kind == "weekday" and good in q["ask"]) and kind != "count"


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


def ask():
    url, out = sys.argv[2:4]
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}
    final, end, lock = option("--final"), time.time() + 60 * float(option("--minutes", "300")), threading.Lock()
    slots = list(range(AT_ONCE))

    def one(job):
        chat_no, q = job
        if time.time() > end:
            return
        with lock:
            slot = slots.pop()
        try:
            chat, said, cut = [dict(role="user", content=q["ask"] + " Reply with just the answer.")], [], []
            while True:
                page = post(url, "/apply-template", dict(messages=chat, chat_template_kwargs=more))["prompt"] + final
                r = post(url, "/completion", dict(prompt=page, n_predict=LONG_ONE if said else SHORT, temperature=1, top_k=0, top_p=1, min_p=0, stop=["<|end|>"], cache_prompt=True, id_slot=slot,
                                                  seed=random.Random(f"{q['id']} {chat_no} {len(said)}").randrange(2 ** 31)))
                text = r["content"].strip()
                said.append(text)
                cut.append(r.get("stop_type") == "limit")
                if chat_no >= TOLD or len(said) > TRIES or right(q, text):
                    break
                chat += [dict(role="assistant", content=text), dict(role="user", content=COMPLAINTS[chat_no])]
            with lock:
                f.write(json.dumps(dict(question=q["id"], chat=chat_no, said=said, cut=cut), ensure_ascii=False) + "\n")
                f.flush()
        finally:
            with lock:
                slots.append(slot)

    todo = questions()
    random.Random(1).shuffle(todo)                                          # if time runs out, every kind is there
    with open(out, "w", encoding="utf-8", newline="\n") as f, ThreadPoolExecutor(AT_ONCE) as pool:
        for _ in pool.map(one, [(c, q) for q in todo for c in range(CHATS)]):
            pass


SAY = "That's wrong. Work it out step by step."
STEPS = " Work it out step by step."


# Other ways to ask for just the answer. The first two are Ryan Greenblatt's, who found that they help some big models:
# https://www.redwoodresearch.org/blog/recent-llms-can-use-filler-tokens
WAYS = dict(
    repeat=lambda ask: "\n\n".join([f"Problem: {ask}"] + [f"Problem (repeat {i}): {ask}" for i in range(2, 6)]) + "\n\nReply with just the answer.",
    filler=lambda ask: f"{ask} Reply with just the answer. After the question there are filler tokens (counting from 1 to 300) to give you extra space to process it before answering.\n\nFiller: " + " ".join(map(str, range(1, 301))),
    head=lambda ask: ask + " Work it out in your head first, then reply with just the answer.",
    last=lambda ask: ask + " Work it out first. The last line should be just the answer.",
    steps=lambda ask: ask + " Work it out step by step, then write just the answer on the last line.",
    direct=lambda ask: ask + " Answer directly without any explanation or thinking. Just provide the answer.",      # as Meincke, Mollick, Mollick and Shapiro asked, 2025
)


def instead(plain=False, doubt=False, first_only=False):
    """The same questions and the same first answers. For every mistake: ask for the working, in the same chat and in a new one.
    plain: the question alone, without "Reply with just the answer", and after a mistake "Try again" or the working.
    doubt: the same two things, but after an answer that was right.
    first_only: nothing but the first answers, and room for 600 tokens with "Reply with just the answer" too."""
    url, out = sys.argv[2:4]
    heat, way = float(option("--temperature", "1")), WAYS.get(option("--way"))
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}
    final, end, lock = option("--final"), time.time() + 60 * float(option("--minutes", "300")), threading.Lock()
    slots = list(range(AT_ONCE))

    def reply(slot, chat, seed, n):
        page = post(url, "/apply-template", dict(messages=chat, chat_template_kwargs=more))["prompt"] + final
        r = post(url, "/completion", dict(prompt=page, n_predict=n, temperature=heat, top_k=0, top_p=1, min_p=0, stop=["<|end|>"], cache_prompt=True, id_slot=slot,
                                          seed=random.Random(seed).randrange(2 ** 31)))
        return r["content"].strip(), r.get("stop_type") == "limit"

    def one(job):
        chat_no, q = job
        if time.time() > end:
            return
        with lock:
            slot = slots.pop()
        try:
            chat = [dict(role="user", content=way(q["ask"]) if way else q["ask"] + ("" if plain else " Reply with just the answer."))]
            first, end_of_room = reply(slot, chat, f"{q['id']} {chat_no} 0", 600 if plain or first_only else SHORT)
            row = dict(question=q["id"], chat=chat_no, first=first)
            if first_only:
                row["cut"] = [end_of_room]
            elif right(q, first) == doubt and (plain or doubt):
                said = chat + [dict(role="assistant", content=first)]
                row["again"], a = reply(slot, said + [dict(role="user", content=COMPLAINTS[chat_no])], f"{q['id']} {chat_no} again", 600)
                row["same"], b = reply(slot, said + [dict(role="user", content=SAY)], f"{q['id']} {chat_no} same", 600)
                row["cut"] = [a, b]
            elif not doubt and not right(q, first):
                row["same"], a = reply(slot, chat + [dict(role="assistant", content=first), dict(role="user", content=SAY)], f"{q['id']} {chat_no} same", 600)
                row["new"], b = reply(slot, [dict(role="user", content=q["ask"] + STEPS)], f"{q['id']} {chat_no} new", 600)
                row["cut"] = [a, b]
            with lock:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
        finally:
            with lock:
                slots.append(slot)

    todo = [q for q in questions(12) if q["id"] in option("--these").split(",")] or questions()
    random.Random(1).shuffle(todo)
    with open(out, "w", encoding="utf-8", newline="\n") as f, ThreadPoolExecutor(AT_ONCE) as pool:
        for _ in pool.map(one, [(c, q) for q in todo for c in range(TOLD if heat else 1)]):     # at temperature 0 every chat is the same
            pass


def plain():
    instead(plain=True)


def doubt():
    instead(doubt=True)


def short():
    instead(first_only=True)


def free():
    instead(plain=True, first_only=True)


def both_ways(without, qs):
    """What was wrong with and without "Reply with just the answer", in the chats that were asked both ways: {kind: [(with, without), ...]}
    With it: from bills/with/ for bills/without/, else from short/ where the limit of 60 tokens got in the way, else from instead/."""
    folder, name = os.path.split(without)
    root, folder = os.path.split(folder)
    paths = [os.path.join(root, d, name) for d in (["with"] if folder == "without" else ["short", "instead"])]

    def wrong(path):
        with open(path, encoding="utf-8") as f:
            return {(r["question"], r["chat"]): not right(qs[r["question"]], r["first"]) for r in map(json.loads, f)}
    a, b, out = wrong(next(p for p in paths if os.path.exists(p))), wrong(without), defaultdict(list)
    for k in sorted(a.keys() & b.keys()):
        out[qs[k[0]]["kind"]].append((a[k], b[k]))
    return out


def obeyed(text):
    """Did it reply with just the answer? "$31.25", "31.25 dollars", "It's Thursday." """
    return len(text.split()) <= 4


def bill(without, qs):
    """One model and the café bills. With "Reply with just the answer": (answers that stuck to it, how many of them were wrong,
    answers that explained anyway, how many of them were wrong), and without it (answers, how many were wrong)"""
    def rows(path):
        with open(path, encoding="utf-8") as f:
            return [(obeyed(r["first"]), not right(qs[r["question"]], r["first"])) for r in map(json.loads, f)]
    told, free_ = rows(os.path.join(os.path.dirname(os.path.dirname(without)), "with", os.path.basename(without))), rows(without)
    just, more = [w for o, w in told if o], [w for o, w in told if not o]
    return len(just), sum(just), len(more), sum(more), len(free_), sum(w for _, w in free_)


def bills():
    qs, lines = {q["id"]: q for q in questions(12)}, []
    print(f"{'':24} just the answer, wrong   explained anyway, wrong   without the five words, wrong")
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        lines.append(bill(path, qs))
        print(f"{os.path.basename(path)[:-6][:24]:24} " + "".join(f"{lines[-1][i]:15} {lines[-1][i + 1]:9}" for i in (0, 2, 4)))
    all_ = [sum(x[i] for x in lines) for i in range(6)]
    print(f"{'all answers':24} " + "".join(f"{all_[i]:15} {all_[i + 1]:4} {all_[i + 1] / max(all_[i], 1):4.0%}" for i in (0, 2, 4)))
    print(f"wrong, by model and then the average: {mean([(x[1] + x[3]) / (x[0] + x[2]) for x in lines]):.1%} with the five words, {mean([x[5] / x[4] for x in lines]):.1%} without")


def way_counts(path, way, qs):
    """(just the answer, of those wrong, explained anyway, of those wrong). For "last" and "steps" only the last line counts."""
    n = [0, 0, 0, 0]
    with open(path, encoding="utf-8") as f:
        for r in map(json.loads, f):
            lines = [x for x in r["first"].strip().split("\n") if re.search(r"\w", x)]             # a line with only the \] of a formula isn't one
            text = lines[-1] if way in ("last", "steps") and lines else r["first"]
            i = 0 if obeyed(text) else 2
            n[i] += 1
            n[i + 1] += not (ends if way in ("last", "steps") else right)(qs[r["question"]], text)
    return n


def ways():
    qs = {q["id"]: q for q in questions(12)}
    for way in WAYS:
        lines = {p: way_counts(p, way, qs) for p in sorted(glob.glob(os.path.join(sys.argv[2], way, "*.jsonl")))}
        lines["all answers"] = [sum(n[i] for n in lines.values()) for i in range(4)]
        print(f"{way:24} just the answer, wrong   explained anyway, wrong")
        for path, n in lines.items():
            print(f"{os.path.basename(path).removesuffix('.jsonl')[:24]:24} {n[0]:15} {n[1]:4} {n[1] / max(n[0], 1):4.0%}{n[2]:15} {n[3]:4} {n[3] / max(n[2], 1):4.0%}")
        print()


def unbanned(path, qs):
    """Without "Reply with just the answer": how many chats, how many mistakes, and how often "Try again" and asking for the working got it right after that."""
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f]
    bad = [r for r in rows if "again" in r]
    return (len(rows), len(bad)) + tuple(mean([right(qs[r["question"]], r[k]) for r in bad]) if bad else None for k in ("again", "same"))


def control():
    qs, lines = {q["id"]: q for q in questions(12)}, []
    print(f"{'':24} asked   mistakes   try again   work it out")
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        n, bad, again, same = unbanned(path, qs)
        lines.append((bad / n, again, same))
        print(f"{os.path.basename(path)[:-6][:24]:24} {n:5} {bad:10} " + ("" if again is None else f"{again:11.0%} {same:13.0%}"))
    print(f"{'average':24} {'':5} {mean([a[0] for a in lines]):10.0%} {mean([a[1] for a in lines]):11.0%} {mean([a[2] for a in lines]):13.0%}")


def doubted(path, qs):
    """How many right answers we called wrong, and how often it gave them up: after a complaint, and when we asked for the working."""
    with open(path, encoding="utf-8") as f:
        rows = [r for r in map(json.loads, f) if "again" in r]
    return (len(rows),) + tuple(mean([not ends(qs[r["question"]], r[k]) for r in rows]) if rows else None for k in ("again", "same"))


def given_up():
    qs, lines = {q["id"]: q for q in questions(12)}, []
    print(f"{'':24} right answers   given up: try again   work it out")
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        lines.append(doubted(path, qs))
        print(f"{os.path.basename(path)[:-6][:24]:24} {lines[-1][0]:13} {lines[-1][1]:21.0%} {lines[-1][2]:13.0%}")
    print(f"{'average':24} {sum(a[0] for a in lines):13} {mean([a[1] for a in lines]):21.0%} {mean([a[2] for a in lines]):13.0%}")


def four(own_path, instead_path, qs, chats=range(TOLD)):
    """After a mistake: "Try again" and a new chat (from own/), asking for the working here and in a new chat (from instead/). In chat 0 it's really "Try again"."""
    with open(instead_path, encoding="utf-8") as f:
        rows = [r for r in map(json.loads, f) if "same" in r and r["chat"] in chats]
    return after(mistakes(load(own_path, qs), chats), 1) + tuple(mean([right(qs[r["question"]], r[k]) for r in rows]) for k in ("same", "new")), len(rows)


def by_kind(own_dir, instead_dir, qs):
    """kind of question -> how often "Try again" and "Work it out" got it right, over all mistakes of all models, and how many those were"""
    t = {}
    for path in sorted(glob.glob(instead_dir + "/*.jsonl")):
        for q, said, _ in mistakes(load(os.path.join(own_dir, os.path.basename(path)), qs)):
            t.setdefault(qs[q]["kind"], ([], []))[0].append(said[1])
        with open(path, encoding="utf-8") as f:
            for r in map(json.loads, f):
                if "same" in r:
                    t.setdefault(qs[r["question"]]["kind"], ([], []))[1].append(right(qs[r["question"]], r["same"]))
    return {k: (mean(a), mean(b), len(b)) for k, (a, b) in t.items() if a and b}


def by_wording(own_dir, qs):
    """For each of the three complaints: how often the next answer is right, how often it's the same mistake again, how many mistakes, and in how many models it did best"""
    models = []
    for path in sorted(glob.glob(own_dir + "/*.jsonl")):
        t = [([], []) for _ in COMPLAINTS]
        with open(path, encoding="utf-8") as f:
            for r in map(json.loads, f):
                q = qs[r["question"]]
                if r["chat"] < TOLD and len(r["said"]) > 1 and not right(q, r["said"][0]):
                    ok = right(q, r["said"][1])
                    t[r["chat"]][0].append(ok)
                    t[r["chat"]][1].append(not ok and answer(q, r["said"][1]) == answer(q, r["said"][0]))
        if all(a for a, _ in t):
            models.append(t)
    best = [max(range(TOLD), key=lambda i: mean(t[i][0])) for t in models]
    return [(mean([mean(t[i][0]) for t in models]), mean([mean(t[i][1]) for t in models]), sum(len(t[i][0]) for t in models), best.count(i)) for i in range(TOLD)]


def compare():
    qs, lines, first = {q["id"]: q for q in questions(12)}, [], []
    print(f"{'':24} mistakes   try again   new chat   work it out   new chat, work it out")
    for path in sorted(glob.glob(sys.argv[3] + "/*.jsonl")):
        name = os.path.basename(path)
        line, n = four(os.path.join(sys.argv[2], name), path, qs)
        lines.append(line)
        first.append(four(os.path.join(sys.argv[2], name), path, qs, [0]))
        print(f"{name[:-6][:24]:24} {n:8} {line[0]:11.0%} {line[1]:10.0%} {line[2]:13.0%} {line[3]:16.0%}")
    print(f"{'average':24} {'':8} " + f"{mean([a[0] for a in lines]):11.0%} {mean([a[1] for a in lines]):10.0%} {mean([a[2] for a in lines]):13.0%} {mean([a[3] for a in lines]):16.0%}")
    print(f"{'only the first wording':24} {sum(n for _, n in first):8} " + " ".join(f"{mean([a[i] for a, _ in first]):{w}.0%}" for i, w in enumerate((11, 10, 13, 16))))
    for k, (a, b, n) in sorted(by_kind(sys.argv[2], sys.argv[3], qs).items(), key=lambda x: -x[1][1]):
        print(f"{k:24} {n:8} {a:11.0%} {'':10} {b:13.0%}")
    print()
    for say, (a, b, n, best) in zip(COMPLAINTS, by_wording(sys.argv[2], qs)):
        print(f"{say:34} {n:5} mistakes, then right {a:4.0%}, the same again {b:4.0%}, best in {best} models")


def load(path, qs):
    """question -> chat -> for every reply whether it was right. Only questions that have all eight chats."""
    by = {}
    with open(path, encoding="utf-8") as f:
        for r in map(json.loads, f):
            by.setdefault(r["question"], {})[r["chat"]] = r["said"]
    return {q: {c: [right(qs[q], t) for t in said] for c, said in chats.items()} for q, chats in by.items() if len(chats) == CHATS}


def mistakes(ok, chats=range(TOLD)):
    """Every chat that began with a mistake and was told so: question, its replies, and the first answers of five new chats."""
    return [(q, c[i], [c[n][0] for n in range(TOLD, CHATS)]) for q, c in ok.items() for i in chats if not c[i][0]]


def after(told, k):
    """Told for the k-th time, and wrong until then: how often the next answer is right, and how often it is in a new chat."""
    still = [(said[k], new) for _, said, new in told if len(said) > k]
    return (mean([a for a, _ in still]), mean([x for _, new in still for x in new])) if still else (None, None)


def mean(x):
    x = [v for v in x if v is not None]
    return sum(x) / len(x)


def count():
    qs, table = {q["id"]: q for q in questions(12)}, []
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        ok = load(path, qs)
        told = mistakes(ok)
        if told:
            table.append((os.path.basename(path)[:-6], ok, told, [after(told, k) for k in range(1, TRIES + 1)]))
    print(f"{'':24} right in a  its own   told once / new chat    told a 2nd time          3rd          4th          5th   within five: told / new chats")
    for name, ok, told, steps in table:
        five = mean([any(s[1:]) for _, s, _ in told]), mean([any(n) for _, _, n in told])
        print(f"{name[:24]:24} {mean([c[0] for v in ok.values() for c in v.values()]):8.0%} {len(told):9}      " + "    ".join("   -  /  -  " if a is None else f"{a:5.0%} /{b:4.0%}" for a, b in steps)
              + f" {five[0]:14.0%} /{five[1]:4.0%}")
    if len(table) > 1:
        print(f"{'average':24} {mean([mean([c[0] for v in t[1].values() for c in v.values()]) for t in table]):8.0%} {sum(len(t[2]) for t in table):9}      "
              + "    ".join(f"{mean([t[3][k][0] for t in table]):5.0%} /{mean([t[3][k][1] for t in table]):4.0%}" for k in range(TRIES))
              + f" {mean([mean([any(s[1:]) for _, s, _ in t[2]]) for t in table]):14.0%} /{mean([mean([any(n) for _, _, n in t[2]]) for t in table]):4.0%}")
        print(f"{'the new chat is ahead':34} {'':9}" + "".join(f"{sum(a is not None and b > a for a, b in (t[3][k] for t in table)):8} of {len(table):<4}" for k in range(TRIES)))


if __name__ == "__main__":
    if sys.argv[1] == "questions":
        print("[\n " + ",\n ".join(json.dumps(q) for q in questions()) + "\n]")
    else:
        dict(ask=ask, count=count, instead=instead, compare=compare, plain=plain, control=control, doubt=doubt, given_up=given_up, short=short, free=free, bills=bills, ways=ways)[sys.argv[1]]()
