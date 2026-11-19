# Answer key changes (ccar-f)

Three answer keys were revised after checking them against official Anthropic sources.

| Question | Old key | New key | Basis |
|---|---|---|---|
| 44 | A | D | Claude Certified Architect – Foundations exam guide, task statement 1.2: the coordinator analyzes query requirements and dynamically selects which subagents to invoke, instead of always running the full pipeline. |
| 82 | B | D | Anthropic documentation: prefilling assistant messages is not supported on Claude 4.6 and later models (the API returns a 400 error); use system prompt instructions, structured outputs, or output_config.format instead. |
| 88 | B | C | Claude Certified Architect – Foundations exam guide, task statement 3.5: interacting issues are addressed in a single detailed message; independent issues are fixed sequentially. |

Questions 60, 78, 81, 115, 134 and 149 were reviewed but not changed, because the available sources did not settle them
(60 has two identical options; 134 and 149 are open to more than one reading).
Question 127 has a corrupted prompt.
