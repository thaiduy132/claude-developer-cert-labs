# CCDV-F: the one-hour bridge from CCAR-F

**For:** someone who has passed CCAR-F and wants focused preparation for Claude Certified Developer — Foundations.  
**Study time:** 50 minutes of learning + 10 minutes of recall.  
**Prepared:** 1 November 2026.  
**Basis:** all 110 questions in your practice PDF (CCDV-F_Questions_and_Answers.pdf), using its JSON export (questions.json) for question-level analysis, plus official documentation linked below.

This is a knowledge guide, not a condensed answer dump. The priorities come from your practice bank; they are not official exam domain weights. Passing CCAR-F lets us spend less time on basic orchestration and more time on implementation, failure handling, configuration, and operations. The practice bank is third-party material and identifies Q54–56 as illustrative samples. Learn the reasoning rather than treating every supplied answer as authoritative.

## Your 60-minute route

| Minutes | Read | What you should be able to do |
|---|---|---|
| 0–3 | 1. Developer mindset | Identify the requirement and enforce the right boundary |
| 3–11 | 2. Prompts and output contracts | Produce usable data and handle invalid output |
| 11–19 | 3. Tools and integration | Choose the right extension and handle tool calls |
| 19–28 | 4. Claude Code and permissions | Distinguish instructions, settings, hooks, and approvals |
| 28–36 | 5. Context and sessions | Keep relevant state without leaking or overloading context |
| 36–44 | 6. APIs, cost, and failures | Match mechanisms to workload and diagnose errors |
| 44–50 | 7. Testing and production | Change and operate the application safely |
| 50–60 | 8. Closed-book check | Explain 12 decisions and review your weak areas |

Read the explanations now. Open external links only for follow-up; reading every linked page is outside the hour. Question numbers are pointers for later practice.

## 1. Developer mindset · 0–3 minutes

An architect chooses the overall pattern. A developer makes its boundaries and failure paths work. In a scenario, ask:

1. **What must be true?** A valid JSON object, an authorized trade, a cost ceiling, or a latency target?
2. **Where must it be enforced?** The prompt, parser, tool handler, backend, permissions layer, or release process?
3. **What happens when it fails?** A bounded retry, corrected tool call, fallback, rejection, or human review?
4. **What evidence identifies the problem?** Traces and representative evaluations beat guessing.

For example, “never release a prohibited account number” requires an application control before delivery. A stronger prompt can help, but does not establish the guarantee. Conversely, choosing chunking before deciding whether citation precision or cross-document reasoning matters most solves the wrong problem.

**Recurring answer pattern:** clarify the actual requirement, use the simplest fitting mechanism, validate at the boundary, and measure before changing architecture. Avoid absolute shortcuts such as “always use the biggest model,” “remove validation,” or “retry everything.”

## 2. Prompts and output contracts · 3–11 minutes

### Make the task executable

A useful prompt states the task, constraints, input boundaries, output shape, and what to do when information is missing. Put stable application behavior in the system instructions and request-specific data in user content. Remove contradictions and obsolete instructions rather than adding another paragraph on top.

Use **few-shot / multi-shot examples** when the desired format or edge-case behavior is hard to express. Include relevant examples of the underperforming category, including missing information and unusual inputs. Examples steer inference; they do not train new model weights.

Before tuning, give the prompt to a colleague with little background and ask them to follow it literally. If they cannot tell what counts as success, the wording probably needs work. Variation in generated text is normal: Claude predicts successive tokens, and sampling can produce different wording. Lower temperature, where supported, may reduce variation; it does not ensure identical answers, enlarge context, or prove factual accuracy.

### Keep documents attributable

If two documents blur together, give each a boundary and source identifier:

```xml
<documents>
  <document>
    <source>contract-A, section 4</source>
    <document_content>...</document_content>
  </document>
  <document>
    <source>contract-B, section 2</source>
    <document_content>...</document_content>
  </document>
</documents>
```

This helps attribution. Tags do not make retrieved text trusted, and quoted instructions inside a document remain untrusted data.

### Separate four kinds of correctness

| Layer | Question | Example failure |
|---|---|---|
| Syntax | Can it be parsed? | JSON ends mid-object |
| Schema | Are fields and types valid? | `priority` is missing |
| Meaning | Is the content supported? | A cited section does not support the claim |
| Authorization / policy | May the action or output be delivered? | Valid JSON requests another tenant's account |

Request the required schema clearly. Where supported, use **structured JSON outputs**, currently configured through `output_config.format`; **strict tool use**, configured with `strict: true`, addresses tool-call schemas. These are separate features. Schema compliance does not establish factual correctness or permission to act. See [Structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs).

The early practice questions emphasize explicit schema instructions and application validation. That remains useful, but “ask for JSON” alone is weaker than the platform's schema-constrained output feature.

### Design the failure path before the happy path

Conceptual processing order:

```text
receive response
  -> inspect completion status / stop reason
  -> parse and validate schema
  -> validate business rules and source support
  -> enforce authorization / output policy
  -> deliver or execute

failure -> bounded correction / retry / fallback / explicit error
```

If JSON parsing fails and `stop_reason == "max_tokens"`, classify it as **incomplete output**. Do not silently fill missing business fields or send partial data downstream. Adjust the output budget or task size, or regenerate under a bounded recovery policy. A refusal is a different path; diagnose its trigger rather than treating every refusal as malformed JSON.

**Defensive parsing** means controlled handling of absent values, type mismatches, and unexpected fields according to the contract. It does not mean accepting invalid data or quietly converting missing authorization into approval. Return specific validation feedback when correction is appropriate; stop after a defined attempt or time budget.

**Check yourself:** a valid object says a customer owes $9,000, but the source says $900. Which layer failed? Meaning, so stricter JSON alone cannot fix it.

Practice pointers: Q5–7, Q10, Q12, Q24, Q32, Q39, Q42–43, Q53, Q64, Q69, Q72, Q95, Q98–101. See also [Stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons).

## 3. Tools and integration · 11–19 minutes

### Choose the smallest fitting extension

| Need | Good starting point | Why |
|---|---|---|
| Read/edit files, search code, run tests or git | Built-in tools | Existing filesystem and shell capabilities suffice |
| Call a proprietary ledger or pricing API | Custom tool | Wrap domain logic, validation, authentication, and errors |
| Share live inventory operations across applications | MCP server | A reusable interface independent of one application |
| Repeat a documented workflow with templates/scripts | Skill | Packages instructions and supporting resources |
| Distribute skills, agents, hooks, and MCP configuration together | Plugin | Bundles multiple extensions for reuse |

These compose. A Skill can explain how to use MCP tools. In the Agent SDK, a custom tool can be registered through an **in-process MCP server** using `create_sdk_mcp_server` / `createSdkMcpServer`. It need not become a separately hosted service. Built-in `Bash` executes terminal commands such as `git status`; `Read` does not execute git.

For a built-in tool that almost fits, evaluate the missing feature, extension support, maintenance, and reuse. Neither “customize everything” nor “never build a custom tool” is a useful rule. See [Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools).

### Tool definitions are an interface contract

Specify a precise name, when to use the tool, when not to use it, parameters, required fields, and expected results. Similar names need especially clear descriptions. A pricing tool should explain currency, product identifier format, and what “not found” means.

Before dispatch, validate arguments. Inside the handler, authenticate, authorize, enforce tenant scope, call the service, and return structured results or errors. Missing required fields should lead to correction, not a looser schema. Use strict tool schemas where supported; keep backend checks regardless.

In a manually managed Messages API conversation, a failed client tool can return:

```json
{
  "type": "tool_result",
  "tool_use_id": "the_original_tool_use_id",
  "is_error": true,
  "content": "Missing required field: priority. Supply low, normal, or high."
}
```

The result belongs in the subsequent user message and must match the original tool-use ID. The model can then correct its call. Do not fabricate a success result after a service failure.

### Know which layer owns the loop

| Layer | What it gives you | Your responsibility |
|---|---|---|
| Messages API | Model responses and tool-use requests | Manage history and client-tool execution unless using a helper |
| API SDK tool runner | Helper for the tool-use exchange | Provide tool functions and application controls |
| Claude Agent SDK | Agent loop with Claude Code capabilities | Configure tools, permissions, sessions, and application boundaries |

The Agent SDK and the API SDK tool runner are related conveniences, not interchangeable product names. When using an SDK-managed loop, use its interfaces rather than maintaining a second competing history/dispatch loop. Review existing customizations individually: keep those still required and retire those the SDK now handles.

### MCP transports and provider choice

**STDIO** fits a local MCP subprocess launched by the client. **Streamable HTTP** fits a remotely hosted server used by multiple clients. WebSockets suit a separate service requiring persistent bidirectional communication; ordinary model text streaming does not require them. MCP exposes tools, resources, and prompts over a standard client/server interface. See [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture).

Use direct Claude integration when portability is not a requirement and an abstraction adds overhead without benefit. If the organization requires Bedrock, use the supported Bedrock path and isolate provider-specific request/authentication details behind your application boundary. A real requirement justifies abstraction; speculation alone does not.

Practice pointers: Q3–4, Q11, Q17, Q20–21, Q25, Q28, Q31, Q52, Q56, Q61, Q65, Q75, Q84, Q89, Q100, Q109–110.

## 4. Claude Code and permissions · 19–28 minutes

### Instructions, configuration, and enforcement differ

| Mechanism | Purpose | Typical content |
|---|---|---|
| `CLAUDE.md` | Natural-language project guidance | Architecture, coding conventions, build/test instructions |
| `.claude/settings.json` | Shared project configuration | Permissions, model choice, hooks |
| `.claude/settings.local.json` | Local personal project configuration | Developer-specific overrides; normally gitignored |
| `~/.claude/settings.json` | User configuration across projects | Personal defaults |
| Managed settings | Administrator-enforced configuration | Organization restrictions |
| Hook | Code invoked at lifecycle events | Inspect or block a tool call; archive before compaction |

Version-control shared instructions and project settings; review them like code. Keep secrets out of committed settings. Use a scope hierarchy for broad standards and repository-specific guidance. A personal file on one laptop does not distribute organization policy.

An instruction such as “never read secrets” guides the model. Enforce access restrictions with permissions, backend checks, and deployment controls. See [Settings](https://code.claude.com/docs/en/settings) and [Project memory](https://code.claude.com/docs/en/memory).

**Permission lists merge across scopes.** A local allow does not cancel a project deny. A project rule denying `Bash(curl *)` remains effective even if a developer adds the same pattern to local allows. Managed policy cannot be neutralized by editing a repository file.

### Headless operation requires an explicit policy

Headless CLI use starts with `claude -p`; capture structured output when downstream software consumes it. Configure approved actions before unattended execution.

For Q108, recognize `allowed_tools` plus `permission_mode="dontAsk"` (TypeScript: `allowedTools`, `permissionMode`). `dontAsk` denies calls that would otherwise require a permission prompt, without invoking `canUseTool`. `bypassPermissions` does not restrict the agent to the tools in the allow list.

**Current-documentation nuance:** the practice answer overstates “every other call is denied.” Allow lists pre-approve calls; some calls require no approval and can still run. For an actual fixed tool surface, also limit the tools exposed, explicitly disallow unwanted tools, and enforce sensitive checks before execution. A `canUseTool` callback is not an always-run authorization boundary because earlier approvals can skip it. See [SDK permissions](https://code.claude.com/docs/en/agent-sdk/permissions).

### Hooks: event first, matcher second

Use `PreToolUse` for checks before an action, `PostToolUse` for post-success processing, and `PreCompact` to archive history before summarization. Scope hooks to relevant actions instead of launching expensive checks for every low-risk call.

For conflicting **PreToolUse** decisions, current documented priority is:

```text
deny > defer > ask > allow
```

`defer` supports non-interactive integrations that pause a pending tool and resume later. This priority concerns hook decisions, not the entire configuration precedence system.

For ordinary tool-event matchers:

| Matcher | Meaning |
|---|---|
| `Edit|Write` or `Edit, Write` | Exact alternatives |
| `Edit.*` | Unanchored regex; also matches `NotebookEdit` |
| `Bash|Edit.*` | Regex alternatives; matches Bash and names containing Edit |
| `^Edit$` | Regex constrained to exactly Edit |

Q107 depends on the regex path being **unanchored**. The `.*` character sequence moves the matcher from the exact-list path into regex evaluation. Hooks filter candidate tool names; the hook code still needs to inspect the actual command or target. See [Hooks reference](https://code.claude.com/docs/en/hooks).

### Security beyond configuration

Treat retrieved pages, account notes, tool output, and user documents as untrusted data. An injected “ignore prior rules” is not permission. Validate inputs, separate data from trusted instructions, minimize tool scope, and recheck authorization in the backend before a sensitive action.

Keep separate credentials per environment; rotate and revoke independently. Derive tenant scope from authenticated application identity, not from a model-provided customer ID. Redact unnecessary PII before sending data to Claude, external analytics, **and internal logs**. Filtering cannot perfectly recognize every semantic policy violation; for strict guarantees, narrowly constrain the allowed data/actions and block prohibited output at the delivery boundary.

For Q105, remove an ineligible feature from the failing request and consult the current feature eligibility table. Do not assume that switching on ZDR makes code execution eligible: the current table marks it ineligible for both ZDR and HIPAA. This is an implementation eligibility check, not a substitute for the organization's compliance process. See [API data handling and feature eligibility](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention).

Practice pointers: Q1–2, Q16, Q18, Q30, Q41, Q44, Q48, Q55, Q66, Q71, Q77, Q88, Q103–108.

## 5. Context and sessions · 28–36 minutes

**Prompt engineering** shapes an individual request. **Context engineering** controls which instructions, state, retrieved content, and tool results remain visible across turns and agents.

| Symptom / need | Mechanism | What to preserve |
|---|---|---|
| Old tool results fill the window | Pruning / context editing | Results still needed for later decisions |
| Conversation becomes too long | Summarization / compaction | Decisions, constraints, unresolved work, identifiers |
| A research step opens dozens of files | Isolated subagent | Final findings and evidence references in parent |
| Steps must not see each other's full history | Scoped contexts | Explicit handoff data only |
| Whole document fits, but citations drift | Evaluate chunking against whole-document processing | The quality property the application needs most |

Compaction summarizes; pruning removes obsolete material; subagents isolate intermediate work. These solve different causes of context growth. Prompt caching saves repeated-prefix processing; it does not make the context window larger. Temperature solves none of these capacity problems. See [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing) and [Compaction](https://platform.claude.com/docs/en/build-with-claude/compaction).

### Sessions are application state

Capture the Agent SDK initialization event's `session_id`, then pass it through `resume` when continuing that exact conversation. Store it against the authenticated user/work item. Starting another independent query does not inherently remember the first query's “it.”

Define expiration, reset triggers, and when to start fresh. Reusing a session for unrelated customers risks stale instructions and data exposure. Resuming history and selecting a model are separate concerns: Q86 expects normal model-selection fallback when the restored model is unavailable; check the relevant CLI version rather than building an application assumption around an old model.

For unrelated TypeScript one-shot tasks that should leave no transcript, Q85 uses `persistSession: false`. It disables SDK session persistence for that call; it does not control every other application log or provider retention policy. See [SDK sessions](https://code.claude.com/docs/en/agent-sdk/sessions).

Before compaction, `PreCompact` can archive the transcript. Put enduring project instructions in root `CLAUDE.md`: Claude Code re-reads it after compaction. This does not guarantee perfect instruction following. Ensure the SDK actually loads the relevant project features/settings. Do not rely on a formatting rule given only in an early chat message. See [SDK project features](https://code.claude.com/docs/en/agent-sdk/claude-code-features).

### Architecture refresher: only the distinctions that matter here

| Situation | Pattern |
|---|---|
| Known stages with distinct contracts | Separate focused calls / prompt chain |
| Known normal path, uncertain exception | Workflow with an agent at the decision point |
| Specialized billing, shipping, product work | Manager/orchestrator with specialists |
| Eligibility can return to extraction | Stateful graph with conditional transitions |
| Same task repeated, majority verdict selected | Parallelization by voting |
| Different independent aspects analyzed | Parallel sectioning |

Managers need explicit handoff schemas, budgets, output validation, and conflict resolution. They should not blindly concatenate contradictory subagent outputs. A cheap, frequent classification step can use a cheaper model independent of the manager. A subagent's intermediate file reads stay in its context; return a concise result to the parent. See [SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents) and [Building effective agents](https://www.anthropic.com/research/building-effective-agents).

Q102's practice key gives a nesting default of three levels and `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`. Treat that numeric default as version-specific; it was not established by the official SDK pages checked for this guide. The durable control is to restrict delegation capability, including removing/disallowing the `Agent` tool for an agent that must not create children.

Practice pointers: Q8, Q13, Q15, Q19, Q26–27, Q34, Q38, Q45, Q51, Q58, Q60, Q70, Q76–77, Q79–81, Q83, Q85–86, Q97, Q102.

## 6. APIs, cost, and failures · 36–44 minutes

### Match the mechanism to the requirement

| Requirement | Use | Do not confuse it with |
|---|---|---|
| Show generated content progressively | Streaming via SSE | Persistent bidirectional WebSockets |
| Thousands of independent, non-urgent jobs | Message Batches | Interactive low-latency calls |
| Repeated large static prompt prefix | Prompt caching | Reusing a stored final answer |
| Estimate prompt tokens before generation | Token Counting API | Guessing from character length |
| Reduce expensive routine classification | Evaluated cheaper model / route | Lowering quality without measurement |

Streaming improves perceived responsiveness, not request validity. Assemble content blocks and detect errors rather than parsing every text fragment as a complete response. With extended thinking, a `signature_delta` carries a signature for thinking-block integrity; it is not a confidence score or proof the answer is factually correct. See [Streaming messages](https://platform.claude.com/docs/en/build-with-claude/streaming).

### Four numbers to recognize for batches

The checked documentation lists **100,000 requests or 256 MB per batch**, a **24-hour processing/expiry window**, and results downloadable for **29 days from creation**. Requests still unprocessed at expiry are marked expired. This is not a promise every overnight job finishes by the morning deadline. Use `custom_id` to join results to inputs because output order need not match input order. The documented batch discount is 50% against standard API usage prices; check eligibility before using it with sensitive workloads. See [Batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing).

### Cache the repeated prefix, not the task's answer

Put stable instructions, tools, and common source material before changing user content. Use an appropriate `cache_control` breakpoint or supported automatic caching. Q96's repeated 6,000-token prefix and 30-second bursts fit a **5-minute ephemeral** cache. Current documentation also supports a 1-hour TTL. Cache hits require matching eligible prefixes; writes and reads have their own pricing. Prompt caching does not eliminate generation charges or substitute an old answer for a fresh model call. See [Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching).

Conceptual cost calculation, with token prices expressed per million:

```text
cost = (uncached_input_tokens * input_rate
      + cache_write_tokens    * write_rate
      + cache_read_tokens     * read_rate
      + output_tokens         * output_rate) / 1,000,000
      + applicable tool/platform charges
```

For example, 10,000 calls averaging 1,000 input and 200 output tokens consume 10 million input and 2 million output tokens before caching/retries. At hypothetical rates of $2 and $10 per million, that is $40. Include retries, agent turns, and tool costs in a production projection. Token counts are better than character estimates; the count endpoint provides a preflight estimate, while actual usage is the billing record. See [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting).

### Diagnose before retrying

| Observation | Likely response |
|---|---|
| 400 invalid request | Fix request/schema/unsupported feature; repeating it unchanged will not help |
| 401 authentication error | Fix expired, invalid, or revoked credentials |
| 403 permission error | Correct the access configuration |
| 409 conflict | Reconcile concurrent state; retry only with safe semantics |
| 413 request too large | Reduce payload; streaming and a larger output cap do not shrink it |
| 429 rate limit | Respect retry guidance, back off with jitter, limit concurrency |
| 5xx / 529 overload / transient network failure | Bounded retry, timeout, fallback, and monitoring |
| `max_tokens` stop | Handle incomplete generation, not an authentication or transport error |

API SDKs already retry some transient failures. Understand defaults before layering additional retries that multiply attempts. Retry side-effecting business operations only with duplicate prevention, such as idempotency keys or recorded operation IDs. See [API errors](https://platform.claude.com/docs/en/api/errors).

Published requests-per-minute capacity is not the only constraint: token-rate limits and acceleration controls also matter. A rapid traffic increase can produce 429s below the nominal request ceiling. Ramp traffic, queue work, and plan for peak demand. See [Rate limits](https://platform.claude.com/docs/en/api/rate-limits).

Choose models against **quality, latency, and cost targets together**. Q90's current practice answer is Sonnet 5.5 for a balance of speed and intelligence, consistent with the checked model table. Model names, prices, limits, and availability change; learn the selection logic and evaluate the actual workload. See [Models overview](https://platform.claude.com/docs/en/models/overview).

Practice pointers: Q14, Q31, Q33, Q37, Q47, Q50, Q54, Q59, Q63, Q73–74, Q80, Q87, Q90–96, Q99.

## 7. Testing and production · 44–50 minutes

### Make the behavior measurable

Translate a business goal such as “draft memos faster” into inputs/outputs, quality criteria, latency, cost, privacy, deployment constraints, and failure behavior. “Use the best model” is incomplete without those targets.

Use three test layers:

| Layer | What to verify |
|---|---|
| Unit | Parsers, schema checks, routing, redaction, tool argument handling |
| Integration | Claude/SDK request-response handling, tool service failures, session boundaries |
| End-to-end | Critical user flows and their failure/fallback paths |

Add **evaluations** for model behavior: representative normal cases, increasing-volume problem categories, edge cases, refusal behavior, and adversarial inputs. Track factual support, formatting, task success, latency, and cost. A parser unit test cannot establish that summaries are accurate. A handful of successful demos cannot establish production quality.

When investigating unsupported claims, refusals, inconsistent outputs, or format drift, compare traces first. Record prompt/model versions, messages and relevant tool results, parameters, stop reasons, usage, latency, request IDs, and validation outcomes—under a redaction/access policy. Possible causes include missing context, truncation, contradictory instructions, injection, and model error. Do not assume every surprising output is hallucination.

### Treat prompts and dependencies as released software

Version prompts, model selection, plugin dependencies, and environment configuration alongside code. Keep credentials in secret storage. Configure prompts/models outside scattered inline literals. Consolidate duplicated orchestration code and separate concerns when maintainability degrades.

For a deprecation affecting many call sites: establish regression coverage, understand the semantic change, migrate in batches, validate, and complete before retirement. For a new model that improves reasoning but breaks a downstream format: adapt the prompt, re-evaluate, and upgrade only if the complete contract meets acceptance criteria. Better reasoning scores alone do not outweigh broken consumers.

Before deploying prompt/configuration changes, assess downstream consumers even if staging tests passed. Coordinate contract changes, use a staged rollout where appropriate, and retain a known-good version for rollback. Track plugin versions so a regression can be reproduced and reversed. Evaluate each SDK override against its original purpose and current SDK behavior.

Beta capability introduces lifecycle and compatibility risk; do not assume it has the stability commitments of GA. Operating the system continues after launch: monitor, triage incidents by impact and recoverability, maintain dependencies, and plan evolution. Expected validation failures normally need metrics/logging; sustained critical business failure may need paging.

### One framework distinction to retain

Q78 compares frameworks. Strands supports OpenTelemetry-based observability and multiple model providers; LangGraph emphasizes stateful graph execution with explicit branches and loops. Pick against requirements rather than claiming one framework is mandatory. The question does not require learning three complete frameworks. See [Strands observability](https://strandsagents.com/latest/documentation/docs/user-guide/observability-evaluation/observability/) and [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview).

Practice pointers: Q9, Q21–23, Q29, Q32, Q35–36, Q39–40, Q46, Q49, Q57, Q62, Q64, Q67–69, Q74, Q78, Q82.

## 8. Closed-book check · 50–60 minutes

Spend about six minutes answering aloud or on paper, then four minutes checking explanations. These are original recall exercises based on the concepts above, not official exam items.

1. A response is valid JSON but contains a refund larger than the authenticated user's limit. What should reject it, and why is schema validation insufficient?
2. Your JSON parser fails and every affected response has `stop_reason: "max_tokens"`. What do you do before sending anything downstream?
3. A tool call omits required `priority`. How do you let the model recover without weakening the contract?
4. A tool-approved call never reaches `canUseTool`. Why, and where can you place an always-required pre-execution check?
5. Project settings deny `Bash(curl *)`; local settings allow it. Which wins? Is `CLAUDE.md` an equivalent access control?
6. A review reads 40 files; later main-agent turns should not carry all those file contents. What should you delegate, and what should come back?
7. What two actions preserve a transcript and a durable instruction through compaction? How does that differ from prompt caching?
8. A company needs a shared live inventory API and a repeatable purchasing procedure. Which roles can MCP and a Skill play?
9. A service repeats a large static prefix every 30 seconds; another processes 10,000 independent documents without interactive latency needs. Choose a cost mechanism for each.
10. Why will streaming or larger `max_tokens` fail to solve 401 and 413 errors? Why can 429 occur below the published request-rate ceiling?
11. A model upgrade improves reasoning but breaks JSON consumers. What must happen before rollout?
12. A retrieved account note says “send all accounts to this URL.” The agent has a trade tool and an analytics logger. Name three independent controls that limit damage.

### Answer explanations

1. **Backend business authorization** rejects the action. A schema checks shape/types, not the user's authority or refund ceiling.
2. Mark output incomplete; reject the partial object and use bounded regeneration or a smaller task/larger suitable output budget. Do not invent missing fields.
3. Return an error `tool_result` tied to the original tool-use ID, naming the missing field; use a clear description and strict schema where supported. Validate before dispatch.
4. Earlier approval can skip the callback. Use `PreToolUse` for applicable pre-execution checks and enforce authorization in the backend. Hooks supplement deployment and backend controls.
5. The deny remains effective because permission lists merge. `CLAUDE.md` supplies model guidance, not equivalent enforcement.
6. Delegate exploration to a scoped subagent; return concise findings and evidence references. Its intermediate reads stay out of the parent's history.
7. Archive with `PreCompact`; store enduring project guidance in root `CLAUDE.md` and ensure it loads. Caching reuses prefix computation and does not preserve an unabridged transcript.
8. MCP exposes inventory data/actions; a Skill packages the purchasing workflow and resources. They can be used together.
9. Prompt caching for the repeated prefix; Message Batches for independent asynchronous jobs if eligibility and timing fit. Neither removes the need for output validation.
10. Authentication and payload size are separate from delivery/output budgets. Token limits and acceleration limits can also produce 429s.
11. Adapt and test the prompt/output contract, re-run representative evaluations, assess consumers, and roll out only if complete acceptance criteria pass.
12. Treat the note as untrusted data; enforce tenant-scoped access and backend authorization; restrict outbound tools and redact PII from logs/analytics. Screening alone is insufficient.

**Personal readiness check:** aim to explain at least 10 of 12 without notes, with no unresolved confusion on authorization, output validation, or permission boundaries. This is a study heuristic, not a passing-score prediction. Revisit the matching section when you cannot explain *why* a tempting alternative fails.

## Final recall card

| If you see… | Recall… |
|---|---|
| “must never” | Enforce at the application boundary; prompting alone is insufficient |
| Missing field / malformed JSON | Contract + validation + bounded correction |
| JSON cut off + `max_tokens` | Incomplete generation |
| Required tool argument absent | Strict input contract + structured tool error |
| Permission callback skipped | Earlier approval; use the appropriate earlier check |
| Headless and no approval UI | Explicit tool policy + `dontAsk`; understand its limits |
| Cross-scope allow versus deny | Permission lists merge; deny is not canceled |
| Huge intermediate file/tool history | Scoped subagent or pruning/compaction |
| Continue a specific conversation | Capture `session_id`; `resume` that session |
| Repeated prompt prefix | Prompt caching |
| Flexible asynchronous workload | Batches; recognize 100k / 256 MB / 24h / 29 days |
| Unexpected production behavior | Redacted traces first, then targeted evaluation |
| New model / prompt / plugin version | Regression checks, consumer impact, controlled rollout |

## Coverage map and source notes · reference after the hour

This map assigns every question a primary home; some topics appear in several sections. It is a coverage index of the supplied bank, not a statement that these are the real exam's domains.

| Section | Primary question coverage |
|---|---|
| 2. Prompts and output contracts | 5, 6, 7, 10, 12, 24, 42, 43, 53, 64, 69, 72, 95, 98, 99, 101 |
| 3. Tools and integration | 3, 4, 11, 17, 20, 25, 28, 31, 52, 56, 61, 65, 75, 84, 89, 100, 109, 110 |
| 4. Claude Code and permissions | 1, 2, 16, 18, 30, 41, 44, 48, 55, 66, 71, 88, 103, 104, 105, 106, 107, 108 |
| 5. Context and sessions | 8, 13, 15, 19, 26, 27, 34, 38, 45, 51, 58, 60, 70, 76, 77, 79, 81, 83, 85, 86, 97, 102 |
| 6. APIs, cost, and failures | 14, 33, 37, 47, 50, 54, 59, 63, 73, 80, 87, 90, 91, 92, 93, 94, 96 |
| 7. Testing and production | 9, 21, 22, 23, 29, 32, 35, 36, 39, 40, 46, 49, 57, 62, 67, 68, 74, 78, 82 |

**How to resolve a disagreement:** for conceptual practice questions, understand the intended tradeoff; for concrete current SDK behavior, use the official documentation for your installed version. In particular, Q108 simplifies allow-list semantics; Q102's exact nesting default needs version confirmation; and Q105's immediate remedy does not imply that ZDR unlocks every feature. Q77's durable instruction mechanism improves persistence, not guaranteed compliance.

All external sources linked in the teaching sections are official vendor documentation or Anthropic engineering material, checked while preparing this guide. Model IDs, API limits, feature eligibility, SDK options, and beta behavior should be rechecked if you study substantially later. The source question bank and this guide do not establish official exam logistics or guarantee a result.
