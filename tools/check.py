"""Integrity checks for the data, the generated files and the docs. Exits non-zero on any problem.

Run after tools/build.py: python3 tools/check.py
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build  # noqa: E402

ROOT = build.ROOT
WEIGHT = {1: 16, 2: 11, 3: 12, 4: 12, 5: 9}  # questions per domain in a 60-question mock
SCENARIOS = {"Customer support agent", "Code generation with Claude Code", "Multi-agent research system",
             "Developer productivity tools", "Claude Code in CI/CD", "Structured data extraction"}
problems = []


def bad(msg):
    problems.append(msg)


traps = json.loads((ROOT / "data/traps.json").read_text())
questions = json.loads((ROOT / "data/questions.json").read_text())

# Traps
codes = {lesson["code"] for lesson in traps}
if len(codes) != 30:
    bad(f"expected 30 task statements, found {len(codes)}")
for lesson in traps:
    for section, _ in lesson.get("e", []):
        if not 1 <= section <= len(lesson["s"]):
            bad(f"{lesson['code']}: exam tip points at missing subtopic {section}")
    for t in lesson["x"]:
        if len(t) != 3 or not t[1].strip() or not t[2].strip():
            bad(f"{lesson['code']}: malformed trap {t[:1]}")

# Questions
ids = set()
for q in questions:
    qid = q.get("id")
    if qid in ids:
        bad(f"duplicate question id {qid}")
    ids.add(qid)
    if q.get("code") not in codes:
        bad(f"{qid}: unknown task {q.get('code')}")
    if q.get("sc") not in SCENARIOS:
        bad(f"{qid}: unknown scenario {q.get('sc')}")
    o, ow = q.get("o", []), q.get("ow", [])
    if len(o) != 4 or len(set(o)) != 4:
        bad(f"{qid}: needs 4 different options")
    if len(ow) != 4 or ow[0] != "" or not all(ow[1:]) or not q.get("w"):
        bad(f"{qid}: needs an explanation for the answer and each wrong option")
    lengths = [len(x) for x in o]
    if lengths and max(lengths) - min(lengths) > 20:
        bad(f"{qid}: option lengths differ by {max(lengths) - min(lengths)} characters")

# The right answer must not be guessable from length, in either direction.
def correct_share(pick):
    """Among questions with a single longest (or shortest) option, how often that option is the right one."""
    lengths = [(sorted(map(len, q["o"])), len(q["o"][0])) for q in questions]
    i, j = (-1, -2) if pick == "longest" else (0, 1)
    single = [(s, c) for s, c in lengths if s[i] != s[j]]
    return sum(1 for s, c in single if c == s[i]) / max(1, len(single))


share = correct_share("longest")
for pick in ("longest", "shortest"):
    if not 0.18 <= correct_share(pick) <= 0.32:
        bad(f"correct option is the single {pick} in {correct_share(pick):.0%} of questions (expected about 25%)")


# Fixed mocks, mirroring fixedSet/thirdSet in mock.html
def ordered(d):
    pool = [q for q in questions if q["d"] == d]
    return sorted(pool, key=lambda q: ([int(x) for x in q["code"].split(".")], q["id"]))


def fixed(half):
    out = []
    for d, w in WEIGHT.items():
        mine = [q for i, q in enumerate(ordered(d)) if i % 2 == half]
        w = min(w, len(mine))
        out += [mine[k * len(mine) // w] for k in range(w)]
    return out


def third(used):
    out = []
    for d, w in WEIGHT.items():
        pool = ordered(d)
        left = [q for q in pool if q["id"] not in used]
        rest = [q for q in pool if q["id"] in used]
        need = max(0, w - len(left))
        out += left[:w] + [rest[k * len(rest) // need] for k in range(need)]
    return out


a, b = fixed(0), fixed(1)
c = third({q["id"] for q in a + b})
for name, s in (("A", a), ("B", b), ("C", c)):
    if len(s) != 60 or len({q["id"] for q in s}) != 60:
        bad(f"Mock {name} is not 60 different questions")
for name, s in (("A", a), ("B", b)):
    missing = codes - {q["code"] for q in s}
    if missing:
        bad(f"Mock {name} misses tasks {sorted(missing)}")
if {q["id"] for q in a} & {q["id"] for q in b}:
    bad("Mock A and Mock B overlap")
if ids - {q["id"] for q in a + b + c}:
    bad(f"questions in no fixed mock: {sorted(ids - {q['id'] for q in a + b + c})}")

# Generated files are up to date
if (ROOT / "study/00-concept-map.md").read_text() != build.concept_map(traps):
    bad("study/00-concept-map.md is stale: run tools/build.py")
if (ROOT / "study/02-traps.md").read_text() != build.trap_list(traps):
    bad("study/02-traps.md is stale: run tools/build.py")
if "var DATA = " + json.dumps(traps, ensure_ascii=False) + ";" not in (ROOT / "index.html").read_text():
    bad("index.html data is stale: run tools/build.py")
if "var QS = /*QS*/" + json.dumps(questions, ensure_ascii=False) + ";" not in (ROOT / "mock.html").read_text():
    bad("mock.html data is stale: run tools/build.py")

# Internal Markdown links and anchors
docs = list(ROOT.glob("*.md")) + list(ROOT.glob("study/*.md")) + list(ROOT.glob("resources/*.md"))
for doc in docs:
    for target in re.findall(r"\]\(([^)\s]+)\)", doc.read_text()):
        if re.match(r"[a-z]+:", target):
            continue
        path, _, anchor = target.partition("#")
        dest = (doc.parent / path).resolve() if path else doc
        if not dest.exists():
            bad(f"{doc.relative_to(ROOT)}: broken link {target}")
        elif anchor and dest.suffix == ".md":
            text = dest.read_text()
            heads = {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-") for h in re.findall(r"^#+ (.*)$", text, re.M)}
            if anchor not in heads | set(re.findall(r'<a id="([^"]+)"', text)):
                bad(f"{doc.relative_to(ROOT)}: broken anchor {target}")

n_traps = sum(len(t["x"]) + len(t.get("g", [])) for t in traps)
print(f"{len(traps)} lessons, {n_traps} traps, {len(questions)} questions; correct is longest {share:.0%}, shortest {correct_share('shortest'):.0%}")
if problems:
    print("\n".join("FAIL " + p for p in problems))
    sys.exit(1)
print("all checks passed")
