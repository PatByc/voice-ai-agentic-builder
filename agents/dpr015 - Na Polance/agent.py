import asyncio
import json
import logging
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
from livekit import agents, rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    ChatMessage,
    ConversationItemAddedEvent,
    inference,
    room_io,
)

from temporal_context import poland_now, runtime_calendar_context

load_dotenv(ROOT / ".env")

required_env = ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET")
missing_env = [name for name in required_env if not os.environ.get(name)]
if missing_env:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing_env)}")

logger = logging.getLogger("livekit-demo-agent")
PROMPT_FILE = ROOT / "prompt.md"
KNOWLEDGE_FILE = ROOT / "knowledge.md"
SETTINGS_FILE = ROOT / "settings.json"


def _markdown_block(text: str, heading: str) -> str:
    marker = f"## {heading}"
    try:
        remainder = text.split(marker, 1)[1]
        fenced = remainder.split("```", 2)[1]
    except IndexError as exc:
        raise ValueError(f"Missing fenced block under '{marker}'") from exc
    return fenced.split("\n", 1)[1].rsplit("\n", 1)[0].strip()


prompt = PROMPT_FILE.read_text(encoding="utf-8")
knowledge = KNOWLEDGE_FILE.read_text(encoding="utf-8").strip()
if "{{APPROVED_WEBSITE_FACTS}}" not in prompt:
    raise ValueError("Missing approved website facts placeholder")
prompt = prompt.replace("{{APPROVED_WEBSITE_FACTS}}", knowledge, 1)
SYSTEM_PROMPT = _markdown_block(prompt, "System Prompt")
APPROVED_FACTS = SYSTEM_PROMPT.split("<approved_website_facts>", 1)[1].split(
    "</approved_website_facts>", 1
)[0].strip()
FIRST_MESSAGE = _markdown_block(prompt, "First Message")

settings = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
config = settings["livekit"]

# GPT-Live handles turn detection; no local inference weights are used.
os.environ.setdefault("LIVEKIT_AGENTS_PRELOAD_LOCAL_INFERENCE", "0")


def _first_message_for_now(now: datetime | None = None) -> str:
    local_hour = poland_now(now).hour
    greeting = "Dzień dobry" if 6 <= local_hour < 18 else "Dobry wieczór"
    return FIRST_MESSAGE.format(greeting=greeting)


def _inject_runtime_context(template: str, caller_number: str | None) -> str:
    marker = "# Context\n"
    if template.count(marker) != 1:
        raise ValueError("Expected one Context heading in the prompt")
    phone_context = caller_number or "unavailable in call metadata"
    return template.replace(
        marker,
        f"{marker}{runtime_calendar_context()}\n"
        "- Opening hours: use only the approved website facts; never infer current status when hours are incomplete.\n"
        f"- Lead's phone number: {phone_context}\n",
        1,
    )


def _sip_caller_number(participant) -> str | None:
    if participant.kind != rtc.ParticipantKind.PARTICIPANT_KIND_SIP:
        return None
    identity = participant.identity
    candidates = (
        participant.attributes.get("sip.phoneNumber"),
        identity[4:] if identity.startswith("sip_") else None,
    )
    for value in candidates:
        if isinstance(value, str) and re.fullmatch(r"\+[1-9]\d{7,14}", value):
            return value
    return None


class DemoAssistant(Agent):
    def __init__(self, caller_number: str | None = None) -> None:
        super().__init__(
            instructions=_inject_runtime_context(SYSTEM_PROMPT, caller_number),
            tools=[],
        )

    async def on_enter(self) -> None:
        @self.duplex_session.on("delegation_created")
        def reject_delegation(event) -> None:
            # No backend LLM or retrieval layer exists in demo mode. Return control to
            # GPT-Live with a direct-answer instruction if it delegates unexpectedly.
            logger.warning("Unexpected GPT-Live delegation; returning direct-answer guidance")
            self.duplex_session.append_commentary(
                "Answer directly from your system instructions and approved facts. "
                "If the answer is not confirmed, use the configured missing-information response.",
                delegation_id=event.id,
            )


def _is_terminal_farewell(text: str) -> bool:
    normalized = " ".join(re.sub(r"[^\w\s]", " ", text.casefold()).split())
    return normalized.endswith("do widzenia")


server = AgentServer(num_idle_processes=0)
_sip_sessions: dict[str, dict[str, object]] = {}


async def on_session_end(ctx: agents.JobContext) -> None:
    report = ctx.make_session_report()
    try:
        report_dir = ROOT / ".tmp" / "livekit-session-reports"
        report_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        room_name = "".join(
            character if character.isalnum() or character in "-_" else "_"
            for character in ctx.room.name
        )
        path = report_dir / f"{timestamp}_{settings['project_code'].lower()}_{room_name}.json"
        path.write_text(
            json.dumps(report.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("Saved %s session report locally", settings["project_code"])
    except Exception:
        logger.warning("Could not save %s session report locally", settings["project_code"])
    _sip_sessions.pop(ctx.job.id, None)


def _gpt_live_model() -> inference.DuplexModel:
    return inference.DuplexModel(
        model=config["model"],
        voice=config["voice"],
        extra_kwargs={"delegation": "client"},
    )


@server.rtc_session(agent_name=config["agent_name"], on_session_end=on_session_end)
async def entrypoint(ctx: agents.JobContext):
    sip = {"is_sip": False, "caller": None}
    _sip_sessions[ctx.job.id] = sip

    def capture_sip(participant) -> None:
        if participant.kind != rtc.ParticipantKind.PARTICIPANT_KIND_SIP:
            return
        sip["is_sip"] = True
        sip["caller"] = _sip_caller_number(participant) or sip["caller"]

    @ctx.room.on("participant_connected")
    def on_participant_connected(participant) -> None:
        capture_sip(participant)

    @ctx.room.on("participant_attributes_changed")
    def on_participant_attributes_changed(_changed, participant) -> None:
        capture_sip(participant)

    await ctx.connect()
    for participant in ctx.room.remote_participants.values():
        capture_sip(participant)
    if not ctx.room.remote_participants:
        try:
            capture_sip(await asyncio.wait_for(ctx.wait_for_participant(), timeout=2))
        except TimeoutError:
            pass

    caller_number = sip["caller"] if isinstance(sip["caller"], str) else None
    session = AgentSession(llm=_gpt_live_model())
    assistant = DemoAssistant(caller_number)

    @session.on("conversation_item_added")
    def close_after_farewell(event: ConversationItemAddedEvent) -> None:
        item = event.item
        if not isinstance(item, ChatMessage) or item.role != "assistant":
            return
        if _is_terminal_farewell(item.text_content):
            logger.info("Farewell committed; draining audio and closing session")
            session.shutdown(drain=True)

    logger.info("Starting %s direct GPT-Live demo", settings["project_code"])
    await session.start(
        room=ctx.room,
        agent=assistant,
        room_options=room_io.RoomOptions(delete_room_on_close=True),
    )
    await session.generate_reply(
        instructions=f"Say exactly in Polish: {_first_message_for_now()}"
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
