# Code review and CI

This was the trickiest area of the exam for me. The questions mix three things that look alike but behave differently: Claude Code run as a script (`claude -p`), the instruction files that do or do not load in that run, and how to design a review that people trust. Most wrong options sound reasonable. They add a prompt line, a bigger model or more context, when the real fix is a flag, a file in the right place or a fresh session. This page goes topic by topic. Each section has a short explanation, an example where it helps, and the exam takeaway. Product facts were checked against the Claude Code and Claude API docs on 5 December 2026. The links are in [Sources](#sources).

## Contents

1. [Running Claude Code non-interactively](#1-running-claude-code-non-interactively)
2. [Which instruction files load in a CI run](#2-which-instruction-files-load-in-a-ci-run)
3. [Bare mode and passing context back in](#3-bare-mode-and-passing-context-back-in)
4. [Settings precedence](#4-settings-precedence)
5. [REVIEW.md vs CLAUDE.md](#5-reviewmd-vs-claudemd)
6. [Independent reviewer vs self-review](#6-independent-reviewer-vs-self-review)
7. [Per-file passes, then an integration pass](#7-per-file-passes-then-an-integration-pass)
8. [Review criteria, severity and false positives](#8-review-criteria-severity-and-false-positives)
9. [Re-reviews and test context](#9-re-reviews-and-test-context)
10. [Batch vs synchronous](#10-batch-vs-synchronous)
11. [The managed Code Review product](#11-the-managed-code-review-product)
12. [Exam quick answers](#exam-quick-answers)

---

## 1. Running Claude Code non-interactively

**What it is.** `-p` (long form `--print`) runs Claude Code once, prints the answer to stdout and exits. It never waits for a person to type. This is how Claude Code runs in CI jobs, git hooks and shell loops. It also reads stdin, so you can pipe a diff or a log into it.

```bash
git diff origin/main | claude -p "Review this diff for bugs. Report file:line and the issue."
```

**Permission prompts.** Nobody is there to answer a prompt in a `-p` run. A tool call that needs approval is denied, not left waiting, unless something approves it: `--allowedTools`, a `permissions.allow` rule, a `PermissionRequest` hook, or a permission mode such as `acceptEdits`. So a job that must edit files and run tests needs those tools approved up front.

```bash
claude -p "Run the test suite and fix any failures" --allowedTools "Bash,Read,Edit"
```

Calls that need no approval still run. Examples are file reads inside the working directory.

**JSON output.** `--output-format` takes `text` (the default), `json` or `stream-json`. With `json` you get one object with the text answer in `result`, plus `session_id`, usage and cost fields.

**Schema-checked output.** Add `--json-schema` with a JSON Schema. The validated object comes back in a separate field, `structured_output`, not in `result`. If the run ends without valid output, for example because Claude declined, `structured_output` is missing. So check that it is there before you use it.

```bash
claude -p "List the bugs in this diff" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"findings":{"type":"array","items":{"type":"object","properties":{"file":{"type":"string"},"line":{"type":"integer"},"severity":{"type":"string"}},"required":["file","line","severity"]}}},"required":["findings"]}' \
  | jq '.structured_output.findings'
```

**Exam takeaway.**
- A CI job that "hangs waiting for input" is fixed with `-p`. Flags like `--batch` and variables like `CLAUDE_HEADLESS` do not exist.
- `-p` alone does not grant tools. Pair it with `--allowedTools` (or a permission rule) when the job must act.
- Machine-readable findings: `--output-format json` with `--json-schema`, then read `.structured_output`. "Respond only with JSON" in the prompt, or a regex that strips code fences, is the weaker answer.

## 2. Which instruction files load in a CI run

Without `--bare`, `claude -p` loads instruction files the same way an interactive session does. The rules are about *where* a file sits and *what Claude touches*.

| File | When it loads |
|---|---|
| `CLAUDE.md` (and `CLAUDE.local.md`) in the working directory and every parent directory | At launch |
| `./.claude/CLAUDE.md` | At launch. It is a project location, like the root `CLAUDE.md` |
| `CLAUDE.md` in a subdirectory below the working directory | On demand, once Claude reads, writes or edits a file in that subdirectory |
| `.claude/rules/*.md` with no `paths` frontmatter | At launch |
| `.claude/rules/*.md` with `paths` globs | Only when Claude works with a file that matches |
| Files pulled in with `@path` imports | With the file that imports them. Imports organize text; they do not cut context cost |

A path-scoped rule looks like this. `paths` is the only frontmatter field a rule reads. Any other key is ignored without an error, and the rule then loads unscoped.

```markdown
---
paths:
  - "**/*.sql"
---
Every migration must be reversible. Never use SELECT * in application queries.
```

The catch in CI: a piped diff is not a file read. If you run `git diff | claude -p "Review this"` from the repo root, the root `CLAUDE.md` loads. A `services/billing/CLAUDE.md` does not load just because the diff mentions billing files. It loads only if Claude actually opens a file in that folder. To check what loaded in a session, run `/context all` and look under "Memory files".

**Exam takeaway.**
- Root and parent files load at launch. Subdirectory files and path-scoped rules wait for matching file work.
- "`-p` never reads CLAUDE.md" is wrong. "`-p` loads every CLAUDE.md in the repo" is also wrong.
- Conventions for one file type spread across many folders belong in one `.claude/rules/` file with a glob, not in the root `CLAUDE.md` and not copied into every folder.
- Keep `CLAUDE.md` short. A longer file costs context on every run, and Claude follows it less closely.

## 3. Bare mode and passing context back in

**What `--bare` does.** It makes scripted runs start faster by skipping auto-discovery of hooks, skills, custom commands, subagents, MCP servers, auto memory and `CLAUDE.md`. That includes the user-level `~/.claude/CLAUDE.md`. Settings files and their permission rules are still read. Claude gets the Bash, file read and file edit tools. Bare mode does not use your subscription login, so set `ANTHROPIC_API_KEY` (or an `apiKeyHelper` in the `--settings` JSON). The docs say `--bare` is recommended for scripted calls that don't need hooks and will become the default for `-p` in a future release.

**Passing context back in.** In bare mode you pass what the run needs with flags:

| To load | Use |
|---|---|
| Instructions | `--append-system-prompt "..."` or `--append-system-prompt-file <file>` |
| Settings | `--settings <file-or-json>` |
| MCP servers | `--mcp-config <file-or-json>` |
| Custom subagents | `--agents <file-or-json>` |
| A plugin | `--plugin-dir <path>` |

```bash
claude --bare -p "Review the diff in review.patch" \
  --append-system-prompt-file .github/review-rules.md \
  --mcp-config .github/ticket-mcp.json \
  --settings '{"permissions":{"allow":["Read"]}}' \
  --output-format json
```

**What `--add-dir` does and does not do.** `--add-dir` grants file access to another directory. It does not bring back `CLAUDE.md` or `.mcp.json` discovery. In bare mode, an `--add-dir` folder gives you only the skills in its `.claude/skills/` folder. (Outside bare mode, `CLAUDE.md` files from added directories load only if you set `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.)

**Hooks.** Hooks do not run in bare mode, even if you pass them inside `--settings`. Don't use `--bare` for a run that needs hooks.

**Append vs replace.** `--append-system-prompt` adds to Claude Code's default system prompt and keeps its normal behavior. `--system-prompt` replaces the whole default prompt. For "add review rules to a CI run", append is the answer.

**Exam takeaway.**
- "We added `--bare` and the team conventions stopped applying" means bare mode skipped `CLAUDE.md`. Moving the file to `.claude/CLAUDE.md` or to `~/.claude/CLAUDE.md` does not help.
- Keep `--bare` and pass the rules with `--append-system-prompt-file`, servers with `--mcp-config`, settings with `--settings`.
- `--add-dir` is about file access, not instruction loading.

## 4. Settings precedence

When the same key is set in more than one place, the highest level wins:

1. Managed settings (deployed by the organization)
2. Command line: `--settings <file-or-json>`, for that one session
3. Project local: `.claude/settings.local.json`
4. Shared project: `.claude/settings.json` (committed)
5. User: `~/.claude/settings.json`

List keys such as `permissions.allow` merge across files instead of overriding. There is no "conflict error" for a key set in two places.

```bash
# The runner image has a user model, the repo has a project model.
# This run uses the --settings value, unless managed settings set "model".
claude -p "Summarize the change" --settings '{"model": "claude-sonnet-5"}'
```

**Exam takeaway.** User settings are the lowest level, not the "last applied, so it wins" level. `--settings` beats every file except managed settings. To enforce a hard limit across the organization, use managed settings, for example `permissions.deny`.

## 5. REVIEW.md vs CLAUDE.md

Both files tune Anthropic's managed Code Review service (see [section 11](#11-the-managed-code-review-product)), but they have different reach.

| | `CLAUDE.md` | `REVIEW.md` |
|---|---|---|
| Who reads it | Claude Code on every task, reviews included | Code Review only |
| What goes in it | Project-wide rules and context | What to flag, at what severity, what to skip |
| Where it is read from | The repo, as project context | The pull request's base branch or the default branch, **never from the pull request's own changes** |

Code Review reads the root `CLAUDE.md`, the `CLAUDE.md` files in the parent directories of each changed file, and a subdirectory's `CLAUDE.md` when the pull request changes a file under that path. It flags changes that clearly break those rules.

`REVIEW.md` sits at the repo root. You merge it first, and you protect the default branch. On a protected branch, Code Review honors instructions that lower severity, exclude paths or classes of issue, and cap nit comments. Note that the local `/code-review` command reads `CLAUDE.md` but not `REVIEW.md`.

A small example:

```markdown
# Review instructions

## What Important means here
Important is for findings that break behavior, leak data or block a rollback.
Style and naming are Nit at most.

## Limits
Report at most five Nits per review.

## Do not report
- Generated files under `src/gen/`
- Anything CI already checks: lint, formatting, type errors
```

**Exam takeaway.**
- Review-only rules (nit caps, skipped paths, severity definitions) go in `REVIEW.md`, so they don't leak into daily Claude Code sessions.
- A `REVIEW.md` added inside the pull request under review has no effect on that review. Merge it to the base branch first.
- When every finding comes back as Important, redefine Important in `REVIEW.md` with concrete classes of finding.

## 6. Independent reviewer vs self-review

The session that wrote the code is a poor reviewer of it. Its context holds the reasoning that produced the change, so the review leans on the very arguments it should challenge. The docs recommend a reviewer that didn't write the code, such as a fresh subagent or a second session. The built-in `/code-review` command, for example, reviews the diff in a fresh subagent that never saw your conversation.

These do **not** make a review independent:
- Adding "review critically, as if someone else wrote it" to the same session.
- Turning on more extended thinking in the same session.
- Switching the same session to a bigger model.
- Resuming the writer's session (or the writer's subagent) and asking it to review.

In a pipeline, that means the review step starts a new run. It must not pick up the writer's session.

```bash
# Step 1: write the fix
claude -p "Fix the failing test in auth_test.py" --allowedTools "Read,Edit,Bash"

# Step 2: review it in a NEW session. No --continue, no --resume.
git diff | claude -p "Review this change for bugs. Report file:line, severity and why." \
  --output-format json
```

Watch out for `--continue` here. `claude -p --continue` loads the most recent session in the directory, and in `-p` mode that includes sessions created with `-p`. So a review step with `--continue` picks up the writer's run, reasoning and all.

**Exam takeaway.** To raise review quality, use a separate instance with no carried-over context: a fresh `claude -p` run, a fresh subagent or a second session. Any option that keeps the writer's context and adds an instruction, thinking or a bigger model is the distractor.

## 7. Per-file passes, then an integration pass

One pass over a large change spreads attention thin. You get deep comments on the first files, thin ones later, missed bugs and findings that contradict each other. The fix is structural:

1. **Per-file (local) passes.** Each file gets a focused review with even depth.
2. **One integration pass across files.** It looks at how the files interact: data flow, renamed fields, changed contracts. Cross-file bugs live here. A renamed column in a migration that breaks an API handler is the classic case.

If two per-file passes disagree, don't ask the author's session to settle it. That brings back self-review bias, and neither per-file pass saw the full data flow. Let the integration pass look at both and make the call.

**Why a bigger context window doesn't fix this.** A bigger window lets you fit more files. It does not make attention even across them. Recall drops as the context fills; Anthropic calls this context rot. A larger window postpones the problem. It does not remove it.

**Exam takeaway.** For a review across many files, pick "per-file passes plus one integration pass". Reject "the same single pass with a larger-context model", "repeat the single pass three times and merge" and "split into one-file PRs" (that hides the cross-file break).

## 8. Review criteria, severity and false positives

**Explicit criteria beat vague words.** "Be conservative", "only report high-confidence findings" or "flag only serious problems" do not tell the model which code is a real issue. It keeps making the same wrong calls, and it may start hiding real lower-severity bugs. Write concrete categories instead: what to report, what to skip, and an example for each.

**Define severity by consequence.** Labels like "serious" or "important" let each run pick its own bar. Define each level by what happens if the issue ships, name the patterns that belong there, and add a short code sample per level. Keep each category's rules and examples inside its own named block, for example an XML tag, so one category's threshold doesn't spill into another.

**Cutting false positives.**
- Judge code against the written project standard, not against "the style used most often nearby". The nearby code may itself be wrong.
- Require evidence for a class of finding. For example: "a claim about behavior needs a `file:line` citation, not a guess from a name".
- Self-reported confidence is poorly calibrated. A confidence filter is not a substitute for clear criteria. Routing by confidence helps only once the criteria exist and the threshold has been checked against labeled examples.

**Disable noisy categories while you fix them.** False positives in one category make developers distrust *all* categories. Turn the noisy category off for a while, rewrite its criteria, then turn it back on. This is a temporary step with a goal. It does not mean the category is unimportant.

**Rationale and confidence inline.** Ask for each finding to carry a short reason and a confidence. Let the finding pass aim for full coverage, and let a separate verification step do the filtering. If you tell the finding pass "high severity only", it may spot bugs and then hold them back, which lowers recall.

```text
For each finding, return:
- file, line
- category: one of <security>, <correctness>, <performance>
- severity: Important | Nit   (Important = breaks behavior, leaks data, blocks rollback)
- reason: one or two sentences, with the file:line that proves it
- confidence: high | medium | low
```

**Exam takeaway.** The option that swaps a vague judgment for a concrete rule wins. "Only report high-confidence findings" is the classic lure. When trust has collapsed because of one noisy category, the answer is to switch that category off while you fix its prompt.

## 9. Re-reviews and test context

**Re-review with prior findings.** When a bot reviews every push, it needs to know what it said before. Otherwise it reposts fixed issues, or contradicts itself. Start a fresh run on the whole pull request, give it the earlier findings, and ask it to report only issues that are new or still open, and to mark fixed ones as resolved.

Two wrong fixes:
- Reviewing only the newest commit's diff. That hides earlier findings the author hasn't fixed yet.
- Resuming the first review's session. It carries old tool results about code that has since changed.

**Give existing tests as context.** When Claude writes or reviews tests, include the tests that already exist. It can then avoid duplicate test cases and see which scenarios are already covered. The same idea applies to review: the existing tests and the written standard are better context than a longer, more general prompt.

**Exam takeaway.** Re-review = fresh run + full PR + earlier findings + "report only new or unresolved". Test generation = include existing tests so it doesn't repeat them.

## 10. Batch vs synchronous

The Message Batches API costs 50% less and runs asynchronously. Most batches finish within an hour, but the only firm limit is that a batch expires if it isn't done within 24 hours. Results can come back in any order, so you match each result to its request by `custom_id`.

| Work | API | Why |
|---|---|---|
| Pre-merge check that blocks a pull request | Synchronous Messages API | Someone is waiting. "Usually within an hour" is not a latency promise |
| Overnight audit of the whole codebase, weekly tech-debt report | Message Batches API | Nobody waits, and it is half the price |
| A review that calls your own tools between turns | Synchronous Messages API | A batch request runs once and returns. Your code can't run a tool and send the result back in the middle of it |

On multi-turn tool use: for tools your own code runs (a database lookup, an internal API), a batch item stops at `tool_use`. To go on, you run the tool and send a new request. So a client-side tool loop doesn't fit inside a batch. (Server tools that Anthropic runs, such as web search and code execution, do run their loop inside a batch request. The exam doesn't test this; see [Exam guide vs today's products](06-exam-vs-today.md).)

**Exam takeaway.** Blocking checks stay synchronous. Overnight and weekly jobs go to batch. "Move everything to batch to save money" is wrong whenever a person or a merge gate is waiting. A workflow that must call your own tools mid-request needs the synchronous API.

## 11. The managed Code Review product

Code Review is Anthropic's managed pull request reviewer for GitHub (Team and Enterprise plans). A review runs in four stages: several agents look for issues in parallel, a verification step filters out false positives, the rest are deduplicated and ranked by severity, and the results are posted.

Each review leaves:
- inline comments on the affected lines, with a summary,
- a check run named **Claude Code Review**.

By itself, a review does **not** approve or block the pull request. (Its result can count toward approvals in a repository whose Claude Approvals policy file uses it.) Inside a review, access to the repo is read-only, and it doesn't push commits. You tune it with `CLAUDE.md` and `REVIEW.md` (see [section 5](#5-reviewmd-vs-claudemd)), and an Owner sets the review level (Quick, Standard or Deep) and when reviews run.

If you build your own review in GitHub Actions instead, note one detail: the Action starts the MCP server that posts inline comments only when `--allowedTools` inside `claude_args` names that tool. Listing it only in a skill's `allowed-tools` frontmatter is not enough.

```yaml
claude_args: '--allowedTools "mcp__github_inline_comment__create_inline_comment"'
```

**Exam takeaway.** Code Review fits when findings must be checked before anyone sees them and the team accepts the wait and the cost. It posts comments, a summary and a check run. It does not approve or block on its own.

---

## Exam quick answers

| # | Situation | Answer | Task |
|---|---|---|---|
| 1 | A CI job hangs because Claude Code waits for input | Run it with `-p` | 3.6 |
| 2 | A `-p` job must edit files and run tests, but does nothing | Approve the tools: `--allowedTools` or a `permissions.allow` rule | 3.6 |
| 3 | A script needs findings as JSON with fixed fields | `--output-format json` with `--json-schema`; read `structured_output` | 3.6 |
| 4 | A nested `CLAUDE.md` is ignored when a diff is piped in | Subdirectory files load only when Claude touches a file there | 3.1 |
| 5 | Team rules stopped applying after adding `--bare` | Keep `--bare`; pass rules with `--append-system-prompt-file` and servers with `--mcp-config` | 3.6 |
| 6 | Nit caps and skipped paths for reviews only, not for daily sessions | `REVIEW.md` at the root, merged to the protected default branch | 4.1 |
| 7 | The review step rarely finds problems; it uses `--continue` | Start a fresh `claude -p` run with no carried-over context | 4.6 |
| 8 | A large PR gets uneven comments and misses a cross-file break | Per-file passes, then one integration pass across files | 4.6 |
| 9 | Developers ignore all findings because one category is noisy | Switch that category off while you rewrite its criteria | 4.1 |
| 10 | A manager wants every review moved to batch to save money | Keep blocking checks synchronous; batch only overnight work | 4.5 |

---

## Sources

All checked on 5 December 2026.

- Run Claude Code programmatically (`-p`, permissions in `-p`, `--output-format`, `--json-schema`, `structured_output`, `--bare`, `--append-system-prompt`, `--continue`): https://code.claude.com/docs/en/headless
- CLI reference (`--add-dir`, `--append-system-prompt-file`, `--system-prompt`, `--settings`, `--mcp-config`, `--max-turns`, `--continue`): https://code.claude.com/docs/en/cli-reference
- How Claude remembers your project (CLAUDE.md loading, `.claude/rules` and `paths`, imports, `/context all`, `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD`, managed CLAUDE.md): https://code.claude.com/docs/en/memory
- Settings files and precedence: https://code.claude.com/docs/en/settings
- Best practices (keep CLAUDE.md short, reviewer that didn't write the code, `--bare` in scripts): https://code.claude.com/docs/en/best-practices
- Code Review (pipeline, inline comments, check run, does not approve or block, review levels): https://code.claude.com/docs/en/code-review
- Customize Code Review (`REVIEW.md`, which branch it is read from, which `CLAUDE.md` files a review reads, severity recalibration, nit caps): https://code.claude.com/docs/en/code-review-customize
- Claude Code GitHub Actions (`claude_args`, inline-comment tool and `--allowedTools`): https://code.claude.com/docs/en/github-actions
- Batch processing (50% cost, most batches within 1 hour, 24-hour expiry, any result order, `custom_id`, server tools in batches): https://platform.claude.com/docs/en/build-with-claude/batch-processing
- Effective context engineering for AI agents (context rot): https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

[← Study guide](README.md)
