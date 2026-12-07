# Exam day

How to use your 120 minutes. Nothing here is exam content; it is how I approached the questions.

## The format

- 60 questions in 120 minutes, multiple-choice and multiple-response (the mock here is single-answer only): two minutes each, with time to spare if you keep moving.
- Pass mark: 720 on a 100–1000 scale. Both facts are in Anthropic's [certification FAQ](https://anthropic-partners.skilljar.com/page/faq-certifications).
- Questions are built around scenarios like the six the exam guide lists, so read each scenario properly once, then refer back to it.

The [mock exam](https://saeedbashir.github.io/ccaf-exam-prep/mock.html) groups questions by scenario and lets you flag and review before submitting, so you can practise the rhythm below.

## Pacing

1. **First pass, about 80 minutes.** Answer every question. If you are torn between two options after a minute, pick one, flag it and move on.
2. **Second pass.** Go through only the flagged ones. You'll often find a later question in the same scenario settles an earlier one.
3. **Last 5 minutes.** Check nothing is unanswered. A blank scores the same as a wrong answer, so never leave one.

## Reading a question

- **Find the qualifier:** "most effective", "first step", "root cause", "least effort", "most reliable". The right answer to "first step" is often cheaper than the right answer to "most effective".
- **Name the task statement.** If you can say "this is 2.1, tool descriptions", the [traps](02-traps.md) for that task usually rule out two options at once.
- **Symptom vs cause.** Many questions describe a symptom in one component whose cause is upstream (the coordinator, the tool description, the prompt). Follow it back.

## Choosing between two good options

- **A guarantee beats a request.** If something must always happen (an ID check before a refund, a policy limit), the answer enforces it in code: a hook, a gate, a schema. Prompt wording and examples are for judgment, not guarantees.
- **Fix the cause, not the output.** Rewriting a tool description beats adding a routing classifier; giving the model the data beats filtering its answers afterwards.
- **The simplest change that fixes the cause wins.** Options that add a new agent, a classifier or a bigger model are usually distractors unless the question rules out the simpler fix.
- **Don't hide failures.** Options that return empty success, generic errors or silently skip work are almost always wrong.
- **Length is not a signal.** Don't pick the longest or most detailed option because it sounds thorough. Judge the idea.

More in [why wrong answers tempt](03-why-wrong-answers-tempt.md).

## The week before

- Read the [concept map](00-concept-map.md) once a day.
- Take [Mock A](https://saeedbashir.github.io/ccaf-exam-prep/mock.html) and Mock B in exam mode, then retry the ones you missed.
- Read [code review and CI](05-code-review-and-ci.md) again even if you feel fine about it.

[← Study guide](README.md)
