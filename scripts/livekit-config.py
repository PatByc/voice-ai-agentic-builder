import argparse
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET")


def agent_paths(code):
    registry = json.loads((ROOT / "agents" / "registry.json").read_text(encoding="utf-8"))
    matches = [x for x in registry["agents"] if x["project_code"] == code]
    if len(matches) != 1:
        raise ValueError(f"Expected one registry entry for {code}; found {len(matches)}")
    entry = matches[0]
    folder = ROOT / "agents" / entry["folder"]
    if entry.get("active_version"):
        folder /= entry["active_version"]
    return folder, json.loads((folder / "settings.json").read_text(encoding="utf-8"))


def validate(code, require_credentials=False):
    folder, settings = agent_paths(code)
    if settings.get("provider") != "livekit":
        raise ValueError("settings.provider must be livekit")
    cfg = settings.get("livekit", {})
    required = ("agent_name", "stt_model", "llm_model", "tts_model", "voice")
    missing = [x for x in required if not cfg.get(x)]
    if missing:
        raise ValueError("Missing livekit settings: " + ", ".join(missing))
    prompt = (folder / "prompt.md").read_text(encoding="utf-8")
    for heading in ("## System Prompt", "## First Message"):
        if heading not in prompt or prompt.split(heading, 1)[1].count("```") < 2:
            raise ValueError(f"Missing fenced block under {heading}")
    if require_credentials:
        absent = [x for x in REQUIRED if not os.environ.get(x)]
        if absent:
            raise ValueError("Missing environment variables: " + ", ".join(absent))
    return folder, settings


async def remote(args):
    from livekit import api

    _, settings = validate(args.project_code, True)
    client = api.LiveKitAPI()
    try:
        if args.action == "list-rooms":
            result = await client.room.list_rooms(api.ListRoomsRequest())
        elif args.action == "create-dispatch":
            if not args.confirm:
                raise ValueError("Remote mutation blocked; pass --confirm")
            result = await client.agent_dispatch.create_dispatch(api.CreateAgentDispatchRequest(
                room=args.room, agent_name=settings["livekit"]["agent_name"], metadata=args.metadata or ""
            ))
        elif args.action == "outbound-call":
            if not args.confirm_outbound_call:
                raise ValueError("Billable outbound call blocked; pass --confirm-outbound-call")
            cfg = settings["livekit"]
            trunk = args.trunk_id or cfg.get("outbound_trunk_id")
            if not trunk or not args.phone_number or not args.room:
                raise ValueError("--trunk-id, --phone-number, and --room are required")
            result = await client.sip.create_sip_participant(api.CreateSIPParticipantRequest(
                sip_trunk_id=trunk, sip_call_to=args.phone_number, room_name=args.room,
                participant_identity=args.identity or "phone-callee", participant_name=args.phone_number,
                wait_until_answered=True,
            ))
        else:
            raise ValueError(f"Unsupported remote action: {args.action}")
        print(result)
    finally:
        await client.aclose()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("validate", "self-test", "dev", "start", "deploy-create", "deploy", "list-rooms", "create-dispatch", "outbound-call"))
    parser.add_argument("--project-code", required=True)
    parser.add_argument("--confirm", action="store_true")
    parser.add_argument("--confirm-outbound-call", action="store_true")
    parser.add_argument("--room")
    parser.add_argument("--metadata")
    parser.add_argument("--trunk-id")
    parser.add_argument("--phone-number")
    parser.add_argument("--identity")
    args = parser.parse_args()
    if args.action in ("validate", "self-test"):
        validate(args.project_code)
        print(f"LiveKit configuration valid: {args.project_code}")
        return
    if args.action in ("dev", "start"):
        validate(args.project_code, True)
        env = os.environ.copy()
        env["LIVEKIT_PROJECT_CODE"] = args.project_code
        raise SystemExit(subprocess.call([sys.executable, str(ROOT / "livekit" / "agent.py"), args.action], env=env))
    if args.action in ("deploy-create", "deploy"):
        validate(args.project_code)
        command = "create" if args.action == "deploy-create" else "deploy"
        raise SystemExit(subprocess.call(["lk", "agent", command], cwd=ROOT / "livekit"))
    asyncio.run(remote(args))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
