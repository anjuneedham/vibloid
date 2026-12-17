# Chess Analysis (static, no backend)

Runs **real Stockfish 19 (NNUE "lite" net) compiled to WebAssembly** inside your browser. No server and no API keys.

- Import games: paste PGN, fetch recent games from Lichess or Chess.com by username, or set a FEN
- Full game review: per-move eval, best move, classification (best / excellent / good / inaccuracy / mistake / blunder) and lichess-style accuracy %
- Eval bar, clickable eval graph, live multi-PV lines with best-move arrow
- Click pieces to explore your own variations; ← / → / Home / End / F keys

## Deploy on Vercel
New Project → import this repo → set **Root Directory** to `chess`, Framework Preset **Other**, no build command. `vercel.json` sends the COOP/COEP headers so the multi-threaded engine is used. Without them it falls back to the single-threaded build.

Local: serve the folder with any static server (multi-threading needs the same two headers).

Engine: stockfish.js 19.0.2 (GPLv3, see `engine/Copying.txt`). Board logic: chess.js 1.4.0 (BSD-2). Pieces: cburnett set by Colin M.L. Burnett (CC BY-SA 3.0), from @lichess-org/chessground.
