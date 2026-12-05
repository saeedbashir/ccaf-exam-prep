"""Build the site and the generated docs from data/.

data/traps.json     -> index.html (var DATA), study/00-concept-map.md, study/02-traps.md
data/questions.json -> mock.html (var QS)

Run from anywhere: python3 tools/build.py
"""
import collections
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://saeedbashir.github.io/ccaf-exam-prep/"
WEIGHT = {1: 27, 2: 18, 3: 20, 4: 20, 5: 15}


def inject(path, pattern, replacement):
    text = path.read_text()
    new, n = re.subn(pattern, lambda _: replacement, text, count=1, flags=re.M | re.S)
    if n != 1:
        raise SystemExit(f"{path.name}: data marker not found")
    path.write_text(new)


def by_task(traps):
    tasks = collections.OrderedDict()
    for lesson in traps:
        tasks.setdefault(lesson["code"], []).append(lesson)
    return tasks


def concept_map(traps):
    out = ["# Concept map: all 30 tasks", "",
           "Every task statement in the exam guide on one line: what it is about and the ideas the exam checks. "
           "Use it as a last read before the exam, or to find which task a mock question was testing. Each task links to its traps.", ""]
    domain = 0
    for code, lessons in by_task(traps).items():
        first = lessons[0]
        if first["d"] != domain:
            domain = first["d"]
            out += ["", f"## Domain {domain}: {first['dn']} ({WEIGHT[domain]}%)", "", "| Task | Topic | Key ideas |", "|---|---|---|"]
        ideas = " · ".join(s for lesson in lessons for s in lesson["s"])
        out.append(f"| **[{code}](02-traps.md#{code.replace('.', '')})** | {first['t']} | {ideas} |")
    out += ["", "[← Study guide](README.md)", ""]
    return "\n".join(out)


def fold(summary, body):
    return ["<details><summary>" + summary.replace("<", "&lt;") + "</summary>", "", body, "", "</details>", ""]


def trap_list(traps):
    out = ["# All 200 traps", "",
           "Each trap is a wrong belief that shows up as a tempting answer. Read the belief, decide why it is wrong, "
           f"then open it to check. The same traps are on the [interactive page]({SITE}), which also tracks your progress.", ""]
    domain = 0
    for code, lessons in by_task(traps).items():
        if lessons[0]["d"] != domain:
            domain = lessons[0]["d"]
            out += ["", f"## Domain {domain}: {lessons[0]['dn']} ({WEIGHT[domain]}%)", ""]
        out += [f'<a id="{code.replace(".", "")}"></a>', "", f"### {code} {lessons[0]['t']}", ""]
        for lesson in lessons:
            if lesson is not lessons[0]:
                out += [f"**Part 2: {lesson['t']}**", ""]
            tips = collections.defaultdict(list)
            for section, tip in lesson.get("e", []):
                tips[section].append(tip)
            sections_with_traps = {t[0] for t in lesson["x"]}
            for t in lesson["x"]:
                body = t[2] + "".join(f"\n\n**On the exam:** {tip}" for tip in tips.get(t[0], []))
                out += fold(t[1], body)
            for section, items in tips.items():  # tips for subtopics that have no trap card
                if section not in sections_with_traps:
                    out += [f"> **On the exam:** {tip}" for tip in items] + [""]
            for t in lesson.get("g", []):
                out += fold(t[0], t[1])
            out += [f"> **Note:** {n}" for n in lesson.get("gn", [])] + ([""] if lesson.get("gn") else [])
            if lesson.get("ged"):
                out += [f"> **The sources disagree here:** {lesson['ged']}", ""]
            if lesson.get("gx"):
                out += ["<details><summary><b>What the exam tests here</b></summary>", ""]
                for line in (ln.strip() for ln in lesson["gx"].split("\n")):
                    if not line:
                        continue
                    heading = len(line) < 70 and not re.search(r"[.!?:]$", line) and " · " not in line
                    out += [f"**{line}**" if heading else line, ""]
                out += ["</details>", ""]
    out += ["", "[← Study guide](README.md)", ""]
    return "\n".join(out)


def main():
    traps = json.loads((ROOT / "data/traps.json").read_text())
    questions = json.loads((ROOT / "data/questions.json").read_text())
    inject(ROOT / "index.html", r"^var DATA = .*?;$", "var DATA = " + json.dumps(traps, ensure_ascii=False) + ";")
    inject(ROOT / "mock.html", r"var QS = /\*QS\*/\[.*?\];\n", "var QS = /*QS*/" + json.dumps(questions, ensure_ascii=False) + ";\n")
    (ROOT / "study/00-concept-map.md").write_text(concept_map(traps))
    (ROOT / "study/02-traps.md").write_text(trap_list(traps))
    n = sum(len(t["x"]) + len(t.get("g", [])) for t in traps)
    print(f"built: {len(traps)} lessons, {n} traps, {len(questions)} questions")


if __name__ == "__main__":
    main()
