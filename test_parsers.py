import struct
import unittest

from app import constants as c
from app.parsers import _b58encode, b58decode, parse_transaction


def b58(b: bytes) -> str:
    return _b58encode(b)


def borsh_str(s: str) -> bytes:
    raw = s.encode()
    return struct.pack("<I", len(raw)) + raw


def make_tx(instructions, inner=None, err=None):
    return {
        "slot": 123, "blockTime": 1_700_000_000,
        "meta": {"err": err, "innerInstructions": inner or []},
        "transaction": {"message": {"accountKeys": [{"pubkey": "SIGNER", "signer": True}],
                                    "instructions": instructions}},
    }


class ParserTests(unittest.TestCase):
    def test_b58_roundtrip(self):
        for raw in (b"\x00\x00abc", b"hello world", bytes(range(1, 40))):
            self.assertEqual(b58decode(b58(raw)), raw)

    def test_pumpfun_create(self):
        disc = anchor = next(iter(c.PUMPFUN_CREATE_DISCS))
        data = disc + borsh_str("Doge") + borsh_str("DOGE") + borsh_str("https://x/y.json") + b"\x01" * 32
        ix = {"programId": c.PUMPFUN_PROGRAM, "accounts": ["MINT1", "a", "b"], "data": b58(data)}
        init = {"program": "spl-token", "programId": "Tok",
                "parsed": {"type": "initializeMint2", "info": {"mint": "MINT1"}}}
        tx = make_tx([ix], inner=[{"index": 0, "instructions": [init]}])
        evs = parse_transaction(tx, "sig1")
        self.assertEqual(len(evs), 1)
        e = evs[0]
        self.assertEqual((e.kind, e.source, e.mint, e.symbol, e.name, e.creator),
                         ("token_created", "pumpfun", "MINT1", "DOGE", "Doge", "SIGNER"))

    def test_failed_tx_ignored(self):
        ix = {"programId": c.PUMPFUN_PROGRAM, "accounts": ["M"],
              "data": b58(next(iter(c.PUMPFUN_CREATE_DISCS)))}
        self.assertEqual(parse_transaction(make_tx([ix], err={"InstructionError": [0, "x"]}), "s"), [])

    def test_raydium_amm_initialize2(self):
        acc = [f"A{i}" for i in range(16)]
        acc[8], acc[9], acc[4] = c.WSOL, "TOKEN", "POOL"  # quote listed first: must be swapped
        ix = {"programId": c.RAYDIUM_AMM_V4, "accounts": acc, "data": b58(b"\x01" + b"\x00" * 10)}
        e = parse_transaction(make_tx([ix]), "s")[0]
        self.assertEqual((e.kind, e.mint, e.quote_mint, e.pool_address),
                         ("pool_created", "TOKEN", c.WSOL, "POOL"))

    def test_raydium_cpmm_initialize(self):
        acc = ["CREATOR", "cfg", "auth", "POOL", "TOKEN", c.USDC, "lp"]
        ix = {"programId": c.RAYDIUM_CPMM, "accounts": acc, "data": b58(c.RAYDIUM_CPMM_INITIALIZE_DISC + b"\x00")}
        e = parse_transaction(make_tx([ix]), "s")[0]
        self.assertEqual((e.mint, e.quote_mint, e.source), ("TOKEN", c.USDC, "raydium_cpmm"))

    def test_pumpswap_migration_in_inner_instruction(self):
        acc = ["POOL", "cfg", "CREATOR", "TOKEN", c.WSOL]
        inner = {"programId": c.PUMPSWAP_PROGRAM, "accounts": acc,
                 "data": b58(c.PUMPSWAP_CREATE_POOL_DISC + b"\x00")}
        outer = {"programId": c.PUMPFUN_PROGRAM, "accounts": [], "data": b58(b"\x09" * 8)}
        e = parse_transaction(make_tx([outer], inner=[{"index": 0, "instructions": [inner]}]), "s")[0]
        self.assertEqual((e.source, e.mint, e.pool_address), ("pumpswap", "TOKEN", "POOL"))

    def test_unrelated_instruction_ignored(self):
        ix = {"programId": c.PUMPFUN_PROGRAM, "accounts": ["x"], "data": b58(b"\x07" * 8)}
        self.assertEqual(parse_transaction(make_tx([ix]), "s"), [])


if __name__ == "__main__":
    unittest.main()
