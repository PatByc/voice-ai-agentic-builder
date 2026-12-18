import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import Agent, AgentServer, AgentSession, inference

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def _markdown_block(text: str, heading: str) -> str:
    marker = f"## {heading}"
    try:
        remainder = text.split(marker, 1)[1]
        fenced = remainder.split("```", 2)[1]
    except IndexError as exc:
        raise ValueError(f"Missing fenced block under '{marker}'") from exc
    return fenced.split("\n", 1)[1].rsplit("\n", 1)[0].strip()


def load_config(project_code: str) -> tuple[dict, str, str]:
    registry = json.loads((ROOT / "agents" / "registry.json").read_text(encoding="utf-8"))
    matches = [item for item in registry["agents"] if item["project_code"] == project_code]
    if len(matches) != 1:
        raise ValueError(f"Expected one registry entry for {project_code}; found {len(matches)}")
    entry = matches[0]
    folder = ROOT / "agents" / entry["folder"]
    if entry.get("active_version"):
        folder /= entry["active_version"]
    settings = json.loads((folder / "settings.json").read_text(encoding="utf-8"))
    if settings.get("provider") != "livekit":
        raise ValueError(f"{project_code} provider must be livekit")
    prompt = (folder / "prompt.md").read_text(encoding="utf-8")
    return settings, _markdown_block(prompt, "System Prompt"), _markdown_block(prompt, "First Message")


PROJECT_CODE = os.environ.get("LIVEKIT_PROJECT_CODE", "")
if not PROJECT_CODE:
    raise RuntimeError("LIVEKIT_PROJECT_CODE is required")
SETTINGS, SYSTEM_PROMPT, FIRST_MESSAGE = load_config(PROJECT_CODE)
CONFIG = SETTINGS.get("livekit", {})
AGENT_NAME = CONFIG.get("agent_name") or SETTINGS["agent_name"]


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=SYSTEM_PROMPT)


server = AgentServer()


@server.rtc_session(agent_name=AGENT_NAME)
async def entrypoint(ctx: agents.JobContext):
    session = AgentSession(
        stt=inference.STT(model=CONFIG["stt_model"], language=CONFIG.get("language")),
        llm=inference.LLM(model=CONFIG["llm_model"]),
        tts=inference.TTS(model=CONFIG["tts_model"], voice=CONFIG["voice"]),
    )
    await session.start(room=ctx.room, agent=Assistant())
    await ctx.connect()
    if FIRST_MESSAGE:
        await session.generate_reply(instructions=f"Say exactly: {FIRST_MESSAGE}")


if __name__ == "__main__":
    agents.cli.run_app(server)
