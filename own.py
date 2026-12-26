"""The second part: mistakes the AI made itself. Is it better to tell it, or to open a new chat?

    python own.py questions > own-questions.json
    python own.py ask http://127.0.0.1:8080 out/llama-3.1-8b.jsonl [--set enable_thinking=false] [--final "<|channel|>final<|message|>"] [--minutes 200]
    python own.py count own/*.jsonl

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


def questions():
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
    return [q for q in out if int(q["id"].split("-")[1]) <= EACH]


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
                if chat_no >= TOLD or len(said) > TRIES or answer(q, text) == read(q["kind"], q["right"])[0]:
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


def count():
    qs = {q["id"]: q for q in questions()}
    print(f"{'':24} right in a   own        after telling it once          five more tries: right at least once")
    print(f"{'':24} new chat     mistakes   right   the same   a new chat   in this chat   in new chats")
    lines = []
    for path in sorted(p for a in sys.argv[2:] for p in glob.glob(a)):
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(x) for x in f]
        by = {}
        for r in rows:
            q = qs[r["question"]]
            by.setdefault(r["question"], {})[r["chat"]] = [answer(q, t) for t in r["said"]]
        by = {k: v for k, v in by.items() if len(v) == CHATS}                # only questions with all eight chats
        good = {k: read(qs[k]["kind"], qs[k]["right"])[0] for k in by}
        new = [v[c][0] == good[k] for k, v in by.items() for c in range(CHATS)]
        told = [(k, v[c], [v[n][0] == good[k] for n in range(TOLD, CHATS)]) for k, v in by.items() for c in range(TOLD) if v[c][0] != good[k]]
        if not told:
            continue
        mean = lambda x: sum(x) / len(x)
        here = [[good[k] in s[1:n + 2] for k, s, _ in told] for n in range(TRIES)]
        there = [[any(a[:n + 1]) for _, _, a in told] for n in range(TRIES)]
        line = dict(model=os.path.basename(path)[:-6], questions=len(by), new=mean(new), mistakes=len(told), once=mean(here[0]), same=mean([s[1] == s[0] for _, s, _ in told]),
                    fresh=mean([x for _, _, a in told for x in a]), here=[mean(x) for x in here], there=[mean(x) for x in there])
        lines.append(line)
        print(f"{line['model'][:24]:24} {line['new']:7.0%} {len(told):12} {line['once']:9.0%} {line['same']:9.0%} {line['fresh']:12.0%} {line['here'][-1]:13.0%} {line['there'][-1]:14.0%}")
    if len(lines) > 1:
        m = lambda f: sum(map(f, lines)) / len(lines)
        print(f"{'average':24} {m(lambda x: x['new']):7.0%} {'':12} {m(lambda x: x['once']):9.0%} {m(lambda x: x['same']):9.0%} {m(lambda x: x['fresh']):12.0%} "
              f"{m(lambda x: x['here'][-1]):13.0%} {m(lambda x: x['there'][-1]):14.0%}")
        print("in this chat, right within 1 to 5 more tries:", " ".join(f"{m(lambda x: x['here'][n]):.0%}" for n in range(TRIES)))
        print("in new chats, right within 1 to 5 more tries:", " ".join(f"{m(lambda x: x['there'][n]):.0%}" for n in range(TRIES)))


if __name__ == "__main__":
    if sys.argv[1] == "questions":
        print("[\n " + ",\n ".join(json.dumps(q) for q in questions()) + "\n]")
    else:
        dict(ask=ask, count=count)[sys.argv[1]]()
