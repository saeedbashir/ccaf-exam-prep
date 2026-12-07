# CCAF Exam Prep (964/1000)

<a href="https://www.credly.com/badges/93cc6490-7f2b-4647-8882-9f5afe8aac34"><img src="assets/ccaf-badge.png" alt="Claude Certified Architect – Foundations badge, verified on Credly" width="140" align="right"></a>

Free, unofficial prep for the **Claude Certified Architect – Foundations (CCAF)** exam. I passed with **964/1000** on 5 December 2026 ([verified on Credly](https://www.credly.com/badges/93cc6490-7f2b-4647-8882-9f5afe8aac34)) after about two weeks of study, and turned my notes into what I wish I'd had: the traps, a mock exam that feels like the real one, and short study notes.

The exam is scenario-based. Every option sounds reasonable, so the skill is spotting why the tempting answer is wrong. That is what this repo trains.

## What's inside

| | What | Why use it |
|---|---|---|
| 🧩 | **[Exam traps](https://saeedbashir.github.io/ccaf-exam-prep/)** | 200 wrong beliefs across all 30 task statements. Decide why each is wrong, then tap to check. Tracks your progress. |
| 📝 | **[Mock exam](https://saeedbashir.github.io/ccaf-exam-prep/mock.html)** | 132 original scenario questions. 60 in 120 minutes, scenario on the left and question on the right, flag and review before you submit. Mocks A, B and C, Random 60 and a code review drill. |
| 📚 | **[Study notes](study/README.md)** | Concept map, the six scenarios, why wrong answers tempt, anti-patterns, code review and CI, exam guide vs today's products, exam-day tactics. |

Technical claims were checked against Anthropic's documentation between September and December 2026, most recently on 5 December 2026; dated notes say when.

## Start here

1. **Get the official exam guide** through [Anthropic Academy](https://anthropic.skilljar.com/claude-certified-architect-foundations-access-request) and read it more than once. It is the real source; this repo is a companion.
2. **Take a mock cold** ([Mock A](https://saeedbashir.github.io/ccaf-exam-prep/mock.html)) to see where you stand. Note the domains you miss.
3. **Work through the traps** for your weak domains, then read the [why wrong answers tempt](study/03-why-wrong-answers-tempt.md) and [anti-patterns](study/04-anti-patterns.md) notes.
4. **Code review and CI** is the area I found hardest to study. Read [05-code-review-and-ci.md](study/05-code-review-and-ci.md) and run the code review drill.
5. **Take Mock B** and a couple of the [free mocks I used](resources/links.md). When you're consistently above 900, book the exam.
6. The day before: [concept map](study/00-concept-map.md) and [exam-day tactics](study/07-exam-day.md).

## How I prepared

- **The official exam guide first**, all the way through, before any practice questions.
- **Practice questions domain by domain.** Every miss went into a weak-points list, together with the idea behind it, and I reread that list at the end.
- **Free question banks**, a few hundred questions in all. Watch out: in some banks the right answer is nearly always B, or nearly always the longest option. Shuffle the options, and ask yourself which you'd pick if all four were the same length.
- **Timed mocks at the end.** I scored 910 on the [ccafpreparation.com mock](https://ccafpreparation.com/mock-exam) and over 90% on three free 60-question sets (listed in [resources](resources/links.md)).
- **The traps.** I collected the common wrong beliefs into one page; that page grew into this repo.
- **What I found hardest to study:** automated code review and CI, where `REVIEW.md`, `--bare` and the way CLAUDE.md files load in a script run all interact. That's why it has its own [notes](study/05-code-review-and-ci.md) and drill here.

## Domain weights

Agentic architecture & orchestration **27%** · Tool design & MCP **18%** · Claude Code configuration **20%** · Prompt engineering & structured output **20%** · Context management & reliability **15%**

## Quick traps

```
Agent skips a required step before a refund     → enforce it in code (hook/gate), not the prompt   1.4
Two tools keep getting mixed up                 → rewrite their names and descriptions first       2.1
Subagent "forgot" what the user said            → it never saw it; pass it in the prompt           1.3
Report misses whole subtopics                   → coordinator split the task too narrowly          1.2
Same session reviews its own code               → use an independent reviewer instance             4.6
Blocking pre-merge check, cost too high         → keep it synchronous; batch only overnight jobs   4.5
Model invents values for missing fields         → make them optional/nullable                      4.3
Timeout vs "0 results"                          → different: retry one, accept the other           2.2
Long exploration, agent losing earlier findings → write a scratchpad file and reread it            5.4
CI run must finish with no one watching         → -p, tools allowed up front, JSON output          3.6
```

More in the [concept map](study/00-concept-map.md) and [all 200 traps](study/02-traps.md).

## Fixing or adding content

The traps and questions live in [`data/`](data). Edit the JSON, then run `python3 tools/build.py` to update the pages and the generated notes, and `python3 tools/check.py` to check everything. The check also runs on every push and pull request.

## Disclaimer

Unofficial and written in my own words. Not affiliated with or endorsed by Anthropic. Contains no questions or content from the real exam. Full text: [DISCLAIMER.md](DISCLAIMER.md). Found a mistake? Please open an issue.

## Licence

Text: [CC BY 4.0](LICENSE). Page code (`index.html`, `mock.html`, `tools/`): [MIT](LICENSE-CODE). The CCAF badge image belongs to Anthropic and Credly and isn't covered by either licence.
