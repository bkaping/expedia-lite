# Current handoff — Assignment4 workstation

Repository https://github.com/bkaping/expedia-lite, branch `codex/assignment4-3`. Current application/test source: `735feabae8c9efffe90495fe5a76fce1140fd44e`. Root report.md is the Canvas Part4.3 deliverable. Earlier reports/designs stay archived. No new video was requested; the existing48-second combined demo/process clip remains public and genuine, with later fixes explained in the report. No broker or real trading exists.

Main app runs on127.0.0.1:5173, FastAPI8000. Isolated test services8001/8002/5174 were stopped. Preserve the user's selected paper-account state and the stopped recorded AI classroom example: four fills, $9,760.41 equity. New isolated real AI run produced two fills/$9,918.17, reflecting variable model decisions rather than rewriting the old run.

Dec10 corrections: Anthropic ANT through shared instrument allowlist; selected bot scope for audio; complete short spoken responses; authoritative UTC labels; discard stale scope responses/sessions; robust empty/non-JSON/interrupted AI HTTP errors; visible paper warm-up/wait/pending/holding/stopped and three-second refresh/mark metadata. Cash-only accounts correctly stay at zero P/L. A known-price regression proves within-bar revaluation and realized-on-exit accounting. Paper/chart windows may be2/3 for a faster demo; baseline/AI bot remain5/20. Vision receives displayed windows.

69 backend/11 frontend tests, build and clean checkout passed for application changes. Real free-provider decision/bot/chat/vision and two-way speech, ANT history/live stream/SQLite/failure/replay passed. Student explicitly confirmed physical microphone/speaker reply and repaired vision button. Provider prose remains fallible, including minor rounding errors. Keep distinctions between unit doubles, isolated no-key browser tests and actual providers.

Final new browser CI initially failed because ChromeDriver clear/change restored a Vue-controlled5 before typing2, yielding52. Reproduced in isolated headless Chrome; corrected CI input to real select-all/replacement and verify exact value. Latest corrected run48601342155 subsequently passed, including Chrome browser regression. Earlier full vision-fix run48598552640 passed.

Do not stage the two pre-existing Assignment1 screenshot deletions. Root ignored .env alone holds keys; no key/database/WAL in Git. No added dependencies or subagents. Follow README, AGENTS and docs/assignment4-demo-recheck.md. Student must understand/present the work individually.

Provider quota follow-up: OpenRouter GET /api/v1/key reports daily free requests50/50,0 remaining,$0 billed. Do not consume more inference calls trying to retest a known daily cap. Text/vision/new decisions unavailable until quota reset; no paid fallback allowed. Expected next UTC-day reset7PM Eastern Dec10. Gemini audio is separate. `provider-quota.json` contains sanitized metadata, no key.
