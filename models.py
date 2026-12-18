from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional


@dataclass(frozen=True)
class DiscoveryEvent:
    kind: str  # "token_created" | "pool_created"
    source: str  # "pumpfun" | "pumpswap" | "raydium_amm_v4" | "raydium_cpmm"
    signature: str
    slot: Optional[int]
    block_time: Optional[int]
    mint: str
    creator: Optional[str] = None
    pool_address: Optional[str] = None
    quote_mint: Optional[str] = None
    name: Optional[str] = None
    symbol: Optional[str] = None
    uri: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)
