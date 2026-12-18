import logging
import os

import aiohttp
from livekit.agents import RunContext, function_tool, utils
from livekit.agents.llm import ToolError

logger = logging.getLogger("pr012-livekit-faq")


async def query_pr012_faq(data: str) -> list[dict]:
    url = os.environ.get("PR012_UPSTASH_VECTOR_REST_URL", "").rstrip("/")
    token = os.environ.get("PR012_UPSTASH_VECTOR_REST_TOKEN", "")
    if not url or not token:
        raise RuntimeError("PR012 Upstash credentials are required")

    timeout = aiohttp.ClientTimeout(total=20)
    async with utils.http_context.http_session().post(
        f"{url}/query-data/pr012-faq",
        headers={"Authorization": f"Bearer {token}"},
        json={"data": data, "topK": 3, "includeData": True, "includeMetadata": True},
        timeout=timeout,
    ) as response:
        if response.status != 200:
            raise RuntimeError(f"Upstash returned HTTP {response.status}")
        result = await response.json()

    if isinstance(result, dict):
        result = result.get("result")
    if not isinstance(result, list):
        raise RuntimeError("Upstash returned malformed search results")
    return result


@function_tool(name="search_pr012_faq")
async def search_pr012_faq(context: RunContext, data: str) -> list[dict]:
    """Search approved Gabinet pod Jabłonią clinic information before answering a clinic-specific factual question.

    Args:
        data: Complete caller question with relevant conversational context, not keywords alone.
    """
    logger.info("Approved FAQ lookup started")
    try:
        results = await query_pr012_faq(data)
    except Exception as exc:
        logger.warning("Approved FAQ lookup failed")
        raise ToolError("No reliable Gabinet pod Jabłonią knowledge result is available. Do not guess; refer the caller to clinic staff.") from exc
    logger.info("Approved FAQ lookup completed: %d result(s)", len(results))
    return results
