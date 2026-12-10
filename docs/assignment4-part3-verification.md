# Assignment 4.3 verification

All trading is simulated. December 9, 2026. No new dependency was installed.

## Automated checks

62 backend tests, two frontend indicator tests, two voice lifecycle tests and the production build pass. `backend/tests/test_market_ai.py` uses explicitly named fake clients for valid/invalid JSON, extra fields, wrong action/candle/type, held-position limits, provider failure, stale live input, causal historical prefixes/later fills, idempotence, stop-during-call, explanation-only chat/vision, paid-model rejection, malformed audio frames, missing audio key and sanitized audio-session failure. Existing checks retain pandas agreement, incremental/batch consistency, unfinished-candle rules and known Decimal accounting identities. The late-candle regression also verifies subsequent volume correction after optimizing rebuilds to start at the affected minute.

GitHub push CI additionally runs Chrome against recorded Yahoo history, account/fill controls, invalid windows, paper start/stop, blocked AI HOLD, missing chat service and failed audio setup. CI has no provider keys and never claims live inference. See [workflow](../.github/workflows/checks.yml) and [browser script](../scripts/browser_smoke.py).

## Real provider observations

- [Decision/chat/vision JSON](assignment4-part3-evidence/live-model-verification.json): actual OpenRouter requests on the recorded real Yahoo AAPL snapshot. Strict HOLD accepted; grounded chat returned source/SMA/account context; vision received actual browser chart image bytes and returned a chart interpretation. Provider reported `usage.cost: 0` for each. Images are interpreted by a vision model, not OCR or generated captions. Models are recorded per response because the free router varies.
- [Live bot JSON](assignment4-part3-evidence/live-bot-verification.json): real OpenRouter calls, causal recorded-data prefixes. Five calls yielded one blocked invalid response (HOLD) and four accepted crossover decisions. Four later-open simulated fills left $9,760.414722 cash/equity, zero units, -$239.585278 realized P/L, $0 unrealized P/L and $4 fees. Every fill follows its signal time; every context candle is at/before its indicator time. This is not a current live-market fill or a full 161-bar AI backtest: the bot stopped at its five-call cap after69 bars.
- [Gemini Live JSON](assignment4-part3-evidence/live-audio-verification.json) and [actual returned WAV](assignment4-part3-evidence/live-audio-response.wav): real backend relay to `gemini-3.8-live`; 76,592 bytes of 16 kHz PCM input, recognized question “What does hold mean in the simulated market account?”, and 276,480 bytes of 24 kHz PCM output. Setup confirmed. Input was deliberately synthesized fictional speech, not a personal microphone. No fake provider or browser TTS produced the response. The browser also verified a live voice setup and spoken reply; microphone permission/capture was not exercised with a person's voice.

The included Yahoo dataset is a genuine recording fetched November19, not a new live feed. During browser checks the live feed also displayed retained observations and truthful stale status. Prior genuine Yahoo live-source/unavailable-feed evidence remains archived in Part4.1. Current after-hours availability cannot establish complete market coverage.

## Process and corrections

1. Inspected the existing simulation and environment; reused installed libraries. Archived Part4.2 report/design before extending the app.
2. Added the backend provider adapter and strict decision boundary, then durable isolated AI accounts and a bounded worker. Code controls quantity, costs and fills; explanation channels cannot trade.
3. Tested malformed model responses and provider failure using fakes before making labeled real free-provider calls. Added stop-during-inference protection and delayed live eligibility until after the checked response.
4. Connected chat, actual chart canvas capture and the PCM Live relay. Vision full-chart context is intentionally separate from the shorter AI bot prefix, preventing mismatched dates/numbers.
5. Repaired an SQL placeholder mismatch before live bot verification. Corrected a screenshot MIME mismatch: a prior screenshot named `.png` actually contained JPEG; requests now validate and accurately label PNG/JPEG/WebP bytes. Browser canvas captures remain PNG.
6. The first speech harness used a zero-frame WAV because macOS speech could not run in the sandbox; it timed out. Regenerated real speech through the authorized macOS service and asserted nonempty input. The real audio-to-audio rerun passed. No failed attempt was relabeled as success.
7. Investigated long-running backend rebuild cost and restricted candle rebuilds to the changed minute plus subsequent volume-dependent candles, preserving late-correction semantics with a regression test.
8. Captured actual browser views and live response evidence for a captioned 30–60 second combined demonstration/process clip. No generated market animation. Final report pins code/evidence commit and public recording.

## Limits

Free models have changing availability/quotas; valid structure does not make a decision accurate. A browser chat described four fills as round trips, and one vision answer misstated equity as zero despite supplied $10,000 equity. The deterministic account panel remains authoritative; explanation text is not numerically validated and cannot trade. A real provider response was invalid and blocked, illustrating that boundary. Gemini key configuration cannot prove billing is disabled; that is a user project setting. The application has no paid fallback and uses the student's billing-disabled free-tier project. Audio has a fixed snapshot and60-second cap. Application audio/transcripts are transient; providers process submitted data under their terms. Single-process trusted localhost app, no authentication. Historical results omit liquidity/latency/corporate actions and do not establish future performance. No live-market AI fill, human-microphone capture or investment performance claim is made.

Final microphone lifecycle check: late permission completion after disconnect immediately stops every granted track; provider failure preserves failed state and closes playback. These two Node tests run in push CI. Protocol reference: [Google Live WebSocket API](https://ai.google.dev/api/live) and [official realtime input types](https://googleapis.github.io/js-genai/release_docs/interfaces/types.LiveClientRealtimeInput.html). The private Canvas overview could not be fetched; submission follows the full requirements pasted by the student.

## Final checkout and publication

Submitted implementation/evidence: `a817832ffd0889b833e2bb8348fef73dbbf884b1`. A clean Git archive passed62 backend tests using the installed Python environment, fresh `npm ci --offline` from `frontend/`, four frontend tests and production build. The initial npm11 invocation from the parent with an absolute `--prefix` failed lock resolution; running the documented install from the actual frontend directory succeeded without changing the lockfile. [Implementation GitHub Actions run](https://github.com/bkaping/expedia-lite/actions/runs/48475695867) passed all checks including Chrome browser regression.

Final MP4 verified48.0 seconds with one audio track; extracted frames0/16/34/47 checked. It contains actual browser captures with cuts, a held final view and process captions; the actual harness Gemini response is placed at34s, disclosed separately from the browser's text-prompt voice exchange. Pinned README, video and audio evidence returned public unauthenticated HTTP200. Source and media remain on public GitHub; upload only root report.md to Canvas.

December10 follow-up: see [pre-demo recheck](assignment4-demo-recheck.md) for66 backend/five frontend checks, real live-provider reruns, ANT history/stream/database/failure/replay, complete speech turns and selected-account correction. Earlier evidence/results stay preserved; the48-second recording predates these follow-up fixes.

Vision-response follow-up:67 backend and11 frontend tests plus build passed, including empty/non-JSON/truncated/interrupted AI responses. Real vision through the website proxy succeeded; its exact original failure cause is unconfirmed. See pre-demo recheck and fresh evidence. The student confirmed actual microphone/speaker operation.

Paper-display follow-up:69 backend/11 frontend tests/build pass. Within-minute quotes revalue a held position in an exact known-price regression; cash-only zero P/L is correct. Browser checks cover the three-second refresh indicator and cash-only/stopped messages. Vision receives displayed2/3 windows in a mocked transport assertion while the AI bot remains5/20.
