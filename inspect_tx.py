"""Verify parser layouts against a real transaction: python -m app.tools.inspect_tx <signature>"""
import asyncio
import json
import sys

from ..config import get_settings
from ..parsers import parse_transaction
from ..rpc import RpcClient


async def main(sig: str) -> None:
    s = get_settings()
    rpc = RpcClient(s.solana_rpc_http_url)
    try:
        tx = await rpc.get_transaction(sig)
        if not tx:
            print("transaction not found")
            return
        events = parse_transaction(tx, sig)
        print(json.dumps([e.to_dict() for e in events], indent=2) if events else "no discovery events parsed")
    finally:
        await rpc.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
