# Assignment 4 classroom demo guide

Thursday December10,2026, 1:35–2:50 PM Eastern, Westgate E202. Aim for about four minutes; no extra presentation upload. All trades simulated.

## Prepare before presenting

- Start the app with README commands and open http://127.0.0.1:5173/.
- Choose AAPL → Historical backtest → Load included AAPL snapshot. Keep the historical label visible.
- Leave the verified stopped AI bot visible if it remains the latest bot: 69 processed bars, four fills, $9,760.41 equity. A new bot makes new real model calls and can produce different decisions; do not quote old results as a new run.
- Defaults for baseline: short5, long20, $10,000, fee$1, slippage5bps. Run backtest once before class to verify the known result.
- Check chatbot, chart vision, browser microphone permission and speaker/headphone output before class. Connect audio again just before demonstrating: sessions expire after60seconds.
- Keep the published48-second recording as a labeled backup. It contains actual provider audio from deliberately synthesized fictional speech; previous verification did not test a human microphone. Do not represent a saved recording or text-to-audio prompt as a fresh microphone round trip.

## 0:00–0:35 — Chart and indicators

DO: Point at recorded-data/source label, candles and SMA5/SMA20 lines.

SAY: “This workstation connects market data, indicators, AI review and a simulated account. This example uses recorded Yahoo hourly data. SMA5 averages five completed closes, and SMA20 averages twenty. A crossover creates a candidate signal. An unfinished candle is only a preview and cannot submit an order. All trades are simulated; there is no broker connection.”

## 0:35–1:25 — Trace the checked AI decision

DO: Scroll to Decision audit & simulated actions. Find the accepted BUY dated October27 at17:30UTC, then point to its fill and the AI account panel. The chart contains the full dataset; this bot processed only a prefix, so do not imply the latest chart candle equals the earlier decision candle.

SAY: “In this saved example, SMA5 crossed above SMA20: about345.88 versus345.87. The model received that completed-candle context, cash, position and recent fills, and returned BUY with an explanation. Code checked its format, candle identity, crossover direction and position limits. The simulator then bought28.921514 units at about$345.73 on the later18:30 bar, with a$1 fee. The model did not choose the price or quantity. After four fills, this short AI run ended at$9,760.41, with a$239.59 realized loss and no position. It stopped at the five-decision cap.”

OPTIONAL HOLD: Point to blocked HOLD dated October26: “This real provider response failed validation, so no order was placed.” Review current decision saves only a proposal; it does not execute a trade.

## 1:25–2:35 — Chatbot, vision and live audio

DO: Ask chatbot: “Explain the latest SMA signal and the simulated account outcome.” Click Interpret chart image. Briefly point to the returned model name/image-received label.

SAY: “The chatbot receives selected market and simulated-account context. Vision additionally receives the actual chart image. It can describe visible patterns, but exact account numbers come from the deterministic panel. These explanations can make mistakes and cannot place orders.”

DO: Connect live audio, wait for ready, Enable microphone and allow browser access. Ask: “What does HOLD mean in this simulation?” Stop microphone to finish input, listen to the response, then Disconnect. Use headphones if possible. Do not enter personal/private information.

SAY: “This sends speech through the backend to Gemini Live and streams speech back. Voice receives a fixed workstation snapshot and has no trading tools.”

If microphone is unavailable, send the same short question using Spoken-response prompt → Send to live voice, and accurately call it text-to-live-audio output. The separate saved harness evidence demonstrates synthesized-audio input and real provider audio output, not personal microphone capture. If provider setup fails, show the actual failure and use the labeled prior recording; do not claim a successful live classroom round trip.

## 2:35–3:10 — Baseline backtest

DO: Scroll to Historical backtesting → Run backtest, with defaults5/20, $10,000, fee$1, slippage5bps. Point to equity, return, drawdown and fills.

SAY: “This separate SMA-only baseline tests all161 recorded hourly bars. It finished at$9,615.64: a3.84percent loss, nine fills and about5.92percent maximum drawdown. Signals use completed candles and fills use later opens. This is different from the shorter AI run. It measures this sample under these assumptions and does not establish future performance.”

## 3:10–3:50 — Design, verification and limitations

DO: Point to the blocked HOLD and mention the report/verification document.

SAY: “The main design decision is that AI proposes and code controls execution. A malformed response becomes HOLD. There are69 backend tests and eleven frontend tests, and the GitHub build and browser checks passed. Tests cover invalid responses, unavailable services, accounting, causal fills and audio cleanup. SMA calculations also agree with pandas. Failure tests use explicit mocked providers. The recorded prices are genuine Yahoo history; the saved successful AI and speech calls used real providers. No new live-market AI fill is claimed. Free services can be unavailable, explanations can be wrong, and historical results omit realistic liquidity and other market effects.”

Leave about10seconds for transition/questions. If a call is slow, explain its context and move on; do not repeatedly restart the bot or voice session.

## Quick answers

- HOLD: no new order; cash/position stays as it is, with any open position still exposed to price changes.
- Why two results? AI demonstration stopped after69 bars/five decisions; baseline backtest used all161 bars and SMA alone.
- Does AI control real money? No broker or real orders exist.
- Why later fills? A closing signal is known only after that close; using a previously known price would create look-ahead.
- Source of profit/loss? Decimal simulated ledger, including declared fees/slippage; model prose is not authoritative.
- Where is the app? Localhost on the student's laptop. Public repository/video are accessible separately.
- What failed in development? An empty audio fixture timed out; it was regenerated and verified with nonempty input. One actual model decision was rejected by validation. Chart vision/chat also made some numerical/grouping errors, documented in the report.

## Supporting evidence

- Report: ../report.md
- Verification: assignment4-part3-verification.md
- Bot trace: assignment4-part3-evidence/live-bot-verification.json
- Recording: https://raw.githubusercontent.com/bkaping/expedia-lite/a817832ffd0889b833e2bb8348fef73dbbf884b1/docs/assignment4-part3-evidence/part4-3-demo.mp4

December10 recheck: keep the known AAPL example for the numerical script. ANT (Anthropic) is now an additional supported instrument with verified actual Yahoo history/streaming. Voice follows the selected AI bot account. Real two-way speech rerun returned complete sentences; server UTC labels help avoid model date conversions, but generated explanations can still be wrong. Physical microphone/speakers need an on-laptop check.

Forward paper talking points: cash-only zero P/L is correct until a buy fills. Pending orders wait for an eligible later quote. Held positions revalue unrealized P/L and return; realized P/L changes after a sale. Optional2/3 windows speed indicator response for the demo without guaranteeing a crossover. The AI bot remains a separate5/20 account.
