# Assignment 3 evidence log

| Date | Evidence | Decision / result |
| --- | --- | --- |
| 2026-10-15 | Part 3.1 design and assignment findings | Selected paced breathing as the one Part 3.2 skill and deferred grounding rather than claiming a broad untested library. |
| 2026-10-15 | Focused fake-model tests | Added session persistence, bounded response, redaction-before-model, and unsafe-output fallback coverage. 16 total backend tests passed. |
| 2026-10-15 | Production frontend build | `npm run build` passed. |
| 2026-10-15 | Browser with real SQLite API | Observed static crisis panel, voluntary pre-start exit (`stopped`, 0 seconds), saved history, and 60-second completion. |
| 2026-10-15 | One live-model fictional note | Model returned `Acknowledged.` for a fictional note. This is one observed variation, not proof of consistency or usefulness. |
| 2026-10-15 | Key-disabled local API | `POST /api/conversations` returned HTTP 503 `companion_not_configured` without a model call. Kept the static panel browser-local. |
| 2026-10-15 | Browser connectivity issue | Direct browser-to-separate-localhost API requests failed in the verification environment. Added Vite’s same-origin `/api` development proxy rather than weakening API boundaries. |
| 2026-10-29 | Current checkout test/build recheck | All 16 backend tests and the frontend production build passed. |
| 2026-10-29 | Browser navigation check | Navigating from an active practice to Saved history now records a neutral stopped session before the history screen opens. This closed an active-session edge case. |
| 2026-10-29 | SQLite inspection | Queried only session metadata, not note text. The newest record was a `usual_skill` paced-breathing session with `stopped` outcome and 0 active seconds, matching the browser navigation check. |
| 2026-10-29 | Key-disabled local API recheck | A completed temporary session received HTTP 503 `companion_not_configured` at the companion endpoint, without a provider call. |
| 2026-10-29 | Complete configured browser flow | A fictional session completed at 60 active seconds, received the bounded reply “Noted. You completed the fictional practice. You can choose what to do next.”, and displayed the session, note, and reply in history. |
| 2026-10-29 | Profile/chatbot implementation checks | 17 backend tests passed and the Vue production build passed after adding the optional local profile, reset path, and explicit profile/history chatbot context. An isolated browser check saved fictional profile `Avery`, then visibly changed the home greeting, cue explanation, and aim. |
| 2026-10-29 | Persistent chatbot UI check | Isolated browser check confirmed the top-right Coursework chatbot control opened its bounded, non-therapeutic panel and honestly required a completed fictional practice before sending a message. |
| 2026-10-29 | Scripted tired-message check | Added a local response for exact fictional `I am tired`; automated test confirmed it returns the non-directive script and makes zero model calls. The full backend suite now has 18 passing tests. |
| 2026-10-29 | Local journal check | Added two focused journal tests and rechecked the full 20-test suite plus production build. In an isolated browser check, a fictional entry saved locally and appeared immediately in the Journal list. |
| 2026-10-29 | Common-question chatbot check | Added local factual answers and visible prompt buttons for common website questions. A focused test confirmed the journal-separation answer makes zero model calls; the full suite now has 21 passing tests and the production build passed. |
| 2026-10-29 | Fixed chatbot and pacing-control revision | Replaced the free-text/model companion with seven local factual questions and removed chatbot-message persistence. Added automatic and tap-and-hold controls for the same fixed 4-in / 6-out skill. The revised backend suite has 18 passing tests and the Vue production build passed. |
| 2026-10-29 | Isolated browser controls check | The local factual chatbot showed all seven questions and returned the no-profile/no-history setup answer. A 1.2-second tap-and-hold advanced the timer from 60 to 59 seconds; release paused it, and ending saved a neutral stopped record with 1 active second. |
| 2026-11-02 | Selected model-summary revision | Replaced the removed free-text path with one explicit fixed summary button after completion. The fake-model tests confirm allowed context, persistence, completion gating, failure fallback, and unsafe-output fallback. |
| 2026-11-02 | Limited live-model comparison | Two fixed no-profile fictional 60-second summary prompts returned factual outputs from `dots-studio/dots-3-note-preview:free` and `nvidia/nemotron-3.5-lightning:free`. A profile-bearing live check was not run to avoid exporting local profile data. |

This is a redacted record. It contains no credential, real distress content, participant information, or full chat transcript.

## Assignment 4.1 — November 19, 2026

| Intended change / instruction | Resulting code or artifact | Check / decision / uncertainty |
|---|---|---|
| “Just do 4.1”; preserve previous coursework | `frontend/src/market.js`, `stillpoint.js`, `backend/app/market/` | Separate default dashboard and `/stillpoint`; no Part 4.2/4.3 features. |
| CHECK → approval → install dependencies | yfinance 1.8.0, lightweight-charts 5.3.0; requirements and npm lock | Missing packages checked; student approved both; Python sandbox network restriction required permitted network retry. |
| Connect actual Yahoo stream | `feed.py` certifi CA configuration | Initial Python default-CA handshake failed. Trusted bundle fixed it with TLS checking enabled. This is the selected failed/revised approach. |
| Preserve duplicates, revisions, late events and completion | `store.py`, `test_market.py` | 11 deterministic market cases; 33 total tests pass. Timestamp-based identity cannot recover Yahoo's absent exchange trade IDs. |
| Demonstrate live → backend → DB → chart; retain data when unavailable | `scripts/verify_market_live.py`, `assignment4-evidence/live-verification.json`, browser PNGs | Real Yahoo candle equals SQLite by event ID; source age visible; deliberate disconnect retains candles; fixed-boundary replay equals DB. No synthetic source data used in these checks. |

See [the focused verification record](assignment4-verification.md) for recording, reproducibility, and submission limitations. Public market payloads only; no `.env`, credentials, old profile/journal records, private communications, or full chat export.

Final checks also exposed SQLite handles that the Python connection transaction context did not close. `MarketStore.connect()` now explicitly closes them in `finally`; the focused market suite passed with ResourceWarning enabled. Browser reconnection was adjusted to retain saved candles during a backend outage and verified by stopping/restarting FastAPI. Final-source replay/DB checks and a clean Git archive test/build passed; see the verification record.

## Assignment 4.2 — November 19, 2026

| Question / instruction | Generated result | Evidence / decision / remaining limit |
|---|---|---|
| Add two SMAs and crossovers; verify a trusted reference | `strategy.py`, `indicators.js`, indicator tests | Published 3-period values and pandas rolling/vectorized crosses agree; independent batch and incremental calculations match on 1,200 seeded observations. Unfinished values remain previews. |
| Apply crossover to a simulated account and check accounting | Decimal `Ledger`, `Simulation`; known-account tests | $1,000 → 9.99 units → $1,197.80 net cash example verified, including both $1 fees. Source receipts and fills remain separate. |
| Backtest without future information | `simulation.py`, immutable datasets/runs; causality tests | Each next-open fill follows an earlier close; future mutations cannot alter prior equity/signals. Real AAPL run retained its −3.84% loss rather than tuning windows. |
| Revised approach: historical opens can be stale in a forward account | `Simulation.next_open`, paper event processor | Live path now uses the first eligible later received quote; pre-signal receipts are rejected and older corrections never rewrite fills. Synthetic zero-low fixture and test-clock mistakes were corrected after failed tests, preserving strict validation. |
| Keep browser tests and checks on pushes | `.github/workflows/checks.yml`, `scripts/browser_smoke.py` | Actual GitHub run 44548261750 passed backend/frontend/build/browser checks on push. CI explicitly loads recorded Yahoo data with live source disabled; it is not evidence of a new Yahoo connection. |
| Trace actual source data into stored runs and visible results | Yahoo sample, API verification, browser screenshots, 40s video | 161 real hourly bars; pandas max SMA error 5.68e-14; saved run reopens identically; account/fill history and equity shown. No new paper crossover occurred during the live clip. |

[Part 4.2 verification](assignment4-part2-verification.md) records exact results, process revision, CI and limitations. No credential, private profile/journal, real account, private third-party content or full chat export is included.

## Assignment 4.3 — December 9, 2026

| Evidence | Result / meaning |
|---|---|
| 62 backend tests; four frontend tests; production build | Passed. Explicit fake-provider and audio-failure cases are separate from live checks. |
| Real OpenRouter decision/chat/vision | Passed; costs reported0. Vision received actual chart image, not a text-only substitute. `assignment4-part3-evidence/live-model-verification.json`. |
| Real AI bot on recorded Yahoo prefixes | Five calls, one invalid response blocked, four accepted later-open fills; $9,760.41 equity; stopped at cap. `live-bot-verification.json`. No new live-market fill claim. |
| Actual Gemini Live audio-to-audio | Recognized synthesized fictional spoken question, streamed276,480 output PCM bytes. `live-audio-verification.json` and actual response WAV. |
| Empty first speech fixture | Sandbox speech service produced zero frames; timed out, regenerated using authorized macOS speech service; nonempty-input assertion added. |
| Correctness revisions | SQL placeholders, image MIME, stop-during-call race, post-inference quote eligibility, volume-preserving bounded rebuild and matching vision/chart context. |
| Browser/recording/CI | Actual browser controls and saved evidence; combined captioned demo/process recording linked from root report. CI uses recorded market data and no provider credentials. |

Detailed process, limitations and reproducible commands: [Part4.3 verification](assignment4-part3-verification.md). No credentials or personal recordings are included.

Final publication: implementation `a817832ffd0889b833e2bb8348fef73dbbf884b1`; [CI run48475695867](https://github.com/bkaping/expedia-lite/actions/runs/48475695867) passed, including Chrome. Clean Git archive passed62 backend/four frontend tests and fresh locked frontend build. Video48.0s/one audio track, extracted frames verified; public pinned video/README/audio JSON returned HTTP200.

## December10 pre-demo recheck and ANT extension

66 backend/five frontend tests and production build passed. Real integration rerun passed baseline/pandas/accounting/reopen, five-call AI bot, decision/chat/chart vision, genuine ANT history/stream/SQLite/failure/replay, and two complete Gemini speech turns with matching selected AI account. The isolated AI rerun differs from the preserved classroom run: two fills/$9,918.17 versus four/$9,760.41. New records are under `assignment4-part3-evidence/recheck-20261210`; old evidence stays unchanged. Fixed selected-account audio scope, audio clipping, explicit UTC labels and stale instrument-switch replies. Models still made incorrect dates in the first recheck; this limitation is documented. Full assignment matrix and reproduction: [pre-demo recheck](assignment4-demo-recheck.md). No new dependency or paid inference. Human microphone/speaker check remains user-observed.

Final follow-up: the student answered “Yes, I hear the reply” to the explicit Connect live audio/Enable microphone/ask HOLD/Stop microphone hardware check. Record this as user-confirmed, not agent-observed. A clean Git archive of `83a6af1ddbb4532ed017407fdcb7b71b31a3da92` passed66 backend tests, five frontend tests and fresh `npm ci --offline` plus production build. [GitHub run48597351142](https://github.com/bkaping/expedia-lite/actions/runs/48597351142) passed the build/test/browser steps, including ANT selection and the mocked delayed-scope-reply check.

Vision button follow-up: student reported `Unexpected end of JSON input`. A real request through the actual Vite5173 proxy returned HTTP200/application-json in4.50s with genuine free vision output (`vision-proxy-recheck.json`). Exact original transport cause is unconfirmed. The UI now safely handles empty, HTML, truncated, wrong-shape and interrupted responses instead of surfacing `Response.json()` exceptions. Backend interrupted HTTP-body errors become sanitized503 provider errors. Regression67 backend/11 frontend/build passed. Chrome CI includes an explicit empty502 vision fixture and then the real no-key vision route. `grounding-recheck.json` preserves post-fix UTC/date/account context and actual model text; voice still rounded the lab equity down by a cent, so natural-language accuracy is not guaranteed.

The student confirmed the repaired Interpret chart image button: “Yes, the explanation appears.” This follows the earlier confirmed microphone/speaker reply. `recheck-20261210/manual-checks.json` records both as user-confirmed, not agent-observed. Final source `65903082ec0a1e020acd71b503da904292f2e547` passed a clean checkout with67 backend tests,11 frontend tests and fresh locked frontend build.

Paper-account clarification: inspected student's actual account had $10,000 cash, zero units and zero fills, so zero P/L was expected. The engine already revalues open positions on incoming eligible quotes. Added a regression proving same-bar quotes at$4/$5/$3.50 revalue250 units to$1,000/$1,250/$875, keeping realized P/L0 until the later exit; the exit updates realized P/L. Added visible cash-only/warm-up/pending/holding/stopped states, actual mark price, three-second account refresh timestamp and a separate stale-refresh error. No immediate buy or fabricated P/L was introduced. Vision now receives the displayed SMA windows (including the optional2/3 paper demonstration) while the separate AI bot retains5/20; scope changes discard old responses. Regression69 backend/11 frontend/build passed. The original report baseline remains5/20.

Final paper/vision source `21d165669e3a720d9126d1cb64a684b1c7702c48`: clean archive passed69 backend/11 frontend tests, fresh locked frontend install and build. The running main API returns progress/mark metadata; the user's existing paper account remains cash-only/stopped and its history was preserved. Browser run48600472478 checks refresh timing, waiting/stopped labels and displayed2/3 vision context in addition to previous regressions.

Browser-fixture correction: the first new paper/vision CI run failed. Isolated headless Chrome reproduced numeric entry restoring old5 before typing2, resulting in52. Replaced ChromeDriver clear/type with Ctrl+A/replacement input and verified exact field values. The isolated website flow passed; diagnostics and stopped-render waiting were also improved. Fresh evidence `recheck-20261210/headless-browser.json` distinguishes this no-key UI run from live provider and student-confirmed checks. Corrected source735feabae8c9efffe90495fe5a76fce1140fd44e; runner48601342155.

Final corrected Chrome CI run48601342155 completed successfully. Later OpenRouter429 was diagnosed by read-only GET /api/v1/key:50 used of50 daily free requests,0 remaining,$0 billed. Saved sanitized metadata in recheck-20261210/provider-quota.json. No inference retry or paid fallback. Daily model availability is exhausted, while actual charting/paper/backtest paths remain independent. Earlier live-provider observations are past successes, not a claim that exhausted calls currently work.
