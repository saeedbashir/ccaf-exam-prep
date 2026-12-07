# All 200 traps

Each trap is a wrong belief that shows up as a tempting answer. Read the belief, decide why it is wrong, then open it to check. The same traps are on the [interactive page](https://saeedbashir.github.io/ccaf-exam-prep/), which also tracks your progress.


## Domain 1: Agentic Architecture & Orchestration (27%)

<a id="11"></a>

### 1.1 The agentic loop: stop_reason control and tool results

<details><summary>An "end_turn" only counts as a proper finish after the task has made at least one tool call.</summary>

The loop stops on the first response that has no tool calls. That can be response number one. If the first reply is plain text with "end_turn", the task is done.

</details>

<details><summary>Appending only the assistant's text keeps the loop going; the tool_use and tool_result blocks are optional.</summary>

Send back the whole assistant response, then a user message that holds the tool_result blocks. If you drop them, Claude cannot see what the tool returned and may request the same call again.

</details>

<details><summary>Any loop that runs the same tools in the same order is an agent, since it uses tool_use and tool_result blocks.</summary>

The tool API alone does not make something an agent. If your code sets the path, you have a workflow. In an agent, the LLM decides its own steps and which tools to use, as it goes.

</details>

<details><summary>The right way to decide that an agentic loop is done is to set max_turns.</summary>

Completion is a response from Claude with no tool calls. A turn limit only stops runaway sessions. Hitting it gives an error_max_turns result, which is a failure, not a success.

</details>

**Part 2: Model-led loops and wrong ways to stop them**

<details><summary>Once the assistant's reply includes some text, the task is finished and the loop may end.</summary>

One response can carry text and tool calls at the same time. stop_reason "tool_use" says tool calls still need running. Use stop_reason to detect the end, not whether text is present.

</details>

<details><summary>The agentic loop should use max_iterations or maxTurns to tell when the work is complete.</summary>

The real stop condition is a reply with no tool use. A limit is an optional guard. If the loop hits it, the task counts as not finished.

</details>

<details><summary>Scanning the reply for words like 'I'm done' or 'task complete' and ending the loop when they appear</summary>

Free text is vague and can mislead. The stop_reason field gives a clear, deterministic signal, so branch on that.

</details>

<details><summary><b>What the exam tests here</b></summary>

Get this lifecycle right and most of Domain 1 falls into place. A correct loop keeps going on "tool_use", stops on "end_turn", and avoids all three anti-patterns. The exam prefers letting the model pick tools, because that is flexible. The exception is when compliance must be guaranteed; then code must enforce it.

**Common Wrong Answer**

Many options offer an iteration cap to fix a loop that stops too early. Do not pick them. A cap stops loops that run too long; it does nothing for loops that end too soon. The fix is always to read stop_reason correctly.

**Current state: more than the two tested values**

Exam guide v1.0 only tests end_turn and tool_use. A simple loop needs nothing more. Current state (checked 6 October 2026): besides those, the Messages API can return pause_turn, max_tokens, stop_sequence, refusal and model_context_window_exceeded. Code for production must handle every one. pause_turn means a server-tool loop reached its iteration limit and paused; send the assistant content back to continue it. refusal means Claude chose not to answer. It arrives as a normal HTTP 200 response, not as an error. model_context_window_exceeded means the reply used up the model's context window. Treat it the same way as a max_tokens cut-off. For any value other than end_turn, assume the work is not finished and check the reason; do not assume it is tool_use. Source: the Messages API docs on stop reasons.

</details>

<a id="12"></a>

### 1.2 Coordinator and subagents: hub-and-spoke routing, choosing agents, refining

<details><summary>A subagent started with the Agent tool can read the coordinator's earlier turns, so choices the user made before carry over automatically.</summary>

Every subagent begins in a fresh conversation. The coordinator must put anything the subagent needs from the main conversation into the prompt it sends.

**On the exam:** When a subagent ignores a user instruction given earlier in the main conversation, context isolation is the cause. Fix it by putting that information into the coordinator's prompt to the subagent. Resuming the session, granting more tools or editing the subagent's system prompt will not help.

</details>

<details><summary>If the full subagent pipeline is too slow, the fix is to run every subagent in parallel for each request.</summary>

Parallel runs cut elapsed time, but you still pay for each call. Parallel work mainly adds thoroughness. The fix is a coordinator that calls only the subagents a given query needs.

</details>

<details><summary>Splitting a broad topic into many small, detailed subtasks makes the research more complete.</summary>

Each subagent looks only at the facets it is assigned, and the synthesis merges only what comes back. Any part of the topic that no facet covers is missing from the final report.

</details>

<details><summary>Once the coordinator has combined the first round of subagent results, its work is done.</summary>

The coordinator reviews the combined result for gaps, sends out more focused work when needed, and stops only once it has enough information.

</details>

<details><summary>Blaming the subagents for gaps in coverage when the coordinator split the task too narrowly</summary>

A subagent covers only what it is given. If the coordinator splits renewable energy into just solar and wind, no subagent will look at geothermal or tidal. Follow the failure back to where it started: the coordinator's decomposition.

</details>

<details><summary>Suggesting that subagents talk to each other directly to make the system more efficient</summary>

Direct messages skip the coordinator, so you lose its visibility, its uniform error handling and its control over where information flows. For that reason the exam guide sends all subagent traffic via the coordinator. As of October 2026, the SDK docs also let a subagent send messages to other named agents with SendMessage.

</details>

<details><summary>Sending every query through the whole subagent pipeline, and caching results from the unneeded subagents to save money</summary>

Calling subagents a query does not need adds delay and API call overhead, whether or not results are cached. Let the coordinator look at each query and call only what it needs, for example just web search for a simple fact lookup.

</details>

> **Note:** If a multi-agent system gives incomplete or wrong output, follow the failure back to where it began. Before you fault the subagent that wrote the output, check that the coordinator gave it the right input.

<details><summary><b>What the exam tests here</b></summary>

The exam covers a single orchestration pattern: hub-and-spoke, with the coordinator in the middle. All four of the coordinator's duties are tested. Reject any option where subagents talk to each other directly, even one that sells it as an efficiency gain. Confusion about isolation is a frequent test topic.

A typical question: a coordinator splits a broad topic into subtopics that cover only one part of it, and the report comes back with whole areas missing. The root cause is how the coordinator decomposed the task. The exam wants you to follow the failure back to its source, not to the subagents that did the work.

**Current state**

Checked 6 October 2026: Claude Code lets a subagent start its own subagents, as deep as three levels under the main conversation by default (CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH changes the limit; 1 turns nesting off). The strict hub-and-spoke rule, with no direct subagent-to-subagent talk, is therefore an exam simplification, not a hard limit of the product.

**Current state**

Checked 29 October 2026: there is now one exception to isolation in both Claude Code and the Agent SDK, called the fork. It is a subagent that starts with a copy of the coordinator's entire conversation. It inherits the coordinator's model, tools, system prompt and message history. As a result it can also see subagent results the coordinator already has. Fork mode is on by default from Claude Code v2.1.302 (in an interactive terminal from v2.1.232). From the same version, Claude in an Agent SDK application can start a fork with nothing configured, by calling the Agent tool with subagent_type "fork"; an Agent(fork) deny rule stops it. Claude may therefore decide to start a fork. Because its system prompt and tools are the same, the coordinator's prompt cache is reused on its first request. When a task needs the same context, a fork is cheaper than a fresh subagent, which has to build its own cache. The fork's own tool calls stay inside the fork; only its final result goes back to the coordinator. All other subagents start fresh, custom ones included, and they get nothing from the parent conversation but their prompt. Exam guide v1.0 is written for this case, and it is what the exam tests, so use the isolation rule in your answers. A fork is not fork_session (see 1.7), which creates a branch of a resumed session. Nor is it the context: fork setting for skills (see 3.2). A skill with that setting runs in a subagent that has no conversation history at the start.

</details>

<a id="13"></a>

### 1.3 Starting subagents: Task tool, AgentDefinition and passing context

<details><summary>A read-only subagent with no tools set is safe, provided its prompt tells it not to edit files.</summary>

If the tools field is left out, the subagent gets every tool that subagents can use. A prompt instruction only guides. Only the tools list actually takes away Edit and Write.

**On the exam:** Put each requirement in the right field. "Must never modify files" belongs in tools. "Pick this one for security reviews" belongs in description. "Knows rollback best practice" belongs in prompt. Details for a single run belong in the Task prompt for that call.

</details>

<details><summary>A subagent spawned near the end of a session has access to the results earlier subagents gave the coordinator.</summary>

Each spawn begins a brand-new conversation with no view of the parent's turns. Earlier findings reach it only if the coordinator puts them in the spawn prompt.

</details>

<details><summary>Subagents run in parallel, however the coordinator sends the Task calls.</summary>

On the exam: parallel runs happen when the coordinator puts several Task tool_use blocks in a single response. If it starts one per turn, each waits for the one before, and the times add up. Today: Claude Code starts subagents in the background by default, so one started in an earlier turn need not block the next.

</details>

<details><summary>A goal-based delegation prompt can be brief and loose, such as 'research the semiconductor shortage'.</summary>

A goal-and-criteria prompt drops the steps, not the details. Every delegation still needs a clear objective, an output format, guidance on tools and sources, and limits. Without them, subagents repeat each other's work.

</details>

<details><summary>Blaming the synthesis agent's prompt when its report has claims without source citations</summary>

A synthesis agent cannot cite sources it never received. If the coordinator strips out the page numbers, document names and source URLs, the attribution is gone. The coordinator should pass findings as structured data, with that metadata kept apart from the content.

</details>

<details><summary>Suggesting subagents run one after another when their tasks are independent</summary>

Running them in sequence adds delay for no reason. Start independent tasks in parallel, with several Task tool calls in one coordinator response.

</details>

<details><summary>Scripting every step of a subagent's work so that it cannot depart from the plan</summary>

A rigid procedure breaks on input its author did not foresee, and leaves the subagent no room to adjust. Give the goal and the criteria for a good result, and let the subagent decide how to reach it.

</details>

> **Note:** If a synthesis agent writes claims with no sources, the exam wants you to spot a context-passing failure: the structured metadata was missing. The synthesis agent's prompt is not the cause, and giving it direct tool access is not the fix.

<details><summary><b>What the exam tests here</b></summary>

The exam guide (v1.0) says Task tool. Give "Task tool" as your answer, even where current code says Agent. Exam guide v1.0 also says the coordinator's allowedTools must include "Task" before it can start subagents. Current SDK examples list "Agent" there; on the exam, choose "Task".

A typical question: the synthesis agent's report has claims with no sources, yet the search and analysis subagents work fine. The cause is that the coordinator passed plain content without structured metadata, so the synthesis agent had no sources to cite.

The exam checks that you think about latency. When subagent tasks are independent, the right answer spawns them in parallel. Wording such as "in a single response" or "simultaneously" points to parallel spawning.

The exam also checks that you can tell fork from resume. The guide (v1.0) names two session controls, --resume and fork_session, and the exam frames them that way. Answer the same way: resume to carry on a session, fork to branch off it.

</details>

<a id="14"></a>

### 1.4 Prerequisite gates, parallel checks and handing off to a human

<details><summary>Setting the "verified" flag from get_customer's PreToolUse hook is fine, because it fires before process_refund can ever be called.</summary>

PreToolUse runs before get_customer does, so the marker gets set even when the lookup fails. Record success in PostToolUse, which runs only after the call has succeeded.

</details>

<details><summary>A PostToolUse hook on process_refund can serve as a safety net that re-checks verification and reverses a bad refund.</summary>

PostToolUse fires once the tool has already run, and it cannot undo that. The check belongs in PreToolUse, before any money moves.

</details>

<details><summary>Registered hooks run in a fixed, known order, so one hook can rely on another having run first.</summary>

Hooks run in parallel, in no guaranteed order. Every gate must check for the state it needs itself, and deny the call if that state is absent.

</details>

<details><summary>The regex matcher .*refund fires only for the tool called process_refund.</summary>

Regex matchers are not anchored. So .*refund will also catch issue_refund_note, or any name containing that text. Use ^process_refund$ to anchor it, or give the exact string process_refund.

</details>

> **On the exam:** If the scenario is about identity, money or compliance, any option that only improves the prompt is a distractor: stronger wording, few-shot examples of the correct order, or a bigger model. The right answer puts the ordering check in code that executes ahead of the tool.

<details><summary>Dealing with a request that has several concerns one at a time, over separate replies or later follow-ups</summary>

Doing them in sequence sends the customer several replies, and a later concern may get dropped. Split the request into separate items, look into each in parallel using context they share, like the customer's account, and reply once with a single combined resolution.

</details>

<details><summary>Offering a routing classifier as the fix for a compliance problem inside one agent</summary>

A routing classifier only picks which agent gets the request. The compliance failure happens inside that agent's sequence of steps, not during routing. Fix it with a prerequisite gate: block the later tool until the earlier step has finished.

</details>

<details><summary>Handoff summaries that leave out key fields such as customer ID or recommended action</summary>

The human agent cannot see the conversation transcript. The summary has to stand on its own and include every required field: customer ID, a summary of the conversation, root cause analysis, the refund amount where relevant, and the recommended action.

</details>

> **Note:** For high-stakes scenarios, the exam keeps offering stronger system-prompt instructions, or few-shot examples of the right workflow, as wrong options. Reject them. They make success more likely but cannot bring failures to zero. For money, security and compliance actions, only enforcement in code is correct.

<details><summary><b>What the exam tests here</b></summary>

Again and again the exam tests the difference between guiding with prompts and enforcing in code. One decision rule applies across many scenarios. Getting it wrong on high-stakes questions loses marks. Whenever money, security or compliance is involved, enforcement in code is always the answer.

The exam also checks how an agent should deal with requests that bundle several issues.

**Beyond the guide**

The scope of Task Statement 1.4 is enforcement in code, prerequisite gates and structured handoff. In the guide's appendix, Agent SDK hooks are limited to PostToolUse and intercepting tool calls. Other hook events, such as the subagent lifecycle events SubagentStart and SubagentStop, are extra reading and are not tested. Verified on 16 September 2026 using the hooks reference.

</details>

<a id="15"></a>

### 1.5 Agent SDK hooks: blocking calls and cleaning up results

<details><summary>A strongly worded system-prompt rule with examples guarantees the agent will never refund more than the limit.</summary>

A prompt rule works only if the model chooses to follow it, so some failures always remain. A hook is your own code, runs deterministically, and can block the call every single time.

</details>

<details><summary>A matcher regex like refund_customer.*category=restricted can filter tool calls based on their arguments.</summary>

For tool hooks, the matcher is tested against the tool name only. Put conditions on arguments in the callback, which reads tool_input.

**On the exam:** The block itself is deterministic. Steering the agent somewhere else relies on the model reading your reason. Let the hook do the gating, and write the reason so it points to the precise tool or workflow to use next.

</details>

<details><summary>Either ^mcp__billing__$ or just billing as a matcher covers all the tools of the billing MCP server.</summary>

An MCP tool name is mcp__, then the server key, then two underscores, then the action name. Plain names must match exactly, and regex patterns are not anchored. So mcp__billing__.* is the pattern that catches all billing tools and only those.

**On the exam:** The block itself is deterministic. Steering the agent somewhere else relies on the model reading your reason. Let the hook do the gating, and write the reason so it points to the precise tool or workflow to use next.

</details>

<details><summary>Any deny will steer the agent elsewhere, so a vague reason such as "Refund denied" is enough.</summary>

Claude uses the reason to understand why it was blocked. With no concrete alternative, it may try the same call again. Put the escalation tool or workflow by name in the reason.

**On the exam:** The block itself is deterministic. Steering the agent somewhere else relies on the model reading your reason. Let the hook do the gating, and write the reason so it points to the precise tool or workflow to use next.

</details>

<details><summary>To replace output for every kind of tool, use updatedMCPToolOutput.</summary>

updatedMCPToolOutput only replaces output from MCP tools. updatedToolOutput replaces output from any tool, built-in or MCP.

</details>

<details><summary>Letting the model normalise the mixed data formats that different tools return</summary>

Leaving format clean-up to the model gives inconsistent results. A PostToolUse hook makes sure the model always gets clean, uniform data, whichever tool produced it.

</details>

<details><summary>Converting or cleaning a tool's results in a PreToolUse hook</summary>

PreToolUse runs before the tool and sees only the outgoing call. There is no result yet to convert. Transforming results belongs in PostToolUse; that hook fires once the tool has run and before the model handles the result.

</details>

> **Note:** PostToolUse runs once the tool has executed. By then the non-compliant action has happened, so the hook cannot prevent it. To stop an action before it runs, use a PreToolUse hook.

<details><summary><b>What the exam tests here</b></summary>

The exam checks when each hook fires. It presents PostToolUse hooks as the way to stop policy-breaking actions. That choice is wrong, because the action is already done. The exam also keeps offering prompt-based fixes as wrong answers where enforcement must be deterministic. If the requirement is 100%, choose a hook.

</details>

<a id="16"></a>

### 1.6 Splitting tasks: prompt chains versus adaptive decomposition

<details><summary>An orchestrator that plans subtasks for every input is always the sturdier design, even if the steps never vary.</summary>

If the subtasks are predictable, the orchestrator just reaches the same plan each run, which adds cost and delay for no gain. A fixed chain, sequenced by your code, suits this better.

</details>

<details><summary>Writing numbered steps (first do A, then B, then C) into the system prompt makes the agent a fixed pipeline.</summary>

A pipeline is fixed only when every step is its own call and your code puts them in order. Only then can you check, gate or branch between steps.

</details>

<details><summary>A bigger context window fixes the cross-file issues missed in a large review, since the whole diff now fits.</summary>

As the context gets longer, accuracy and recall drop (Anthropic calls this context rot). Fitting the diff into the window does not bring attention back. What does help is per-file passes with an integration pass on top.

</details>

<details><summary>Running a fixed group of subagents in parallel, one for each suspected component, is adaptive decomposition for an open-ended investigation.</summary>

Those subtasks were picked before any evidence arrived. Adaptive decomposition builds each next subtask from what the earlier steps found. A fixed path or a one-shot pipeline cannot do that.

</details>

<details><summary>Grouping files into batches with no cross-file integration pass</summary>

Batches reduce attention dilution inside each batch, but they miss problems that span batches. With no separate integration pass, data-flow problems and inconsistent patterns between batches are never caught.

</details>

> **Note:** A question may pair a fixed pipeline with an open-ended investigation, or dynamic decomposition with a structured processing job. Choose the pattern that fits the task, not the one that sounds more advanced.

<details><summary><b>What the exam tests here</b></summary>

A typical question: an agent reviews a large pull request in one pass, and its depth varies from file to file. The early files get detailed comments with exact line references; later files get shallow ones, and clear bugs there go unnoticed. The review also flags a pattern as a problem in one file but says nothing about the same code in another.

To avoid attention dilution, split a large review into local passes, one per file, plus a separate cross-file integration pass. The per-file passes catch the bugs missed in the later files, since every file is reviewed on its own. The integration pass checks data flow and patterns across all the files, so it catches the inconsistent judgment of the same code.

</details>

<a id="17"></a>

### 1.7 Resuming, forking and starting sessions fresh

<details><summary>To get back to yesterday's named session, use claude --continue.</summary>

--continue opens the most recent session in the directory, which might not be the one you need. Passing the exact name to --resume loads that session directly.

**On the exam:** If a scenario says the session has a name and wants the quickest route back with full context, answer --resume <that-name>. --continue picks by recency, the plain picker needs an extra manual step, and a pasted summary loses the history.

</details>

<details><summary>In a service with many users, continue_conversation=True puts each user back into their own session.</summary>

Continue takes the latest session in the directory, whoever it belongs to. If several sessions share one directory, store every session ID and hand it to resume.

</details>

<details><summary>A --fork-session fork carries over the history and also the 'allow for this session' grants of the original.</summary>

Grants are tied to the session that issued them. Because a fork made with --fork-session runs as a new process, it has none, and you approve again in it.

</details>

<details><summary>Calling fork_session() makes the agent start working on the new branch.</summary>

fork_session() (the Python SDK helper; forkSession() in TypeScript) only copies the transcript into a new session and returns its ID. Nothing runs until you pass that ID as resume. It is separate from the fork_session=True option, which forks while resuming inside query().

</details>

<details><summary>It is always safe to resume after code changes, because the agent will notice that files differ.</summary>

A resumed session loads the old tool results exactly as they were saved. Either tell the agent which files changed so it re-reads them, or open a new session that starts from the saved conclusions.

</details>

<details><summary>Proposing to re-explore a whole 50-file codebase when only 3 files have changed</summary>

Exploring everything again wastes effort. Tell the agent which 3 files changed so it re-analyses just those. The earlier summary covers the rest.

</details>

<details><summary>Resuming when most of the session's earlier tool results are about files that have since changed</summary>

The resumed history still holds the old file contents. The agent then works from outdated results, and its advice contradicts itself. In that case, begin a new session from a structured summary. If most earlier context remains valid, resume and name the changed files.

</details>

<details><summary>Using fork_session to carry on one line of investigation</summary>

fork_session copies the history into a separate new session and does not touch the original, so one task gets spread over two sessions. Use --resume to keep going in the same session, and fork_session to try different approaches from it.

</details>

<details><summary>Using fork_session to deal with stale context after files change</summary>

fork_session branches off the existing session, and that session still holds the stale tool results. The fork gets the same stale context. For stale data, the right move is a fresh start with an injected summary.

</details>

> **Note:** The exam checks whether you see that resuming after file changes can leave stale context. Decide by how much has changed. If most earlier context is still valid, resume and name the files that changed so the agent re-reads them. If much of it is stale, start fresh with a structured summary, because old results left in the history can still sway the agent's reasoning.

> **The sources disagree here:** CertSafari 1.7 gives the opposite advice when the change is small: resume, list the files that changed, and only start over when the bulk of the recorded results is stale. If both choices appear, decide by how much has changed and whether the question stresses old results staying in the history.

<details><summary><b>What the exam tests here</b></summary>

The exam checks that you choose correctly between the two options in each scenario. Resume when most of the earlier context still holds. When earlier tool results are out of date, begin a new session with an injected summary. A typical question describes a session resumed after files changed, where the agent now contradicts itself. The correct answer: open a new session seeded with a structured summary, and do focused re-analysis of the changed files. Starting over from a structured summary beats resuming with stale tool results on reliability.

</details>


## Domain 2: Tool Design & MCP Integration (18%)

<a id="21"></a>

### 2.1 Tool descriptions: how Claude selects a tool and how to prevent wrong picks

<details><summary>When two tools have almost the same description, changing their position in the tools array or giving one a backend priority will fix the routing.</summary>

Claude chooses using the user's request plus each tool's description. Array order and backend weights do not help it tell tools apart. You must change the descriptions.

**On the exam:** When a scenario shows calls going to the wrong one of two similar tools, choose the option that edits tool names or descriptions. Options that reorder the array, add a backend priority, remove descriptions, or make users name the tool do not change the one signal the model selects with.

</details>

<details><summary>If I add input_examples, I do not need to write a longer description.</summary>

The description is the primary input. Examples only add to it, for inputs that are complex or need an exact format. They do not say when to call the tool or where its job stops.

</details>

<details><summary>To keep two similar tools apart, it is enough to say what each one does.</summary>

Similar tools must be separated by when each should be used. Give the older tool a name that fits the scope it still has. In its description, rule out the case that the newer tool now covers.

</details>

<details><summary>After the tool descriptions are well written, nothing in the system prompt can change which tool is called.</summary>

The API merges the tool definitions and the system prompt into a single prompt. An instruction in the system prompt can therefore steer calls away from what a description asks for.

**On the exam:** If descriptions are already clearly distinct but the wrong tool still gets called, check the system prompt. An instruction there that fires on a keyword can win over a carefully scoped description, since the model reads both as one prompt.

</details>

<details><summary>Fixing misrouting caused by thin descriptions with few-shot examples (sample input and output pairs placed in the prompt)</summary>

Few-shot examples cost extra tokens and leave the real cause in place. The model is confused because the descriptions do not separate the tools. Improve the descriptions first.

</details>

<details><summary>Adding a routing classifier as the first fix for tool selection</summary>

As a first move, a routing classifier is too heavy. It skips the model's own language understanding and adds new infrastructure. Writing fuller tool descriptions fixes the real cause directly.

</details>

<details><summary>Merging similar tools into one tool as the first fix</summary>

Merging tools can be a sound long-term design decision. It takes more work than improving descriptions, though. The exam prefers first steps that cost little and achieve a lot. Current docs do recommend consolidating closely related operations into fewer tools, for example one tool with an `action` parameter, because fewer tools reduce selection ambiguity. That is a design choice, not the quick first fix.

</details>

<details><summary><b>What the exam tests here</b></summary>

A typical question: two tools with short, similar descriptions keep getting mixed up, and you choose the right fix from four options that all sound reasonable.

Write fuller descriptions: right. The effort is small, the effect is big, and it fixes the real cause.

Few-shot examples: wrong. These are sample input and output pairs placed in the prompt. They cost extra tokens and do not remove the reason for the confusion. They treat the symptoms, not the cause.

Routing classifier: wrong. This is code that reads the user's input before every turn and picks a tool based on keywords it finds. As a first step it is too heavy. It skips the model's own language understanding and makes the infrastructure more complex.

Merging the tools: wrong as a first step. It can be a sound design over time, but it takes much more work than improving descriptions.

Across the exam, the cheap fix with a big effect wins: improve descriptions before adding a routing classifier, give scoped access before full access, and use community servers (built by others) before building your own. System prompt conflicts are also tested.

In the guide's example of splitting, a generic analyze_document tool becomes three tools: extract_data_points, summarize_content and verify_claim_against_source. In its example of renaming, analyze_content becomes extract_web_results and gets a description that is specific to the web.

</details>

<a id="22"></a>

### 2.2 Structured error responses from MCP tools

<details><summary>A tool failure such as an invalid input value should go back as a JSON-RPC protocol error, since that is how the protocol reports errors.</summary>

When the error comes from inside the tool, put it in the tool result with isError: true. The MCP spec says clients SHOULD pass these errors to the model so it can correct itself. A protocol error may never reach the model, and is much harder for it to recover from.

**On the exam:** A result with isError: true is still a successful MCP response: the server found the tool, ran it, and the tool reported a failure. Choose a protocol error only when the request never reached a working tool.

</details>

<details><summary>If I set isError: true and return a plain "Operation failed" message, the agent has what it needs to recover correctly.</summary>

The flag only tells the agent that the call failed. The right next step (retry, correct the input, give the policy reason, or escalate) is decided by the error category and by whether it is retryable. One generic message hides both.

</details>

<details><summary>When a required argument is missing, the error should say isRetryable: true, since the agent can add the argument next time.</summary>

isRetryable means: would sending the exact same request again succeed? A request that lacks a field never will. The agent must fix the input first, so this is a validation error with isRetryable false.

**On the exam:** To decide an isRetryable value, ask one question: would the exact same call succeed if sent again? If something must change first (the credential, the input or the policy), the value is false. This holds even when the agent can make that change easily.

</details>

<details><summary>If a request is rejected because the token does not have the needed role, the problem is temporary and retrying with backoff will work in the end.</summary>

The same token gets rejected on every attempt. This is a permission error with isRetryable false. The fix is a credential that has the right role, not more retries.

**On the exam:** To decide an isRetryable value, ask one question: would the exact same call succeed if sent again? If something must change first (the credential, the input or the policy), the value is false. This holds even when the agent can make that change easily.

</details>

<details><summary>When a query finds no matches, the tool should give back isError: true and a message such as "No tickets found".</summary>

If the query ran and simply matched nothing, the call succeeded. Return an empty result and leave isError unset or false. Use isError only when the tool was unable to answer the question.

</details>

<details><summary>Retrying after a successful query comes back empty</summary>

An empty result from a query that worked means nothing matched the criteria. Retrying returns an identical empty result. The agent must accept it and answer on that basis.

</details>

<details><summary>Marking business errors as retryable</summary>

A business error (for example, a refund above the policy limit) never goes away on retry. The same rule blocks it each time. The agent must take another route, such as escalating.

</details>

<details><summary>Taking isRetryable: false to mean 'give up on the task'</summary>

A validation error is false because the input has to change first, and the agent can fix that on its own. Business and permission errors also move forward, by another route, by escalation, or under another principal. In all three non-retryable categories, the task goes on.

</details>

<details><summary><b>What the exam tests here</b></summary>

The most important distinction here is between failing to reach the data and getting a correct empty result. The exam guide covers it directly.

The four categories and the isRetryable boolean come from the exam guide, not from the MCP specification. Learn them by name anyway. Expect questions that ask which category a failure is in and how to recover from it, because the guide defines both. If a question turns on the isRetryable value for a validation error, ask whether sending this same call again would succeed. The answer is false.

</details>

<a id="23"></a>

### 2.3 Per-agent tool scoping and tool_choice settings

<details><summary>If agents misuse tools that are outside their role, I can keep one shared tool set and just set tool_choice to any or none.</summary>

tool_choice decides whether a tool gets called. It does not decide which tools an agent has. Take away the tools a role does not need, and leave tool_choice on auto so the agent still chooses on each turn.

</details>

<details><summary>With tool_choice set to any, the model will call the correct tool first, for example extract_metadata before any enrichment tool.</summary>

any only promises that the model calls a tool. Claude still decides which tool. To guarantee that one specific tool runs first, name it in {"type": "tool", "name": ...}.

</details>

<details><summary>Every model supports forced tool use, so {"type": "any"} can always be used safely to require a tool call.</summary>

Not every model or setting supports forced tool use. With manual extended thinking turned on, any and tool produce an error. Some current models also reject any and tool with a 400 whatever the thinking setting; the Define tools page lists them. auto and none always work.

</details>

<details><summary>On a model with adaptive thinking, a forced tool call still comes with the model's reasoning before it.</summary>

Models with adaptive thinking do allow a forced call. But a forced call skips thinking: the response opens straight with the tool call and has no thinking block. To let the model think first, use auto and ask for the tool in the prompt.

</details>

<details><summary>Sending every simple verification request through the coordinator when most of them are simple lookups</summary>

Each trip through the coordinator adds extra round trips. Give the synthesis agent a scoped verify_fact tool so it handles the simple cases itself, which noticeably lowers latency. Complex checks still go through the coordinator.

</details>

<details><summary>Leaving tool_choice on 'auto' when the output must be structured</summary>

On 'auto', the model can reply with plain conversation and not call any tool. The exam guide says 'any' ensures some tool is called and a forced choice ensures one particular tool. Current docs add that some models refuse both, and recommend 'auto' with strict tool use, or structured outputs, on those models.

</details>

<details><summary>Expecting an agent with 18 tools to choose reliably</summary>

Each extra tool makes the choice harder, so reliability drops. Divide tools by role into small groups, as the guide's 18 versus 4-5 example shows. Current docs say selection accuracy degrades once an agent has more than 30 to 50 tools.

</details>

<details><summary>Handing a subagent a general fetch_url tool to load documents</summary>

General tools invite misuse. A constrained tool, such as load_document that only accepts document URLs, applies least privilege and makes the tool's job clearer.

</details>

<details><summary><b>What the exam tests here</b></summary>

The guide contrasts 18 tools with 4-5 tools per agent. Treat this as an example, not a fixed limit.

A common mistake is to pick sharper descriptions when the tool set is simply too big for that fix to work. Sharper descriptions help when the set is small and two tools sound alike. The exam also likes questions where consolidation and constraint look like they clash. In one system, both can be correct.

Scoped cross-role tools are tested directly. When one agent routes every simple check through the coordinator, the right answer is usually a narrow tool (such as a `verify_fact` tool) given to that agent for the common simple case, while complex cases still go through the coordinator. The reason is least privilege: the agent gets only what the common case needs.

</details>

<a id="24"></a>

### 2.4 Claude Code MCP setup: scopes, secret handling, auth

<details><summary>A server added at local scope goes into the project's .mcp.json, so each teammate can swap a placeholder there for their own token.</summary>

Local scope is stored in your personal ~/.claude.json, under that project's entry, and nobody else sees it. Only project scope writes to .mcp.json.

</details>

<details><summary>When a ${VAR} in .mcp.json has no value, Claude Code will not load the server.</summary>

The config still loads. Claude Code shows a missing-variable warning for that server in `claude mcp list` and uses the unexpanded ${VAR} text as-is, so the server may then fail to connect or authenticate. Set the variable, or add a :-default for values that are not secret.

</details>

<details><summary>If project scope and local scope both define a server with the same name, Claude Code combines the two entries field by field.</summary>

Fields are never mixed. Claude Code uses the whole entry from the highest-precedence scope: local, then project, then user. If the two entries point at different endpoints, `claude mcp list` and /mcp warn about the clash, so you can remove the one you do not want.

</details>

<details><summary>I can support any custom token scheme by pointing the oauth settings at my identity system.</summary>

OAuth settings are for HTTP servers that use a real OAuth flow. When a script mints the token, pass it with dynamic headers. A dynamic header overrides a static header that has the same name.

**On the exam:** When a server uses its own token scheme and has no OAuth authorization server, choose headersHelper. Do not send auth through an extra middle service. Do not aim the oauth block at something that is not an OAuth server. Building the header at runtime is the supported method.

</details>

<details><summary>A brief description is fine, since the tool's name already explains its purpose.</summary>

The description is the main thing the model uses to pick a tool. A short one leaves the tool's behaviour and output unclear, so the agent falls back to a built-in tool it already knows.

</details>

**Part 2: How MCP servers appear to the agent: tools, descriptions, resources**

<details><summary>When the agent keeps using Grep and not a stronger MCP search tool, I should take Grep away.</summary>

The model picks tools by their descriptions. The main fix is a detailed MCP tool description: what it does, when to call it, what it returns, and its limits. This also keeps the built-in tool for the jobs where it is the better choice.

</details>

> **On the exam:** Connecting a server does not force the agent to use it, and it does not hide tools from other servers. Tools from all connected servers are offered together. The model must pick among them, and descriptions are all it has to go on.

<details><summary>Writing your own MCP server for a common integration such as Jira</summary>

Common integrations already have community MCP servers, and you should assess those first. A custom server makes sense only for team-specific workflows that no community server covers.

</details>

<details><summary>Storing team-wide MCP server settings in ~/.claude.json</summary>

~/.claude.json is a personal, user-level file. It is not under version control and not shared. Servers for the whole team go in .mcp.json in the project root.

</details>

<details><summary>Putting a token straight into .mcp.json because the repo is private</summary>

A private repo does not keep secrets safe. Every clone and every fork keeps the token in its history. Write ${GITHUB_TOKEN} so each developer sets the token on their own machine and no secret enters the repo history.

</details>

<details><summary><b>What the exam tests here</b></summary>

For questions about building versus reusing, the exam always prefers the practical option. When the integration is a standard one, "Evaluate community servers first" is always right. "Build custom" is right only if the scenario clearly states team-specific needs that community servers do not meet.

</details>

<a id="25"></a>

### 2.5 Picking Grep, Glob, Read, Write, Edit or Bash in Claude Code

<details><summary>To see which components have no test file, I should Grep the contents of each component for the word "test".</summary>

If tests follow a naming convention, this is a question about file paths. Run Glob once for the components and once for the tests, then compare the lists. Grep looks at file contents, and a component seldom refers to its own test.

**On the exam:** Ask yourself: is the answer in the file's name, or in its text? A name or path points to Glob; text points to Grep. Options that use Bash, or read every file, for either kind of question are nearly always the wrong answer.

</details>

<details><summary>replace_all: true only changes the first match, so it solves an Edit that failed because the text was not unique.</summary>

replace_all changes all matches. To change just one of several identical lines, add nearby context to old_string until only one place matches.

**On the exam:** There are three recoveries for a failed Edit, and the cause decides which. Text found more than once: make old_string longer. File changed on disk: Read it again. No unique anchor at all: Read the whole file, then Write it back. Any option where Write "replaces only that line" is wrong.

</details>

<details><summary>If Edit cannot find a unique anchor, I can call Write with only the fixed line.</summary>

Write overwrites the entire file with the content you pass. The correct fallback is to Read the whole file, then Write back the full file with your change in it.

**On the exam:** There are three recoveries for a failed Edit, and the cause decides which. Text found more than once: make old_string longer. File changed on disk: Read it again. No unique anchor at all: Read the whole file, then Write it back. Any option where Write "replaces only that line" is wrong.

</details>

<details><summary>The agent traces a flow best if it reads every file under src at the start.</summary>

Reading everything fills the context and hides the code that matters. Begin with the project's instructions, use Grep to find the entry point, then Read only the files on the call chain.

</details>

<details><summary>Finding callers of a function with Glob</summary>

Glob only matches file paths against a name pattern. It cannot look inside files for calls. Use Grep to search contents for function names, imports or error messages.

</details>

<details><summary>Using Read + Write for every change and never trying Edit first</summary>

Edit is quicker and uses less context, because it changes only the target text. Read + Write pulls the whole file in. Start with Edit. Read + Write is the fallback when Edit has no unique anchor, not the normal approach.

</details>

<details><summary>Making old_string longer, or turning on replace_all, when one occurrence alone must change and even the longest anchor still matches more than once</summary>

The exam guide gives Read + Write as the fallback when Edit lacks a unique anchor. The current docs, as of October 2026, suggest a longer old_string or replace_all. A longer old_string still needs to be unique, and replace_all changes all matches. So the answer here is Read, then Write.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam often shows a developer mixing up these tools on purpose. Within this task statement, meaning the section of the exam guide covered by this lesson, Grep versus Glob is the key distinction. Using Glob to find callers fails, since Glob does not look inside files. Using Grep to find test files by a name pattern can technically work, but the exam wants Glob.

For an Edit with no unique anchor, the guide gives one fallback: Read + Write. The exam's order has two steps: try Edit, and if it fails, use Read + Write. That first step matches how real work is done. The exam marks down Read + Write as a default choice, because it spends context tokens for nothing.

The deprecation question comes up again and again in exam prep. The right order is Grep first, then Glob. If some caller hides the function behind a new wrapper name, search for that name with Grep as well. Beginning with Glob is wrong.

</details>


## Domain 3: Claude Code Configuration & Workflows (20%)

<a id="31"></a>

### 3.1 The CLAUDE.md hierarchy: scopes, imports and rules files

<details><summary>When I push the project, my teammates also get the instructions I keep in ~/.claude/CLAUDE.md.</summary>

That file is personal. It sits on your own machine and applies to you in every project you open. Teammates only get project files that are committed to the repository.

**On the exam:** When two people on one repository see Claude act differently, check scope first, prompts second. Instructions that reach only some people are stored in an uncommitted place: ~/.claude/CLAUDE.md, ~/.claude/rules/, CLAUDE.local.md, or auto memory.

</details>

<details><summary>All CLAUDE.md files in a repository are loaded the moment a session begins.</summary>

At launch, Claude loads the files in the working directory and in its parent directories. A CLAUDE.md in a subdirectory loads only later, once Claude reads a file in that subdirectory.

</details>

<details><summary>./.claude/CLAUDE.md counts as user-level config, since it lives in a .claude folder just as ~/.claude/CLAUDE.md does.</summary>

./.claude/CLAUDE.md is a project location. It is an alternative to a CLAUDE.md at the repository root, and the team shares it through git. The only user-level file is the one in your home directory, ~/.claude/CLAUDE.md.

</details>

<details><summary>If I commit one identical CLAUDE.md to each repository, every developer is forced to follow compliance rules they can't delete.</summary>

Developers are free to change project files, and a project file only affects the repositories that contain it. To give every developer instructions they can't exclude, deploy a managed CLAUDE.md (at the managed policy location, or through the claudeMd key in managed settings). It loads before user and project files. For hard technical limits, such as blocking a tool or path, use managed settings.

</details>

<details><summary>Moving parts of CLAUDE.md out into @imported files cuts its context cost.</summary>

An imported file loads at launch, at the same time as the CLAUDE.md that pulls it in. Imports help you organise the content. They don't shrink it.

</details>

<details><summary>Believing that running /memory is what loads the configuration</summary>

In the exam guide, /memory is a diagnostic: it shows which files are in use. In current Claude Code, /memory opens your CLAUDE.md files for editing and manages auto memory, and /context all lists the memory files actually loaded. Neither command switches anything on. A file loads because of where it sits in the hierarchy.

</details>

<details><summary><b>What the exam tests here</b></summary>

Expect many questions on which level applies in which place, and on spotting a rule stored at the wrong level. Questions may use either of the two project-level paths.

The most common trap for Task Statement 3.1 is the newcomer who doesn't get the team's instructions. For months, one developer has seen Claude Code follow the team's conventions. Then a new developer clones the repo, and Claude ignores those conventions and behaves inconsistently. The cause is always the configuration hierarchy. The conventions were saved in the first developer's user-level file (~/.claude/CLAUDE.md), not in the project-level file. Git does not carry user-level files, so the newcomer never got them. The fix: move the conventions into project-level configuration.

Spot this pattern fast: if a question mentions a "new team member" and "inconsistent behaviour", ask where the configuration lives.

The exam also checks that you know the diagnostic commands don't load anything.

**Exam answer: /memory**

The exam guide (v1.0) was written before the work was split across two commands. In the guide, /memory is the command that reports which files are loaded. Pick /memory on the exam. In daily work, use /context all.

Where the /memory and /context facts come from: the Claude Code memory docs.

</details>

<a id="32"></a>

### 3.2 Custom slash commands and skills

<details><summary>Files in .claude/commands/ stay personal, so the only way to share something with the team through git is a skill.</summary>

The project's .claude/commands/ folder is committed like any other project file. Anyone on the team who pulls receives the identical slash command. A command stays personal only if it lives in ~/.claude/commands/.

</details>

<details><summary>If a skill runs on my machine, teammates will have it too after they pull the newest commit.</summary>

Teammates get a skill only when it is committed under the project's .claude/skills/. A skill in ~/.claude/skills/ is not part of the repository, so it exists only on your machine.

</details>

<details><summary>When a project skill in the repository and a personal skill share a name, the project skill wins.</summary>

Same-named skills follow a fixed order: enterprise beats personal, and personal beats project. So a personal skill with the same name silently takes the place of the team's skill for that one developer.

**On the exam:** Skills with the same name are ranked in a fixed order, and personal outranks project. They are never combined, and they never raise a conflict error. Reject any option saying the project skill "always takes priority".

</details>

<details><summary>With allowed-tools: Write Edit in the frontmatter, Bash and all other tools not on the list are taken away while the skill runs.</summary>

allowed-tools pre-approves the tools it names, so Claude can use them without asking once the skill is invoked. Tools not on the list still ask for permission. To take tools away from Claude while the skill is active, use disallowed-tools.

</details>

<details><summary>Setting disable-model-invocation: true stops a skill's exploration output from filling the main conversation.</summary>

disable-model-invocation decides only who may start the skill. Isolation comes from context: fork. It starts a subagent that has its own separate context, runs the skill there, and returns only the result.

**On the exam:** If a question asks how to stop long or exploratory skill output from filling the main session, so that only the result returns, choose context: fork. Invocation fields (disable-model-invocation, user-invocable) and the loading field (paths) give no context isolation.

</details>

<details><summary>Saving a single Markdown file straight into .claude/skills/ (for example .claude/skills/review.md) and expecting it to give a /review command</summary>

Both locations produce the same kind of command, but the file layout differs. A skill is a folder with a SKILL.md entry file inside (.claude/skills/review/SKILL.md). A single .md file makes a command only in .claude/commands/ (.claude/commands/review.md). A loose .md file placed straight into .claude/skills/ is not a documented skill layout, so don't rely on it.

</details>

<details><summary>Expecting skills to act like CLAUDE.md and guide every session</summary>

Skills are task workflows that load when needed. By default they don't shape every session. CLAUDE.md and .claude/rules/ enter context on their own. Put conventions that cover every edit in CLAUDE.md or .claude/rules/.

</details>

<details><summary>Letting a noisy codebase-analysis skill run inline in the main conversation</summary>

An inline skill dumps everything it outputs into the main conversation. That uses up context tokens and makes later answers worse. context: fork runs the skill in a separate subagent, so the long output stays there.

</details>

<details><summary>Writing task-specific procedures into CLAUDE.md</summary>

CLAUDE.md holds general standards that should always be loaded. Procedures for particular tasks (code review steps, analysis routines, brainstorming templates) go in skills, which run only when called.

</details>

<details><summary><b>What the exam tests here</b></summary>

The key idea is a workflow you call when needed versus configuration that is always present. The exam guide covers skills versus CLAUDE.md. Conventions that apply to every edit go in CLAUDE.md or .claude/rules/. When long output would crowd the main conversation, pick context: fork.

The exam guide (v1.0) lists three frontmatter options, and questions check those three. description is not one of them. For two of the three, choose the guide's answer, not how the product works today.

allowed-tools: the guide says this field limits which tools the skill can use. If asked what it does, answer "restricts".

argument-hint: according to the guide, this field asks the developer for needed parameters when they start the skill with no arguments. Give that as your exam answer.

On the exam, use the guide's description for both fields. In Claude Code today, allowed-tools pre-approves tools (disallowed-tools removes them) and argument-hint is an autocomplete hint.

</details>

<a id="33"></a>

### 3.3 Path-scoped rules: .claude/rules/ with paths globs

<details><summary>Breaking a long CLAUDE.md into @path imports lowers its context cost.</summary>

Imported files load together with the file that imports them. To keep instructions unloaded until Claude works on matching files, use a rule with a paths scope (or a CLAUDE.md inside that subdirectory, which loads on demand).

</details>

<details><summary>A rule is limited to certain files by any frontmatter key that lists globs, for example include:.</summary>

paths is the only frontmatter field Claude Code reads from a rule; any other key is ignored without an error, so the rule loads unscoped.

**On the exam:** If an option seems correct but uses another frontmatter key, such as include:, reject it because of the key. Rules accept only one frontmatter field: paths.

</details>

<details><summary>A pattern like terraform/* or src/api/*.ts also picks up files deeper down in subfolders.</summary>

One * covers a single directory level only. To match at any depth, use **, for example terraform/**/* or src/api/**/*.ts.

</details>

<details><summary>For test files scattered over many folders, the best approach is a CLAUDE.md in every test folder.</summary>

When one convention applies to many scattered places, a single path-scoped rule in the shared .claude/rules/ folder handles them all with one glob, for example **/*.test.tsx.

</details>

<details><summary>Writing conventions for one file type into the root CLAUDE.md</summary>

The root CLAUDE.md loads in every session, whatever files you touch. So Terraform conventions cost tokens even while you edit React components. Rules scoped by path are loaded just for the files you edit that match, which saves tokens.

</details>

<details><summary>Mixing up skills and path-specific rules for applying conventions automatically</summary>

Skills and .claude/rules/ can both switch on automatically through a paths field. The difference: once Claude reads a matching file, a rule stays in context as guidance and affects every edit. A skill is a task workflow loaded when needed. To load conventions automatically by file type, pick path-specific rules.

</details>

<details><summary><b>What the exam tests here</b></summary>

A frequent exam scenario: test files sit next to the code they test, spread over many directories. The correct answer is always path-specific rules with globs. The wrong options put the conventions in the root CLAUDE.md or in a CLAUDE.md in each directory.

Path-specific rules are one of the six task statements in Domain 3.

</details>

<a id="34"></a>

### 3.4 Plan mode or direct execution

<details><summary>No permission mode ever asks for approval of read-only commands, and that is the reason plan mode never prompts for them.</summary>

Plan mode allows reads because that is how this mode is defined. Read-only work runs unprompted only inside the working directories (plus any added with --add-dir or additionalDirectories). With permissions.blockReadsOutsideWorkingDirectories set, the file tools refuse reads outside them in every mode, bypassPermissions included.

**On the exam:** In plan mode, if Claude reads files freely but has not edited anything, the mode is doing its job. It has not quietly changed to acceptEdits, and no setting has disabled permission checks. Reading is permitted; edits wait until you approve the plan.

</details>

<details><summary>If the final diff will be small, I can skip plan mode, even when I still have to compare several competing approaches.</summary>

You pick plan mode because of the decision, not because of the diff size. When there are several valid approaches or architectural consequences, explore before you change code, so you don't commit to the wrong approach.

</details>

<details><summary>For a big restructuring, running headless with bypassPermissions and then reviewing the pull request can replace planning.</summary>

bypassPermissions is intended for isolated containers and VMs. It also means you see the design only after the code exists. With plan mode, the design is reviewed while edits are still blocked.

</details>

<details><summary>Plan mode reaches the same edits, just more slowly, so on a big change it only adds cost.</summary>

In plan mode, Claude explores and proposes an approach for you to approve before anything is changed. That avoids costly rework when the first direction proves wrong.

</details>

<details><summary>A task that begins in plan mode should remain in plan mode while it is implemented.</summary>

Plan mode blocks edits only until you approve the plan. After approval, Claude builds it with direct execution, following the plan. For instance, you tell it to implement the flow it planned.

</details>

<details><summary>Going straight to direct execution for architectural changes across many files</summary>

Changes across many files with several valid approaches need plan mode. With direct execution, you may find dependencies late and face expensive rework. When the task includes architectural choices or touches many files, plan first.

</details>

<details><summary>Choosing plan mode for a one-file bug fix that has a clear stack trace</summary>

A fix inside one function, with a known cause and a clear stack trace, is the textbook case for direct execution. When the problem, the location and the fix are all clear, plan mode is just extra overhead.

</details>

<details><summary>Running long codebase discovery inside the main conversation</summary>

Discovery output, such as file lists and code snippets, fills the context window and makes later answers worse. The Explore subagent does the exploring separately and sends back summaries, so the main context stays free for the implementation.

</details>

<details><summary>Beginning with direct execution and moving to plan mode only once complexity shows up</summary>

If the requirements already state the complexity (for example, restructuring a monolith), choose plan mode from the start. The complexity is a known fact, not a guess. Don't wait to be surprised.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam checks that you choose the correct mode for each task. The hybrid of planning and then executing appears often, and you need to recognise it: first plan mode, then direct execution, rather than just one of them. A frequent trap is moving from direct execution to plan mode too late.

Plan mode sits in Domain 3. That domain is 20% of the score.

</details>

<a id="35"></a>

### 3.5 Iterative refinement: examples, tests and interviews

<details><summary>If Claude misunderstands my written description of a transformation, I should rewrite the description with more detail.</summary>

When written instructions keep giving inconsistent results, stop describing and start showing. Give real inputs, each paired with the exact output you expect, and include the edge cases.

**On the exam:** It looks thorough to let Claude produce both the converter *and* the tests for it, using the outputs your prompt says to expect. It is not. The tests reflect Claude's reading of the same unclear description, so they pass even when the behaviour is wrong. You must supply the expected outputs. Claude Code's best-practices guide states the wider rule: have the work checked by a reviewer that didn't write it, such as a fresh subagent or a second session.

</details>

<details><summary>I get independent verification if Claude writes the code and also its own unit tests, using expected outputs from my prompt.</summary>

Those tests reflect Claude's own reading of the same unclear requirements. They may pass even though the behaviour is wrong. The expected outputs must come from you, or from some other checker, not the agent that wrote the code.

**On the exam:** It looks thorough to let Claude produce both the converter *and* the tests for it, using the outputs your prompt says to expect. It is not. The tests reflect Claude's reading of the same unclear description, so they pass even when the behaviour is wrong. You must supply the expected outputs. Claude Code's best-practices guide states the wider rule: have the work checked by a reviewer that didn't write it, such as a fresh subagent or a second session.

</details>

<details><summary>Putting a try/except around a failing transformation, and logging the bad records, is a fine way to deal with an edge case.</summary>

This hides the symptom, but those records still don't migrate. Show Claude the failing input and the output you expect, and ask it to fix the underlying cause.

**On the exam:** It looks thorough to let Claude produce both the converter *and* the tests for it, using the outputs your prompt says to expect. It is not. The tests reflect Claude's reading of the same unclear description, so they pass even when the behaviour is wrong. You must supply the expected outputs. Claude Code's best-practices guide states the wider rule: have the work checked by a reviewer that didn't write it, such as a fresh subagent or a second session.

</details>

<details><summary>Sending the whole test output, with all the failures, in a single message is always the fastest way to iterate.</summary>

Group failures together only when their fixes affect each other. Fix unrelated failures one by one, so you can confirm each fix separately.

</details>

<details><summary>Giving Claude related fixes in separate messages, one after another</summary>

Fixes that affect each other must be seen at once. Sent separately, one fix aims at a state that the following fix then changes. Send related problems together in one detailed message, and handle unrelated ones in sequence.

</details>

<details><summary>Picking the interview pattern even though the developer knows exactly what the transformation should be</summary>

The value of interview questions is surfacing points the developer has not thought of, and in this case there are none. When a known transformation is being misunderstood, the fix is concrete input and output examples.

</details>

<details><summary><b>What the exam tests here</b></summary>

Expect to choose which technique to reach for first in each case. The answer marked correct matches this table:

Situation · Technique

A written description is understood differently on each attempt · Concrete input and output examples

A complicated transformation full of edge cases · Test-driven iteration

You are working in a domain you don't know · Interview pattern

Several issues that affect one another · Batched feedback (a single message)

Several unrelated issues · Feedback one at a time

All of these techniques are part of Domain 3 (Claude Code Configuration & Workflows).

</details>

<a id="36"></a>

### 3.6 Running Claude Code headless in CI: -p, tool permissions, JSON output

<details><summary>Adding -p on its own is enough for a CI job that must edit files and run tests.</summary>

-p only makes the run non-interactive. In a -p run, a tool call that needs approval is denied unless --allowedTools, a permissions.allow rule, a hook or a mode such as acceptEdits approves it, so the job can end without doing its work.

</details>

<details><summary>When I use --json-schema, the result field holds the findings in the schema's shape instead of text.</summary>

Data that matches the schema is placed in its own field, structured_output. Read it with jq '.structured_output', not with '.result'.

</details>

<details><summary>The Action can post inline comments as long as a skill lists the inline-comment tool in its allowed-tools frontmatter.</summary>

The Action launches the inline-comment MCP server only if that tool is named in --allowedTools inside claude_args.

</details>

**Part 2: CI reviews and test generation: context from CLAUDE.md, fresh reviewers and re-runs**

<details><summary>Making CLAUDE.md longer and more complete always gives better CI results.</summary>

A longer file costs more context in each run, and Claude follows it less closely. Keep CLAUDE.md short, and move rules for particular areas into path-scoped files.

</details>

<details><summary>The session that wrote the code makes the best reviewer, since it already knows the change.</summary>

The docs recommend a reviewer that didn't write the code, such as a fresh subagent or a second session. It isn't swayed by the reasoning that produced the change.

</details>

<details><summary>Picking CLAUDE_HEADLESS=true, --batch or redirecting stdin to keep a CI job from waiting for input</summary>

CLAUDE_HEADLESS and --batch are not real. Redirecting stdin is a Unix trick that does not properly deal with Claude Code's command syntax. With -p, Claude Code handles the prompt, writes its answer to stdout, and quits. It never waits for user input.

</details>

<details><summary>To avoid repeated findings, reviewing just the diff of the new commit, or resuming the session from the first run</summary>

A diff of only the new commit hides earlier findings the contributor still hasn't fixed. A resumed session brings along old tool results from the first run, about code that has changed since. Instead, start a fresh run on the whole PR, give it the earlier findings, and ask only for issues that are new or still open.

</details>

<details><summary><b>What the exam tests here</b></summary>

Task Statement 3.6 covers five concepts on the exam. The -p flag is the most directly tested fact in all of Domain 3: when a CI job waits for input, the fix is -p. CLAUDE_HEADLESS=true and --batch are not real. Pointing stdin at /dev/null is not a proper fix for Claude Code's interactive mode.

The exam checks session isolation in CI/CD scenarios in particular. You also need to know the headless flags, and the guide covers appending versus replacing. Expect a question on when to use the Batch API.

The guide does not cover GitHub Actions or worktrees, but both are worth learning. Worktrees are not mentioned in the guide. However, big refactors use parallel Claude Code sessions, so worktrees show up in the practice questions.

</details>


## Domain 4: Prompt Engineering & Structured Output (20%)

<a id="41"></a>

### 4.1 Clear review criteria that reduce false positives

<details><summary>Telling a noisy reviewer to be conservative, or to report only findings it is highly confident about, will lower its false positives.</summary>

Words about confidence do not tell the model which code is a real issue. So it keeps making the same wrong calls. It may also start to hide genuine bugs of lower severity. State the bar as concrete categories instead.

**On the exam:** An option that tries to cut noise by adding words about confidence or caution is the distractor. The right option swaps that judgment for a concrete rule on what to report.

</details>

<details><summary>A reviewer should flag any code that differs from the style used most often in the nearby file.</summary>

The nearby code may itself be old or inconsistent. Judge code against the project's written standard instead. Claude Code's Code Review works the same way: it reads CLAUDE.md as project context and flags changes that clearly break its rules.

</details>

<details><summary>Keeping categories apart works fine with prose paragraphs that start with the category name, or with one combined set of examples at the end.</summary>

Put each category's rules and examples inside its own named XML tag. Then the limits are clear, and the thresholds of one category do not spill into another.

</details>

<details><summary>Words like "serious" or "important" are enough to define a severity level.</summary>

Vague labels let every run pick its own threshold. Define each level by its consequences and by named patterns, and add a code sample per level. Then classification stays consistent.

</details>

> **On the exam:** Turning a category off is a temporary step with a goal. It keeps developers trusting the other categories while you rewrite that category's criteria. It does not say the category is unimportant. It also does not replace fixing the prompt.

<details><summary>Believing that a confidence threshold solves false positives</summary>

The confidence an LLM reports about itself is badly calibrated. Clear criteria with concrete code samples beat filtering by confidence. Routing by confidence can help, but only once the criteria exist.

</details>

<details><summary>Leaving every review category switched on while you tune the ones with many false positives</summary>

Many false positives in a single category make developers distrust ALL categories. Switch the noisy categories off for a while, improve their prompts, and trust in the whole system comes back.

</details>

<details><summary><b>What the exam tests here</b></summary>

Vague instructions sound sensible, so they show up as wrong answers on the exam. A common lure is "only report high-confidence findings". Keeping just the confident findings feels like sound engineering, which is why it tempts. Many questions also check that you know false positives in one category lower trust in all of them.

</details>

<a id="42"></a>

### 4.2 Few-shot examples for steady output and unclear cases

<details><summary>When the output format varies, I should write a longer, more exact description of every field and where it goes.</summary>

If detailed rules are already in place and the format still wanders, add examples written in the exact target format. This is the most dependable fix, since the model can copy what it sees.

**On the exam:** If a question says the rules are already detailed but the format is still inconsistent, pick the option that adds examples in the target format. Changing temperature, writing a longer checklist or adding a second call to reformat all fail to give the prompt a concrete picture of the output.

</details>

<details><summary>Adding an example pair for every edge case I have met gives the model the widest coverage, so more examples are always better.</summary>

A complete catalogue of cases teaches the model to match, not to judge. A small set of typical examples that explain the reasoning for each decision carries over better to unseen inputs.

</details>

<details><summary>When examples make some inputs worse, the task is not a good fit for examples and I should drop them.</summary>

Such regressions usually mean the examples share a feature by accident, for example the same length or language. Make the examples more varied. Do not remove them.

</details>

<details><summary>To prevent invented values in extraction, I should show only tidy examples in which every field holds an exact value.</summary>

If every example is exact, the model learns that it must always be exact. Add examples where a vague or missing value is reported honestly. Also tell the model clearly that it may say it is unsure.

</details>

<details><summary>Trying to fix inconsistent judgment calls with a confidence threshold</summary>

Confidence thresholds are badly calibrated and miss the real cause. Few-shot examples that show the right judgment on unclear cases teach the model to decide consistently.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam describes cases where detailed instructions still give inconsistent results. It then asks whether you would write more instructions or give the model few-shot examples. Nearly always, the answer is few-shot examples. The exam also checks that you spot when a different technique fits better:

Problem · Right technique

Output format varies between runs · Few-shot examples

JSON comes back malformed · tool_use with JSON schemas

Model invents values for missing fields · Optional or nullable fields in the schema

Model picks the wrong tool · Improve the tool descriptions first, then add few-shot

Model misses facts buried in narrative text · Few-shot examples of extracting from narrative

Extracted items do not add up to the total · Validation-retry loop

</details>

<a id="43"></a>

### 4.3 Structured output through tool use and JSON schemas

<details><summary>Even with a forced tool_choice, Claude can still write out its reasoning as text ahead of the call if I ask for it.</summary>

With any or tool, the API makes Claude's response start with the tool call. No natural-language text comes before the tool_use block, even if you ask for it. To get commentary you must use auto, and then the call is no longer guaranteed.

**On the exam:** For the exam, forcing tool choice is how you guarantee one specific extraction. In today's API, some newer models (listed on the Define tools page) reject any and tool with a 400 error. There, the documented replacement is auto plus strict tool use, with the tool named in the prompt.

</details>

<details><summary>Setting tool_choice to any on its own guarantees that extract_metadata runs first, provided it is registered.</summary>

any forces Claude to use a tool, but Claude still chooses which one. It might call summarize_document or translate_text. Only naming the tool in tool_choice guarantees extract_metadata.

**On the exam:** For the exam, forcing tool choice is how you guarantee one specific extraction. In today's API, some newer models (listed on the Define tools page) reject any and tool with a 400 error. There, the documented replacement is auto plus strict tool use, with the tool named in the prompt.

</details>

<details><summary>The more fields I mark as required, the more complete and reliable the extraction becomes.</summary>

If the document has no value for a required field, the only output that passes the schema is an invented value. Make fields optional or nullable when the document might not contain them.

</details>

<details><summary>If all extracted records pass strict schema validation, the extraction must be right.</summary>

Strict mode only guarantees structure: field types, the presence of required fields, and a tool name that exists. Wrong category labels, totals that do not add up and values placed in the wrong field all still pass.

</details>

<details><summary>Expecting tool_choice 'auto' to guarantee that a tool is called</summary>

With 'auto' the model may not call the tool at all. The exam guide says to use 'any' when there are several schemas and the document type is unknown. In today's API, some newer models refuse 'any' and 'tool' with a 400 error (see Current state). For those models, use 'auto' with strict: true and name the tool in the prompt.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam relies on the two-tier hierarchy and on three tool_choice modes. Use them in your answers even where the API has moved on (see Current state). For guaranteed structured output on an unknown document type, the answer is any. The common trap is thinking that tool_use stops every extraction error.

**Current state**

Exam guide v1.0 describes the hierarchy in two tiers. Current state (checked 5 December 2026): two newer API controls came after the guide. One is strict: true on a tool definition, which the guide's appendix calls "strict mode for syntax error elimination". The other is output_config.format, which shapes the response itself, not a tool call. The docs also list a fourth tool_choice mode, {"type": "none"}. It stops tool calls and is the default when no tools are passed. The guide has only three modes, so use three in your answers.

The Define tools page (checked 5 December 2026) lists Claude Fable 5.2, Mythos 5.2, Opus 5.5, Sonnet 5.5, Fable 5.1 and Mythos 5.1. On these models, a forced {"type": "any"} or {"type": "tool"} fails with a 400 error. With manual extended thinking (thinking type enabled), both fail on every model. On models that accept a forced call, it also skips thinking. For these cases the docs say to use "auto" with strict: true. If the response itself must have a fixed JSON shape, use output_config.format. Older models such as Claude Opus 5 and Sonnet 5 still accept any and tool.

</details>

<a id="44"></a>

### 4.4 Validation, retry loops that show the error, and extraction that corrects itself

<details><summary>Strict tool use guarantees output that matches the schema, so the extracted values are right and I do not need to validate them further.</summary>

Constrained decoding only ensures field types, the presence of required fields, and correct syntax. Links between fields are semantic, for example line items that must sum to the total. Your own validation code must check those.

**On the exam:** When each field is valid by itself but the values contradict each other, choose a semantic check in your own code. For example, recompute the sum and compare it with the stated total. A tighter schema, more prompt examples or a retry at temperature 0 are distractors, because none of them notices the mismatch.

</details>

<details><summary>In a retry message I only need to list the validation errors, since the model remembers what it extracted.</summary>

A new follow-up request keeps nothing from the earlier attempt. If you leave out the source document and the extraction that failed, the model cannot compare its fix with the source. It also cannot keep the parts it already got right.

</details>

<details><summary>If a required field is still blank after many retries, a tighter schema, a clearer scan or a larger model will fill it in the end.</summary>

When the value is missing from the source, no extraction attempt can produce it. Mark the field optional, end the retries, and hand the record to someone able to find the value.

**On the exam:** Start by finding the cause of the failure. Suppose the value is in the document the model was given, and only its format or position came out wrong. Then a retry with feedback can fix it. If the value is in nothing the model was given, reject every option that retries again, uses a bigger model or enhances the image. Stop and escalate instead.

</details>

<details><summary>To study which findings developers reject as false positives, a dismissal_reason field or a confidence field is enough.</summary>

You need a field like detected_pattern that records which code construct each finding is about. Only that lets you group rejections by a cause you can fix in the review criteria.

</details>

<details><summary>Retrying without telling the model the exact validation error</summary>

A plain retry with no error feedback repeats the same errors. To correct itself, the model must see precisely what failed, for example 'the line items add up to £450, but the document states a total of £500'.

</details>

<details><summary>Retrying, or choosing one of the values, when the document disagrees with itself</summary>

A retry cannot fix a conflict that is inside the source, and choosing one value is a guess. Capture both values, using calculated_total and stated_total or a conflict_detected flag, and send the case for review.

</details>

<details><summary><b>What the exam tests here</b></summary>

In this task statement, the exam tests the limit of what retries can fix more than any other idea. It shows both kinds of failure and expects you to say which one a retry can fix. It also checks that you know tool_use fixes schema syntax errors but not semantic errors. This deliberately overlaps with Task Statement 4.3. In its hands-on exercise for this task statement, the exam guide mentions Pydantic next to JSON Schema. Its advice: when validation with Pydantic or JSON schema fails, make a further request that includes the document, the extraction that failed and the precise validation error.

**Current state: parsing in the SDK and strict tool use**

Current state (checked 5 December 2026): in the Python SDK, client.messages.parse(..., output_format=Invoice) sends the Pydantic model's schema as output_config.format and gives back a validated Invoice instance through parsed_output. At the same check, strict: true on a tool definition (strict tool use) makes the API guarantee tool inputs that match the schema, using the same grammar-constrained sampling as structured outputs. You still need semantic validation with either feature. The API makes sure the shape is right. Your own checks make sure the values make business sense. If either check fails, the retry loop handles it.

</details>

<a id="45"></a>

### 4.5 Message Batches API: cost, latency, schedule and resubmitting failures

<details><summary>A custom_id can be any readable label, and it may contain spaces, slashes, colons or hashes.</summary>

custom_id allows only letters, digits, hyphens and underscores, from 1 to 64 characters. Any other character makes validation fail.

</details>

<details><summary>Most batches are done within an hour, so polling the Batches API works for a blocking step such as a pre-merge gate.</summary>

The 24-hour figure is when requests expire. It is not a latency promise. Under heavy demand processing can slow down and requests can expire. Put blocking work on the synchronous Messages API.

</details>

<details><summary>A batch request can run my app's tool-calling loop and execute tools between turns until the job finishes.</summary>

Each batch request runs once and returns. The client has no way to run a tool and send back its result in the middle of a request. Keep multi-turn client tool loops on the synchronous API.

</details>

<details><summary>Results arrive in submission order, so line n of the results matches request n.</summary>

There is no guaranteed order for results. Match each result to its request by custom_id.

</details>

<details><summary>If a few requests fail, I should send the whole batch again, or change the failed requests inside the existing batch.</summary>

Each failure affects only its own request, and you cannot change a batch after submitting it. Create a new batch that contains just the failed custom_ids, each one corrected.

</details>

> **On the exam:** No cap of 1,000 or 500 batch requests per hour exists. One batch can hold up to 100,000 requests and 256 MB. Other rate limits apply to the HTTP calls and to how many requests are queued for processing. Batches usage does not use up your Messages API rate limits.

<details><summary><b>What the exam tests here</b></summary>

In this task statement, the exam tests the matching rule more than anything else. If someone proposes moving all work to batch to save money, the right answer keeps blocking workflows synchronous and batches only the work that can wait.

The tool limitation is tested directly too. If a batch workflow must call external tools while it runs, that step needs the synchronous API. A scheduling question may start from an SLA and ask you to work out how often to submit.

**Current state**

Exam guide v1.0 states the limitation as this lesson does, and that is the answer to give. Current state (checked 5 December 2026): the batch processing docs from Anthropic treat the limitation differently for each tool type. Server tools run the same server-side agentic loop inside a batch request as in a synchronous call. These are web search, web fetch, code execution, MCP connectors, advisor and tool search. Results can come back with stop_reason: "pause_turn", and you resume that turn with a follow-up request. Client tools are tools your own code runs, and they still cannot finish a loop inside a batch item. The request stops at tool_use. You fetch the result, run the tool, and send a follow-up request. For a tool your own code runs (an internal lookup, a database query), the guide and the docs say the same. On the exam, give the guide's answer.

</details>

<a id="46"></a>

### 4.6 Independent reviewers and code review in several passes

<details><summary>Raising extended thinking, or telling the session that wrote the code to critically re-examine its design choices, is as good as an independent review.</summary>

Both happen in the same context as the original reasoning. So the check leans on the very arguments it should challenge. An independent review needs a new context that cannot see how the author reasoned.

</details>

<details><summary>If I resume the subagent session that wrote the code and ask it to review its diff, that is an independent review, because a subagent does it.</summary>

A resumed session carries its earlier conclusions along. A reviewer that gates merges needs a new session with no context carried over.

</details>

<details><summary>When the per-file passes conflict, the session that wrote the code should settle it, because it knows why the code looks the way it does.</summary>

Asking the author reintroduces self-review bias. Also, neither per-file pass saw the full data flow. Run an integration pass across files that looks at both of them at once, and let it give the one recommendation.

</details>

<details><summary>Asking the finding pass for caution, or for high-severity issues only, makes a multi-pass review better by removing noise early.</summary>

The model may spot bugs and then hold back those under the stated bar, which lowers recall. Let the finding pass aim for full coverage and add a confidence to each finding. Let a separate verification step do the filtering.

**On the exam:** Claude Code's Code Review fits a scenario that needs findings checked independently before anyone sees them, where the team accepts the wait and the cost. Several agents search in parallel, a verification step drops false positives, and the rest are deduplicated and ranked by severity. Usage credits pay for it. It posts inline comments, a summary and a check run, and by itself it does not approve or block a PR.

</details>

<details><summary>Reviewing a large change across many files in a single pass</summary>

One pass over many files spreads attention thin. Depth varies, bugs are missed and findings contradict each other. Use local passes per file and then one integration pass across files.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam checks this rule directly. The right way to raise review quality is a separate model instance. Adding an instruction such as "please review carefully" to the same session is wrong. Relying on extended thinking inside the session that wrote the code is wrong too. In both cases the original reasoning stays in context.

For big reviews across many files, a known wrong option is to switch to a more powerful tier of model whose context window is bigger. The exam also tells apart raw confidence scores and thresholds that have been calibrated. Raw scores are not calibrated, so automated decisions cannot rely on them. Calibrated thresholds are tested against labelled sets, so you can use them for routing.

</details>


## Domain 5: Context Management & Reliability (15%)

<a id="51"></a>

### 5.1 Keeping key facts safe in long conversations

<details><summary>Once the first turn is done, I only need to send the latest user message, since the model keeps track of what came before.</summary>

The Messages API is stateless. It remembers nothing between calls. To stay coherent, each request must include the full conversation so far.

</details>

<details><summary>Switching to a model with a bigger context window solves summaries that drop amounts and dates, since summarizing can begin far later.</summary>

A bigger window only delays the point where summarizing starts, so the loss is postponed, not prevented. Recall also drops as the context fills. Exact facts are safe only in a structured record kept apart from the history that gets summarized.

</details>

<details><summary>Keeping just the first 1,000 characters of each long tool output, or having another model summarize it, trims as well as picking fields does.</summary>

Truncation keeps what appears first, not what is important. A model summary makes exact values fuzzy. Parse the result in code and keep only the needed fields: values stay exact and you still save tokens.

</details>

<details><summary>If the synthesizer overlooks a middle section, I can fix it by putting that section last in the input.</summary>

Some other section then lands in the middle and gets missed. Put a summary of key findings at the start and give every detailed section a clear header. That protects all findings.

</details>

<details><summary>Believing rolling summarization is safe for transactional data</summary>

Summarizing reliably wipes out numbers, dates and exact identifiers. Keep these in a persistent case-facts block that sits outside the summarized history.

</details>

<details><summary>Believing the 'lost in the middle' problem goes away if I tell the model to attend to all of the input</summary>

This effect comes from the position of information in the input, so prompt reminders do not fix it reliably. The fix is structural: put key findings at the start and use clear section headers.

</details>

<details><summary>Leaving full tool results in context in case the model needs them later</summary>

Lookups that return 40+ fields, kept untrimmed, use up the token budget over several turns. Cut each result to the fields that matter before it goes into the conversation history.

</details>

<details><summary>Dropping parts of the conversation history selectively and assuming nothing is lost</summary>

The Messages API is stateless, so whatever the application leaves out of a request is gone for that call. Deliberate tools exist, such as compaction and context editing (in beta, it clears old tool results), but dropping messages ad hoc, with no plan for what must survive, loses facts. Keep exact facts in a case-facts block that every request carries.

</details>

<details><summary><b>What the exam tests here</b></summary>

A common question shows an agent that forgets amounts or dates once history is summarized. The correct fix is a persistent case-facts block. Wrong options include telling the model to focus on everything, and holding on to whole tool results just in case. Dropping history ad hoc is also wrong: the API is stateless, so anything not sent is lost.

**Scope**

The guide's out-of-scope list rules out "prompt caching implementation details (beyond knowing it exists)". The exam only tests that caching exists and what it is for.

</details>

<a id="52"></a>

### 5.2 When to escalate and how to resolve ambiguity in support agents

<details><summary>If a customer wants a human for an easy problem, the agent should try a quick fix first, because it can likely solve it faster than a person.</summary>

When a customer explicitly asks for a human, hand off at once and do not investigate first. Once the customer has stated what they want, the simplicity of the issue is irrelevant.

</details>

<details><summary>If policy only covers price adjustments on our own site, the agent can refuse a competitor price-match request, or approve it after checking the lower price.</summary>

When policy is silent on a request, it neither allows nor bans it. Refusing creates a rule that does not exist. Approving, even with the price checked, binds the company without authority. Send the case to someone who has the authority to decide.

**On the exam:** Watch for options that fill a policy gap by guessing what the policy likely intended. Any option that interprets policy for the company, in a lenient or a strict direction, is wrong. The right option passes the decision to a person with the authority to make it.

</details>

<details><summary>An obviously angry or annoyed customer should be escalated, since negative sentiment proves a human is needed.</summary>

Sentiment is not a measure of case complexity. If the agent can handle the issue and the customer has not requested a person, the agent recognizes the frustration, solves the problem, and mentions that a human is available if wanted.

</details>

<details><summary>If a lookup returns more than one customer, the agent can safely choose the newest or fullest record and continue.</summary>

No rule of thumb tells you which record is the person in the chat. The agent asks for one more identifier, for example a phone number, booking reference or ticket number. It continues only when a single record matches.

</details>

<details><summary>Confidence scores the model reports about itself are a reliable signal for escalation</summary>

LLMs are often poorly calibrated about their own confidence. They can be sure of themselves on hard cases and unsure on easy ones. Route using explicit criteria instead, and add few-shot examples to the system prompt.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam checks when to escalate, when to handle a case alone, and which popular triggers are unreliable. You must spot both unreliable triggers as anti-patterns: common approaches that fail. A typical question describes the exact failure of self-reported confidence: easy cases get escalated while the agent tries to handle hard ones itself.

</details>

<a id="53"></a>

### 5.3 How errors spread in multi-agent systems

<details><summary>Swapping a free-text error for a fixed status code like UNAVAILABLE is all the coordinator needs, since software can reliably branch on it.</summary>

Code can branch on a status code, but the code alone does not say why the call failed, what was tried, or what came back. To choose a recovery, the coordinator needs the failure category, the query attempted, any partial results, and possible alternatives.

**On the exam:** If a question asks which error payload helps the coordinator recover best, choose the one that lets it decide its next step: failure category, action attempted, partial results and alternatives. Options built on raw traces, timing data, audit detail or one status code describe the failure but do not make recovery possible.

</details>

<details><summary>If a source is unreachable, returning an empty success is the safe option, because the pipeline keeps going without errors.</summary>

A success with no data tells the coordinator the source was searched and had nothing. The gap becomes a false claim of coverage, and later steps cannot tell it apart from a real 'no results'. Report it as an error, with context.

</details>

<details><summary>Since hiding errors is wrong, the careful fix is to stop the whole workflow the moment any single subagent fails.</summary>

Halting on one failure is the opposite anti-pattern. It throws away good results from the sources that worked. Return the failure with context and keep the finished work. The coordinator can then recover or mark the gap.

</details>

<details><summary>To be reliable, a subagent should pass every failure straight to the coordinator, or keep retrying everything with backoff until it works.</summary>

Temporary failures, such as rate limits (HTTP 429) or an overloaded API (529), deserve a few local retries with backoff. Failures that retrying will not fix, such as an invalid credential (401), go straight to the coordinator with the attempts made, partial results and alternatives.

</details>

<details><summary>Treating a valid empty result as a failure and retrying it</summary>

When a valid query finds no matches, the empty result is the answer itself. The query ran without problems. A retry just burns time and resources, because the same query will come back empty every time.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam tests two anti-patterns: hiding a failure (for example an empty success) and stopping the whole workflow because one subagent failed. It tests what a useful error report contains. It also tests the difference between an access failure (the source could not be searched) and a valid empty result (it was searched and nothing matched). If a subagent times out, the right answer is that it returns structured error context, so the coordinator can choose how to recover.

</details>

<a id="54"></a>

### 5.4 Context management when exploring large codebases

<details><summary>When a long session begins talking about 'typical patterns' instead of real classes, moving to a bigger model or a higher output token limit brings back accurate recall.</summary>

Recall drops as the context grows. Anthropic calls this context rot and says it shows up in all models, to different degrees. A bigger model or a higher output limit does not change that. Save findings to notes files and keep noisy output out of the main context.

</details>

<details><summary>A huge search can run in the main agent, followed by compaction, with the same result as handing it to a subagent.</summary>

Compaction comes after the flood: the noisy output has already filled the main context, and the summary may lose details. A subagent runs the search in its own context window, and only its final result returns to the main agent.

</details>

<details><summary>Subagents running at the same time should all write into a single shared scratchpad, giving the coordinator just one file to read.</summary>

Parallel subagents run independently and simultaneously. Each one should write to its own file with a unique name. The coordinator combines the files after all of them finish.

</details>

<details><summary>After the agent saves key findings to a scratchpad, it can rely on memory for later questions. The file is only needed after a crash.</summary>

In a long session, recall is exactly what gets worse. Notes help only when the agent reads them again before it answers any question that relies on an earlier finding.

</details>

<details><summary>Running /compact with focus instructions is enough to keep an exact configuration value safe.</summary>

/compact always produces a summary, and any summary can drop a detail that only matters later. Write exact values to a notes file. Use /compact to free up space.

</details>

<details><summary>After the coordinator crashes, the safest way to recover is to rerun all subagents from the start.</summary>

The manifest lists which agents completed and where their exports live. The coordinator loads this state, skips finished work, and adds the saved findings to the prompts for agents that still have to run.

</details>

<details><summary>Expecting subagents in the next phase to inherit the history of phase one, or giving each one the whole transcript</summary>

A standard subagent starts with a fresh context. It sees only the task prompt it is given, not the parent's history (Claude Code's forked subagents are an exception). Copying the whole transcript into each one wastes its budget. Summarize the key findings and put that summary into each subagent's starting prompt.

</details>

<details><summary>Restarting a session to cure context degradation without first saving state</summary>

A restart throws away everything the session learned. Save findings first in scratchpad files and state manifests, then restart and load them into the new session.

</details>

<details><summary>Running /compact only when the context limit is reached</summary>

Claude Code compacts automatically near the limit, but quality has been dropping long before that. In long sessions, compact at natural break points (with focus instructions), and use /clear between unrelated tasks.

</details>

<details><summary><b>What the exam tests here</b></summary>

Questions usually show the symptom: the agent talks about "typical patterns" rather than the classes it found before. The right answer is notes (scratchpad) files that the agent rereads. One wrong option moves to a bigger context window, but recall still drops as any window fills. Another restarts without saving state, which loses the findings. Subagents exist mainly to isolate context, not only to run work in parallel. Compact at break points rather than waiting for the limit.

</details>

<a id="55"></a>

### 5.5 Routing to human review and calibrating confidence in extraction

<details><summary>A high overall accuracy, such as 97%, proves we can cut human review across the entire pipeline.</summary>

Common document types and fields dominate the overall number. Measure accuracy per document type and per field. Cut review only for segments that pass the bar by themselves.

</details>

<details><summary>If the model reports 0.9 confidence, the field is right 90% of the time, so I can use the score as a threshold as is.</summary>

Self-reported model confidence is not calibrated out of the box. Set thresholds by checking scores against ground truth from a labeled validation set, often field by field.

**On the exam:** Picture reviewers reporting that fields with a score of 0.9 or more are often wrong, so they now re-check everything. The likely root cause: nobody calibrated the threshold against labeled data, or the calibration no longer fits today's documents. Raising the threshold before measuring just shifts the problem.

</details>

<details><summary>Once high-confidence extractions are accepted automatically, no human needs to check them again.</summary>

Calibration drifts over time and new kinds of errors show up. Keep running stratified random sampling on auto-accepted output to keep measuring its error rate.

</details>

<details><summary>Splitting reviewer time equally across all extractions</summary>

An even split spends effort on high-confidence items. Point scarce reviewer time at the most uncertain items, where a human adds the most value.

</details>

<details><summary><b>What the exam tests here</b></summary>

The exam checks when and how to use human reviewers well, and how to spend their limited time. Wrong answers trust the overall accuracy figure, take samples from low-confidence items alone, rely on raw confidence scores as they are, or divide reviewers evenly.

</details>

<a id="56"></a>

### 5.6 Provenance in multi-source synthesis: mapping claims to sources, conflicts and dates

<details><summary>A list of all documents a subagent read is enough provenance for what it found.</summary>

A bibliography cannot show which document each claim came from. Real provenance links every claim to its own source and a supporting excerpt.

**On the exam:** When an answer option reports lost provenance, see whether the fix links each claim to a source plus an excerpt. Lists of consulted documents, agent IDs, timestamps, or quotes without a source name all sound close. None of them shows the origin of any single claim.

</details>

<details><summary>Averaging two credible figures that conflict and citing both sources gives a fair middle ground.</summary>

The average is a new number that no source reports, so no quote backs it up. Give both values, each with its attribution, and mark the conflict.

</details>

<details><summary>When two reports give different values for a statistic, the subagent should keep the most recent one and drop the others.</summary>

Once dates are attached, the older value shows a trend; it is not a mistake. Subagents should capture the publication or collection date for every figure and pass all figures on. Then the coordinator can read the differences over time.

</details>

<details><summary>A synthesis agent should restate source findings in a single, uniform, confident voice.</summary>

Rewording strips out how each source framed its claim and its methodology caveats. Basing the output on exact quotes keeps it anchored to the real claims of each source.

</details>

<details><summary>Treating different numbers from different sources as contradictions</summary>

Numbers often differ because the publication or data collection dates differ. Make dates a required part of structured output so differences over time are read correctly.

</details>

<details><summary>Showing every content type in one format (only prose, only tables, or only lists)</summary>

Tables suit financial data, prose suits news, and structured lists suit technical findings. Forcing everything into one format makes the output harder to read and understand.

</details>

<details><summary><b>What the exam tests here</b></summary>

Questions cover keeping attribution through synthesis, sources that conflict, and how dates stop false contradictions. If a synthesis agent chooses one of two credible values, the correct answer labels both with attribution and dates. Wrong options take the newest, the average, or the most authoritative value. Forcing every content type into a single format is wrong too.

</details>


[← Study guide](README.md)
