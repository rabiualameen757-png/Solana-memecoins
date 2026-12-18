import hashlib

# Program IDs. Verify against a block explorer before relying on them.
PUMPFUN_PROGRAM = "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P"
PUMPSWAP_PROGRAM = "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA"
RAYDIUM_AMM_V4 = "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8"
RAYDIUM_CPMM = "CPMMoo8L3F4NbTegBCKVNunggL7H1ZpdTHKxQB5qKP1C"

WSOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
QUOTE_MINTS = {WSOL, USDC}


def anchor_discriminator(ix_name: str) -> bytes:
    """Anchor instruction discriminator: first 8 bytes of sha256('global:<name>')."""
    return hashlib.sha256(f"global:{ix_name}".encode()).digest()[:8]


PUMPFUN_CREATE_DISCS = {anchor_discriminator("create"), anchor_discriminator("create_v2")}
PUMPSWAP_CREATE_POOL_DISC = anchor_discriminator("create_pool")
RAYDIUM_CPMM_INITIALIZE_DISC = anchor_discriminator("initialize")
RAYDIUM_AMM_INITIALIZE2_TAG = b"\x01"  # native (non-Anchor) program: 1-byte instruction tag

# Cheap log-line prefilters used on the WebSocket stream; the parser re-verifies everything.
PUMPFUN_LOG_LINES = {"Program log: Instruction: Create", "Program log: Instruction: CreateV2"}
PUMPSWAP_LOG_LINES = {"Program log: Instruction: CreatePool"}
RAYDIUM_CPMM_LOG_LINES = {"Program log: Instruction: Initialize"}
RAYDIUM_AMM_LOG_PREFIX = "Program log: initialize2"
