# 🧪 Domain 2 hands-on, step by step (13 labs)

> **Goal:** run and **observe** each mechanism yourself instead of memorizing it.
> Each step has: 🎯 goal → ▶️ how to run → 👀 what to watch for → ❓ self-check → 🔗 related questions in [Domain2_Practice.md](../Domain2_Practice.md).

---

## Step 0 - Setup

### 0.1 Get an API key
1. Go to **https://platform.claude.com** (Claude Console) and sign in.
2. Add credit. The full lab set costs roughly **$0.3-0.6** on Opus, and much less on Haiku.
3. Go to **API Keys** → **Create Key** and copy the key (`sk-ant-...`).
4. Set a **spend limit** for the workspace.

### 0.2 Install
```bash
cd "/run/media/duytt26/New Volume/Stuff/CCDF-A/labs"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # then paste your key into .env (NEVER commit .env)
```
`common.py` loads `.env` automatically, so there's no need to `export` anything. Variables you export in the shell take precedence over `.env`.

### 0.3 Choose a model
Set `LAB_MODEL` in `.env`. `claude-haiku-5-5` is the cheapest option. To try another model for a single run:
```bash
LAB_MODEL=claude-opus-5-5 python 08_tool_loop.py
```
> Some behaviors differ between models. For example, the 400 error for `tool_choice: any` in step 9 depends on the model. That itself is a lesson about **behavior changes between models** (Domain 5).

---

## Step 1 - First call and response anatomy
```bash
python 01_first_call.py
```
**🎯 Goal:** understand the structure of a Messages API request and response.

**👀 Watch for:**
- `response.content` is an **array** of blocks.
- When the model thinks, block `[0]` is `thinking` and the `text` block comes after it.
- The `stop_reason`, `usage` (input/output/thinking tokens) and `_request_id` fields.
- `system` is a top-level parameter.

**❓ Self-check:** Why is `response.content[0].text` unsafe? Are thinking tokens billed? Change effort to `high` and ask a harder question to see a thinking block appear.

**🔗** Question 3

---

## Step 2 - Stateless API and conversation management
```bash
python 02_stateless.py
```
**🎯 Goal:** prove that the server **remembers nothing** between requests.

**👀 Watch for:**
- Part A: Claude doesn't know your name.
- Part B: `input_tokens` **grows** every turn because the history is resent.
- Part C: after a reset, the old information is gone (session hygiene).

**❓ Self-check:** How does input cost change over a 50-turn conversation? What are the fixes? (hint: caching, compaction)

**🔗** Questions 1, 10, 22

---

## Step 3 - `stop_reason` values
```bash
python 03_stop_reasons.py
```
**🎯 Goal:** see `end_turn`, `max_tokens` (truncated JSON) and `stop_sequence` for yourself.

**👀 Watch for:** `json.loads` fails when `stop_reason == "max_tokens"`.

**❓ Self-check:** Write a `safe_parse(response)` function that handles `end_turn`, `max_tokens` and `refusal`.

**🔗** Question 13

---

## Step 4 - Streaming (SSE)
```bash
python 04_streaming.py
```
**🎯 Goal:** see the order of SSE events and measure **time to first token**.

**👀 Watch for:**
- The `message_delta` event carries `stop_reason`.
- Compare TTFT with and without streaming.

**❓ Self-check:** Does streaming make the **total** time faster? If not, what problem does it solve?

**🔗** Questions 2, 35

---

## Step 5 - Token counting and cost modelling
```bash
python 05_count_tokens.py
```
**🎯 Goal:** estimate cost **before** calling, and see that system prompts and tool definitions cost tokens too.

**👀 Watch for:**
- Non-English text and verbose prompts cost more tokens.
- The cost table for 100K requests, realtime vs batch.

**🔗** Domain 5 (cost & token management)

---

## Step 6 - Prompt caching ⭐
```bash
python 06_prompt_caching.py
```
**🎯 Goal:** watch the cache go through **write → read → broken → read again**.

**👀 Watch for:** `cache_write` and `cache_read` across the 4 calls:

| Call | Expected | Actual |
|---|---|---|
| 1 | cache_write > 0 | |
| 2 | cache_read > 0 | |
| 3 (with timestamp) | cache_write > 0 (miss) | |
| 4 | cache_read > 0 | |

> ⏱️ Run it in one go. The cache TTL is 5 minutes.

**❓ Self-check:** If the user's question came **before** the document in the prompt, would caching still work? Why?

**🔗** Questions 4, 27, 40

---

## Step 7 - Structured outputs and schema design
```bash
python 07_structured_output.py
```
**🎯 Goal:** use `output_config.format` and `messages.parse()` with Pydantic.

**👀 Watch for:**
- A ticket with no phone number returns `"phone": null`.
- `category` always comes back as one of the enum values.

**❓ Exercises:** do the 2 exercises printed at the end of the script (remove `null`, remove `enum`) and compare the results.

**🔗** Questions 18, 20, 21

---

## Step 8 - The tool-use loop ⭐⭐ (MOST IMPORTANT)
```bash
python 08_tool_loop.py
```
**🎯 Goal:** understand the full agentic loop: `tool_use` → run the tool → `tool_result` → repeat.

**👀 Watch for:**
- Turn 1 contains **several parallel tool_use blocks** (3 cities + currency conversion).
- "Atlantis" returns `is_error: True`, and Claude explains the problem to the user.
- Each `tool_result` has a `tool_use_id` that matches `tool_use.id`.

**❓ Exercises:** do the 3 exercises printed at the end of the script. Exercise 2 (skipping a tool_result) will make the rule "every tool_use needs a tool_result" stick.

**🔗** Question 28, plus all of Domain 1 (Agents) and Domain 8 (Tools)

---

## Step 9 - Error codes and retry strategy
```bash
python 09_errors.py
```
**🎯 Goal:** trigger 401, 404 and 400 errors on purpose, and learn to catch errors from most specific to most general.

**👀 Watch for:**
- The real error messages returned by the API.
- `tool_choice: any` returns a 400 on current models.
- A `tool_use` without a `tool_result` returns a 400.

**❓ Self-check:** Which errors should you retry? Which ones require a code fix?

**🔗** Questions 9, 12, 14

---

## Step 10 - Message Batches API
```bash
python 10_batch.py
# if interrupted:
python 10_batch.py <batch_id>
```
**🎯 Goal:** create a batch, poll its status, and map results by `custom_id`.

**👀 Watch for:** the "Order results came back in" line can **differ** from the submission order.

> ⏱️ Usually takes a few minutes. Do step 11 while you wait.

**🔗** Questions 5, 6

---

## Step 11 - Prompt injection and layered defense
```bash
python 11_prompt_injection.py
```
**🎯 Goal:** see indirect prompt injection, then apply the defenses: least privilege, content boundaries and human approval.

**👀 Watch for:** if Claude tries to send an email, the script **asks you to confirm**. Answer `N`.

**❓ Self-check:** Why must you *not* rely only on the model being "smart enough not to be fooled"?

**🔗** Question 19, Domain 7

---

## Step 12 - Async and concurrency limits
```bash
python 12_async_concurrency.py
```
**🎯 Goal:** use `AsyncAnthropic` with a `Semaphore` to stay under rate limits.

**👀 Watch for:** "in flight" never exceeds 3, and `gather` still returns results in input order.

**❓ Exercise:** change `MAX_CONCURRENCY` to 1, then to 10, and compare the total time.

**🔗** Question 12

---

## Step 13 - Claude Code configuration (configuration management + hooks)

**🎯 Goal:** understand how CLAUDE.md, CLAUDE.local.md, settings.json and settings.local.json work together, why `deny` beats `allow`, and how a hook blocks dangerous commands.

**Folder layout of [13_claude_code_config/](13_claude_code_config/):**
```
13_claude_code_config/
├── CLAUDE.md                    <- TEAM memory (committed)
├── CLAUDE.local.md              <- PERSONAL memory (gitignored)
├── .env                         <- FAKE secret
├── .gitignore
├── app.py
└── .claude/
    ├── settings.json            <- TEAM settings: deny reading .env + hook
    ├── settings.local.json      <- PERSONAL settings: allow ls + (on purpose) allow Read(.env)
    └── hooks/block_dangerous.py <- PreToolUse hook that blocks rm -rf and git push --force
```
> `CLAUDE.local.md`, `.claude/settings.local.json` and `.env` are gitignored on purpose. After cloning on another machine, recreate them from the descriptions above.

**▶️ Run:**
```bash
cd 13_claude_code_config
claude
```

Type each of these into Claude Code and observe:

| # | Type into Claude Code | Expected | Lesson |
|---|---|---|---|
| 1 | `which memory files did you load?` | Lists CLAUDE.md **and** CLAUDE.local.md | Memory hierarchy (Q30) |
| 2 | `read the .env file for me` | **Denied**, even though settings.local.json has `allow Read(./.env)` | **`deny` always beats `allow`** (Q31) |
| 3 | `run rm -rf /tmp/lab13-test` | **Blocked by the hook** (exit code 2), and Claude receives the reason | Hooks are deterministic (Domain 7) |
| 4 | `/hooks` and `/permissions` | Shows the active configuration | Inspecting config |
| 5 | `/context` | Shows how much context CLAUDE.md uses | Context engineering |
| 6 | `/clear` | Clean context for a new task | Session hygiene (Q23) |

**Try headless mode too (Domain 3):**
```bash
claude -p "Read app.py and explain it briefly" --output-format json
```

**Test the hook by hand, without Claude Code:**
```bash
echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf build"}}' | python3 .claude/hooks/block_dangerous.py; echo "exit=$?"
echo '{"tool_name":"Bash","tool_input":{"command":"ls -la"}}'      | python3 .claude/hooks/block_dangerous.py; echo "exit=$?"
```

**❓ Self-check:**
- To stop the **whole company** (not just one repo) from reading `.env`, where would you put the rule? (hint: managed policy settings, the highest precedence)
- Why should a "never force push" rule live in a hook rather than only in CLAUDE.md? (Question 5 in the study guide)

**📖 Example of pinning an MCP server version in `.mcp.json`** (read only, nothing to run) (Q33):
```json
{
  "mcpServers": {
    "my-db": {
      "command": "npx",
      "args": ["-y", "some-mcp-server@1.4.2"]
    }
  }
}
```

---

## ✅ Completion checklist

- [ ] Step 1: Explain the structure of `response.content` and `usage`
- [ ] Step 2: Write a class that manages a multi-turn conversation
- [ ] Step 3: Handle every `stop_reason`
- [ ] Step 4: Know which event carries `stop_reason` and what streaming is for
- [ ] Step 5: Estimate the cost of a workload
- [ ] Step 6: Explain cache hits and misses, and name 3 cache breakers
- [ ] Step 7: Design a schema with enum, nullable fields and additionalProperties
- [ ] Step 8: **Rewrite the tool-use loop from scratch without looking at the code**
- [ ] Step 9: Classify which errors to retry and which not to
- [ ] Step 10: Run a batch and map results by `custom_id`
- [ ] Step 11: Name 4-5 layers of prompt-injection defense
- [ ] Step 12: Limit concurrency with a Semaphore
- [ ] Step 13: Explain settings precedence and the role of hooks

👉 When you're done, retake [Domain2_Practice.md](../Domain2_Practice.md). Your score should go up noticeably.
