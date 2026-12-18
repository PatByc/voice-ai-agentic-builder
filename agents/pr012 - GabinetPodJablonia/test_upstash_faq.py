import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from livekit.agents import utils

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from livekit_upstash_faq import query_pr012_faq

load_dotenv(ROOT / ".env")


async def main() -> None:
    async with utils.http_context.open():
        results = await query_pr012_faq("Jakie są godziny otwarcia kliniki Gabinet pod Jablonia?")
    assert results, "Expected at least one Gabinet pod Jablonia FAQ result"
    assert all(isinstance(item, dict) for item in results)
    sources = {item.get("metadata", {}).get("source") for item in results}
    assert sources == {"KB_PR012_Gabinet pod Jablonia_v2.md"}, f"Unexpected KB sources: {sources}"
    print(f"OK: received {len(results)} result(s) from KB_PR012_Gabinet pod Jablonia_v2.md")


if __name__ == "__main__":
    if not os.environ.get("PR012_UPSTASH_VECTOR_REST_TOKEN"):
        raise SystemExit("Load .env before running this check")
    asyncio.run(main())
