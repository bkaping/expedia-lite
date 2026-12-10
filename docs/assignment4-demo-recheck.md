# Assignment4 pre-demo recheck — December10,2026

Scope: test/fix the existing workstation for the four-minute live demonstration and add student-requested Anthropic stock. No new dependency or paid fallback. The known AAPL AI demo account was preserved exactly.

## Corrections

- Voice previously omitted selected `bot_id`, so it could explain the separate paper account. It now carries/validates symbol, dataset and bot scope, matching the selected AI account. Real returned setup equity matched $9,760.414722, and a spoken response stated $9,760.41.
- The300-token audio limit clipped short answers. Setup now permits1024 output tokens and requests one complete short sentence, retaining the60-second/input caps. Real audio-input and text-input turns completed, yielding8.74s and11.38s of speech. Input transcription recognized the fictional spoken HOLD question.
- Models incorrectly converted epoch numbers into dates. Source fetch time and indicator time now include authoritative ISO UTC labels; prompts require those labels or omission of dates. This helps grounding but does not validate free-form claims or guarantee model accuracy. The first recheck's wrong-date examples remain in evidence rather than silently changing the record.
- Instrument changes now discard late AI replies/errors and stale voice callbacks. Decision history filters by selected instrument/source scope. CI explicitly delays a mocked AAPL reply, switches to ANT and rejects display of the old reply.
- Added `ANT · Anthropic` to the selector and the shared backend allowlist used by streaming, persistence, history, simulation and speech. [Issuer announcement](https://www.anthropic.com/news/ipo-close) confirms Nasdaq ANT since November19,2026. Actual Yahoo history returned96 hourly bars in the direct check. A real streaming ANT candle matched its committed SQLite record, with source age4.12s at the captured check. No proxy or generated source data was substituted.

## Assignment coverage

| Requirement | Implementation/evidence | Verification |
|---|---|---|
| Live candles/volume, WebSocket, source/age/status | Existing Yahoo backend and Vue chart, now including ANT | Real ANT stream/SQLite equality, source age and live status |
| Identity, revisions, closed candles and replay | Existing transactional observations/receipts/candle events | Unit duplicate/revision/out-of-order checks; real bounded replay prefix and unavailable-feed retention |
| Two SMAs and crossover | Completed-bar5/20 indicators, unfinished previews | Batch/incremental/pandas tests and actual baseline endpoint comparison |
| Simulated orders/fills/accounting | Decimal ledger and durable isolated accounts | Known examples, identities and later-fill tests |
| Causal historical backtest | Immutable datasets/runs, later-open fills | Fresh161-bar baseline: nine fills, $9,615.637272 equity, −3.843627%,5.9204% max drawdown; saved run reopened identically |
| Checked AI decision and automated simulated outcome | Strict JSON/candle/direction/position gates, bounded worker | Actual five-call isolated rerun produced two fills and $9,918.17 equity; one blocked response. Prior classroom example remains four fills/$9,760.41 |
| Grounded chatbot and actual chart vision | Numeric/source/account context and actual captured chart bytes | New real free-provider chat and vision responses, reported cost0 |
| Two-way realtime speech | FastAPI Gemini Live PCM relay, opt-in browser capture/playback | Actual synthesized-audio input recognized, complete returned speech and selected-account check; physical laptop hardware is a separate manual check |
| Invalid/unavailable services and audio failure | HOLD/error/cleanup boundaries | Deterministic explicitly mocked provider tests and CI missing-key/browser cases |
| Push checks/browser tests | GitHub Actions backend/frontend/build/Chrome | New ANT selection and stale-reply regression included |
| Documents, clean startup, report, video | README/design/agent guidance, ignored env/DB, report and original48s clip | Existing public deliverables retained; fresh checkout/CI results appended below |

## Reproduction and limits

`docs/assignment4-part3-evidence/recheck-20261210/verification.json` holds the fresh real-provider record. Its two WAVs contain deliberately fictional synthesized-input provider output, not personal microphone recordings. `scripts/verify_demo.py` targets an isolated backend on8001 with a separate MARKET_DB_PATH and disabled feed, while checking the actual workstation on8000. It preserves the user's saved AI demo. It temporarily disables/restores the main Yahoo feed to verify unavailable status without losing records. Replay checks a real prefix and boundary, not the entire long history.

Local automated regression passed66 backend tests, five frontend tests and production build. Earlier62/four counts remain facts about the pinned original submission. Natural-language date/pattern/number claims remain fallible even with correct supplied context. Real integrations can be quota-limited or unavailable later. Only the user's physical microphone/speaker check establishes operation on the presentation hardware. No broker/real trade or new live-market AI fill is claimed. The original48-second recording predates these follow-up fixes and stays linked as prior evidence; no new video was requested.

Final follow-up: the student answered “Yes, I hear the reply” to the explicit Connect live audio/Enable microphone/ask HOLD/Stop microphone hardware check. Record this as user-confirmed, not agent-observed. A clean Git archive of `83a6af1ddbb4532ed017407fdcb7b71b31a3da92` passed66 backend tests, five frontend tests and fresh `npm ci --offline` plus production build. [GitHub run48597351142](https://github.com/bkaping/expedia-lite/actions/runs/48597351142) passed the build/test/browser steps, including ANT selection and the mocked delayed-scope-reply check.

Vision button follow-up: student reported `Unexpected end of JSON input`. A real request through the actual Vite5173 proxy returned HTTP200/application-json in4.50s with genuine free vision output (`vision-proxy-recheck.json`). Exact original transport cause is unconfirmed. The UI now safely handles empty, HTML, truncated, wrong-shape and interrupted responses instead of surfacing `Response.json()` exceptions. Backend interrupted HTTP-body errors become sanitized503 provider errors. Regression67 backend/11 frontend/build passed. Chrome CI includes an explicit empty502 vision fixture and then the real no-key vision route. `grounding-recheck.json` preserves post-fix UTC/date/account context and actual model text; voice still rounded the lab equity down by a cent, so natural-language accuracy is not guaranteed.

The student confirmed the repaired Interpret chart image button: “Yes, the explanation appears.” This follows the earlier confirmed microphone/speaker reply. `recheck-20261210/manual-checks.json` records both as user-confirmed, not agent-observed. Final source `65903082ec0a1e020acd71b503da904292f2e547` passed a clean checkout with67 backend tests,11 frontend tests and fresh locked frontend build.

Paper-account clarification: inspected student's actual account had $10,000 cash, zero units and zero fills, so zero P/L was expected. The engine already revalues open positions on incoming eligible quotes. Added a regression proving same-bar quotes at$4/$5/$3.50 revalue250 units to$1,000/$1,250/$875, keeping realized P/L0 until the later exit; the exit updates realized P/L. Added visible cash-only/warm-up/pending/holding/stopped states, actual mark price, three-second account refresh timestamp and a separate stale-refresh error. No immediate buy or fabricated P/L was introduced. Vision now receives the displayed SMA windows (including the optional2/3 paper demonstration) while the separate AI bot retains5/20; scope changes discard old responses. Regression69 backend/11 frontend/build passed. The original report baseline remains5/20.
