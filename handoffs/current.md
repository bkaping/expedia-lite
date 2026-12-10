# Current handoff — Assignment 4.3

Branch `codex/assignment4-3`, repository https://github.com/bkaping/expedia-lite. Root `report.md` is the Part4.3 Canvas submission; earlier report/design are archived under `reports/assignment4-part2` and `docs/assignment4-part2-design.md`. Leave the two existing Assignment1 screenshot deletions unstaged. Presentation materials are outside this request.

Vue/FastAPI/SQLite now include checked AI decisions, a bounded explicit-start AI paper bot, grounded chat, actual chart vision and backend-relayed Gemini Live two-way PCM speech. All trades are simulated. Five-decision cap; stop/restart cancels pending AI activity; no model calls from UI polling. Invalid/unavailable decisions HOLD. Live orders require quotes received after checked inference; historical bot context is prefix-only. Chat/vision/audio cannot trade. Vision uses matching full-chart context; AI chat uses the selected bot prefix/account.

62 backend tests, four frontend tests (two indicator + two voice lifecycle) and production build pass. Real free OpenRouter decision/chat/vision and automated bot calls are saved in `docs/assignment4-part3-evidence`. Bot: five calls, one blocked, four fills, $9,760.41 equity, -$239.59 P/L, $4 fees, flat. Gemini Live recognized deliberately synthesized fictional speech and returned actual streamed audio; no personal microphone saved. See Part4.3 verification for exact limitations and process. CI uses no provider keys; live checks are separate.

Keys belong only in ignored root `.env`. OpenRouter zero-priced models only; Gemini project must keep billing disabled. Do not print keys or commit DB/WAL. No new dependencies needed. Run README startup on loopback8000/5173. AI bot is stopped. Preserve Stillpoint and all earlier boundaries.
