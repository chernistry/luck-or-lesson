| Finding | Repaired | What is missing |
|---|---|---|
| 41 | yes | |
| 46 | yes | |
| 51 | yes | |
| 52 | partly | Explicit HTTP codes work, but the adapters can discard the decisive error record. Some plain-language refusals are also missed. See 61. |
| 53 | partly | Atomic publication, duplicate detection, text verification and sample size work. An obsolete draw can still qualify. See 62. |
| 54 | yes | |
| 55 | partly | The stop file works for model requests. Some outgoing requests escape it, and an unsuccessful collection can still launch the second GPT batch. See 63–64. |
| 56 | yes | |
| 57 | yes | |
| 58 | yes | |
| 59 | yes | |
| 60 | yes | |

| ID | Severity | Exact quote or function | What is wrong, with example | Likelihood and size of effect | Proposed repair |
|---|---|---|---|---|---|
| 61 | should be repaired | `by_plan`, `oddities.codex`, `oddities.claude` | With a simulated Codex `error` saying `Reconnecting... 1/5` followed by `turn.failed` reporting HTTP 400, I obtained 18 calls for six files and the model was abandoned. The adapter selects the first error. Claude's `Unknown model: xyz` gave the same result. Conversely, `429 retry in 400 seconds` was treated as a permanent refusal. | Plausible during service or model-access trouble. Can remove a model for the remainder of a start or prematurely abandon individual chains. | Classify the final failure record before truncating it. Recognize structured codes and specific refusal messages, and require HTTP context for bare numbers. |
| 62 | should be repaired | `listed`, `named_chance` | I constructed 29 models with 13 candidates each. Adding one previously missing file without a candidate word changed 165 members of the prescribed draw. The program accepted both lists against the final data. With one overlooked positive in the fresh draw, the upper bound was **19.52% with the old list and 20.31% with the fresh one**, changing YES to open. | Unlikely if collection has completely ended before reading begins. Possible after a premature list followed by a restart. Potentially decisive near the boundary. | Compare the saved identifiers with the complete deterministic `to_read(main_files())` selection for this round before either reading or deciding. Require a fresh round if they differ. |
| 63 | should be repaired | `run`, `fill`, `luck-plans.sh` | I simulated persistent service failures for all three GPT models. The collector returned normally with **zero of 828 usable files** and all three models abandoned. The launcher's `&&` therefore allows the next batch. Its GPT exit code also combines both batches into one. | Plausible during an outage or exhausted plan allowance. Up to 312 further files are attempted, although the first collection failed. No paid ceiling is affected. | Give an interrupted or failed collection a distinct exit status. Gate the second batch on successful collection and record each batch's status separately. |
| 64 | minor | `paid`, `list_prices`, `own_limit`, `second` | With the stop condition becoming true during key entry, my offline substitutes still received both the price-list request and the authenticated key-limit request. Separately, a stopped second reader printed `60 of 60 asked` after making zero requests. | Requires stopping during setup or reading. Two additional administrative requests or misleading progress. Neither changes a verdict, incurs model charges or exposes a key in the tested paths. | Check `stopped()` immediately before both administrative requests. Return from the reader loop on a stop and report actual progress. |

**Ready after the repairs.**
