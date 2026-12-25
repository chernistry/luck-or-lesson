| Finding | Repaired | What is missing |
|---|---|---|
| 61 | partly | The original examples are repaired. Some terminal refusals still escape classification, and the second reader repeats recognized refusals. See 66–67. |
| 62 | yes | |
| 63 | partly | Stopped runs and abandoned models now produce an error. An unsuccessful collection can still return success. See 65. |
| 64 | yes | Both administrative requests and the reader retries passed the offline stop checks. One misleading message remains. See 68. |

| ID | Severity | Exact quote or function | What is wrong, with example | Likelihood and size of effect | Proposed repair |
|---|---|---|---|---|---|
| 65 | should be repaired | `fill`, `run`, `luck-plans.sh` | I simulated terminal HTTP 403 refusals for all three GPT models. The collector returned success after 162 requests with **zero of 828 usable files**. Separately, exhausting the allowance with one chain remaining returned success with 822 of 828 files. Neither case puts a model in `lost.gone`. | Plausible with access trouble or an allowance exhausted near the end. The older GPT batch can start despite an unsuccessful collection, attempting up to 312 further files. | Track chains ending without a reply separately from the six-error counter. Return an unsuccessful status for unresolved collection failures and report their number. |
| 66 | should be repaired | `last_word`, `REFUSED` | Through the real helpers with simulated records, Codex ending with `Unsupported model: xyz` and Claude ending with `is_error=True, errors=["Unknown model: xyz"]` each produced 18 requests for six files and abandonment. Claude's `errors` field is ignored. The literal phrase `Unsupported model` is missed. | Plausible if model availability or access changes. A model can be abandoned for the start, with unnecessary retries. | Inspect the terminal error fields together, including Claude's `errors`, and recognize `unsupported model` and structured `invalid_request` codes. Add both examples to the tests. |
| 67 | minor | `second` | `Final` inherits from `o.Failed`, so the reader catches a recognized refusal and retries it. With 60 files and terminal HTTP 400 on every request, I obtained nine calls for three batches. | Unlikely with the planned reader. Three times the intended requests for refused batches, without paid charges or a premature verdict. | Catch `Final` before `o.Failed` and end retries for that batch. |
| 68 | minor | `frozen`, `second` | I stopped the reader during its first successful batch. It saved 20 verdicts, printed `20 of 60 read`, then exited with `Nobody was asked.` | Whenever stopped between successful batches. Misleading account of completed work, with no loss of verdicts. | Use wording such as “No further requests will be sent” when checking during a run. |

**Ready after the repairs.**
