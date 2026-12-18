# Solana Memecoin Bot — Phases 1–2 (Discovery)

**Status:** paper-only. This build discovers new tokens and pools and stores them. It does **not** analyze,
score, or trade yet. There is no live-trading code.

## What works
- Streams logs from Pump.fun, PumpSwap (migrations), Raydium AMM v4 and Raydium CPMM over WebSocket.
- Fetches each matching transaction, parses new-token / new-pool events, stores them idempotently in Postgres,
  and publishes them to the Redis stream `discovery:events`.
- Reconnects with backoff, drops (and logs) events if the queue is full, warns when a stream goes quiet.

## Not verified yet (do this first)
- Parser tests use synthetic transactions. Account-index layouts for Raydium / PumpSwap and the Pump.fun
  instruction format come from public IDLs and may have changed. Check real ones:
  `python -m app.tools.inspect_tx <signature>` (grab signatures from a block explorer).
- Not run against a live RPC in the build environment (no network there).
- Token name/symbol are read from Pump.fun instruction args only; Raydium-only tokens get metadata later.

## Run
```bash
cp .env.example .env        # fill in RPC URLs (needs logsSubscribe support; paid tier recommended)
docker compose up --build   # postgres + redis + discovery
```
Check results:
```bash
docker compose exec postgres psql -U bot -c "select mint,symbol,first_seen_source,first_seen_at from tokens order by first_seen_at desc limit 10;"
docker compose exec redis redis-cli XLEN discovery:events
```
Local (no Docker): `cd backend && pip install -r requirements.txt && python -m app.discovery.service`

## Test
`cd backend && python -m unittest discover -s tests -t . -v`

## Env vars
`SOLANA_RPC_HTTP_URL`, `SOLANA_RPC_WS_URL` (required), `DATABASE_URL`, `REDIS_URL`, `TRADING_MODE=paper`,
`MAX_EVENT_AGE_SECONDS`, `RPC_CONCURRENCY`, `QUEUE_SIZE`, `LOG_LEVEL`.

## Cost note
Each discovered event costs one `getTransaction` call; Pump.fun creates are frequent, so expect high RPC
volume. Tune `RPC_CONCURRENCY` to your plan's rate limit.

## Next: Phase 3 — security and liquidity analyzers (on-chain mint/freeze authority, Token-2022 extensions, LP burn checks).

## Disclaimer
Experimental software, not financial advice. Memecoin trading is high risk and most participants lose money.
Never put a private key or `.env` file in version control; `.gitignore` already excludes `.env`.
