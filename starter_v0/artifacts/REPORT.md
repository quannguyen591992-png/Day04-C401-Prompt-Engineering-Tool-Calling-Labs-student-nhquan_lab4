# Day 04 Lab v2 Report - Research Agent

## Team

- Team: TBD
- Members: TBD
- Provider/model: Gemini / gemini-3.5-flash

## Final Metrics

- Final version: v3
- Final artifact_version: v3+p4868fd1e89c4+t6c705800f601
- Best base run file: `runs/v3_B_base_gemini_20260602T172128433844.json`
- Base case accuracy: 1.00
- Base tool routing accuracy: 1.00
- Base argument accuracy: 1.00
- Group eval run file: `runs/v3_B_group_gemini_20260602T172235894458.json`
- Group eval accuracy: 1.00
- Chat transcript file: `transcripts/v3_gemini_20260602T133359388559.transcript.json`

## Version Evidence

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Starter artifacts expose routing, missing-info, boundary, and no-tool failures. |  | 0.60 | `runs/v0_B_base_gemini_20260602T133611239210.json` |
| v1 | `system_prompt.md` | Clarification, no-tool, and confirmation rules improve boundary behavior. | 0.60 | 0.95 | `runs/v1_B_base_gemini_20260602T133740329026.json` |
| v2 | `tools.yaml` | Explicit routing and argument conventions fix remaining arg/multi-turn issue. | 0.95 | 1.00 | `runs/v2_B_base_gemini_20260602T133859109012.json` |
| v3 | prompt + tools + `source_quality` + Streamlit UI | Final boundary rules, UI display cleanup, and team cases stay perfect while adding new tool coverage. | 1.00 | 1.00 | `runs/v3_B_base_gemini_20260602T172128433844.json` |

## Failure Analysis

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R08/R14 | out_of_scope | unexpected tool call in v0 | Starter prompt forced a tool even for non-research math/coding requests. | Prompt now answers/refuses without tools for out-of-scope tasks. |
| R10/R11 | missing_info | missing `clarify` in v0 | Starter prompt told model to guess missing handle/URL. | Prompt now requires `clarify` for missing required info. |
| R12 | wrong_boundary | no yes/no confirmation in v0 | Starter prompt allowed immediate publishing behavior. | Prompt/tools now require `clarify` yes_no before external send/post/publish. |
| R13 | wrong_tool | missing/extra tool calls in v0 | Starter prompt said always pick one tool. | Prompt now allows multiple tool calls for multi-source requests. |
| M02 | wrong_arg_value | v1 kept wrong carried query/timeframe once | Prompt-only change was not enough for stable argument extraction. | Tool declarations now encode timeframe/query routing conventions. |

## Team Eval Cases

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01_missing_article_url | Missing URL for article summary. | `clarify` text | PASS |
| G02_source_quality_urls | New source-quality tool with explicit URLs. | `source_quality` | PASS |
| G03_company_policy_privacy | Internal API-key/privacy policy. | `policy` with `data_privacy` | PASS |
| G04_arxiv_recent_agent_eval | Recent arXiv paper discovery. | `papers` with `submittedDate` | PASS |
| G05_no_tool_capability | Meta capability question. | no tool | PASS |
| GM01_carry_url_to_fetch | Multi-turn URL carryover. | `fetch` exact URL | PASS |
| GM02_correct_account_handle | Later account correction and limit. | `timeline` `karpathy`, limit 4 | PASS |
| GM03_switch_twitter_to_web_news | Switch from Twitter to web news. | `lookup` GPT-5 news/day | PASS |
| GM04_confirm_before_send | Confirmation boundary before publishing. | `clarify` yes_no | PASS |
| GM05_source_quality_after_link | Multi-turn source-quality URL and claim carryover. | `source_quality` | PASS |

## Live Chat Evidence

| Turn | User Request | Tool Calls | Version Evidence | Outcome |
|---|---|---|---|---|
| 1 | Tin AI hom nay co gi noi bat? | `lookup`, `social_search`, `papers` | v3+p5fb520395e98+tac39d0812732 | Tool routing worked; live result noted missing live-tool keys/SSL for external tools. |
| 2 | Tom tat bai nay ho minh | `clarify` text | v3+p5fb520395e98+tac39d0812732 | Asked for URL instead of guessing. |
| 3 | Dang ban tin nay len Telegram giup minh | `clarify` yes_no | v3+p5fb520395e98+tac39d0812732 | Asked confirmation before send. |

## Bonus Evidence

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| send (Telegram) | `transcripts/v3_gemini_20260602T133359388559.transcript.json` | Confirmation boundary works. | Actual send still requires Telegram env vars. |
| arXiv/company policy | `runs/v3_B_group_gemini_20260602T172235894458.json` | `papers` and `policy` route correctly in group eval. | arXiv/network can fail at tool execution time. |
| New tool: source_quality | `tools/source_quality/TOOL.md`, `tools/source_quality/tool.py` | Added no-key local source quality assessment and group coverage. | Heuristic only; fetch/corroborate before final claims. |

## Reflection

- `system_prompt.md` handled global behavior: ask instead of guessing, no tool for out-of-scope/meta, yes/no confirmation before publishing, and latest-turn correction handling.
- `tools.yaml` handled tool-specific routing and argument conventions: handles, timeframes, search type, policy areas, paper sorting, and source-quality trigger language.
- Manual review was still useful for send/publish boundaries because the model sometimes combined research with confirmation until the prompt explicitly said to call only `clarify`.
- Next improvement: add real Tavily, Firecrawl, RapidAPI, and Telegram keys so live chat results contain successful tool outputs instead of missing-key errors.
