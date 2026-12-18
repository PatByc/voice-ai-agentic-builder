# LiveKit integration audit

## Existing provider conventions

- `agents/registry.json` maps stable project codes to folders and optional active versions.
- Each folder uses `settings.json`, `prompt.md`, and `tests.md`.
- `accounts/accounts.json` stores provider account labels, never secrets.
- Vapi keeps full provider config beside agent and uses guarded script actions.
- `.pi/mcp.json` contains project-required MCP endpoints with environment references.
- Provider snapshots and environment files are ignored.

LiveKit follows these conventions through registry lookup, settings metadata, prompt blocks, guarded mutations, environment-only credentials, and provider docs. Unlike Vapi, executable worker code is shared because LiveKit deploys a worker rather than a hosted assistant JSON object.

## Supply-chain preflight

Reviewed official-source metadata cached in `docs/livekit/SOURCE.yaml`:

- `livekit-agents==1.8.8`, official `livekit/agents` source revision `ceb3d598f07e3bb865ea04a45f44ec5d8da3f062`.
- `livekit-api==1.2.2`, official `livekit/python-sdks` revision `462e1032249f7163dba248045a159c847a9301f3`.
- Official protocol revision `c45251b06f468f6095c5e4fd69b4cc12cc3fbe96`, Apache-2.0.
- Official Docs MCP: `https://docs.livekit.io/mcp`; remote mutable documentation service, no project credentials.
- LiveKit CLI remains an external executable. Install only from current official LiveKit instructions; authenticate to development project first.

Pinned direct Python dependencies reduce drift. Transitive packages remain resolved by pip at install time because no platform-specific lockfile was generated. Before production, generate and review a hash-locked requirements file on deployment platform.

## Trust boundaries

- Worker receives room audio, participant metadata, and dispatch metadata from network.
- Server SDK credentials can manage rooms, dispatches, and SIP resources.
- SIP calls can contact real people and incur charges.
- LiveKit Inference sends media/text to selected model providers under LiveKit's service path.
- Cloud deployment uploads worker source and installs dependencies.

## Verdicts

| Action | Verdict | Condition |
|---|---|---|
| Inspect source/docs | Safe | Official pinned sources recorded locally |
| Configure Docs MCP | Safe with residual mutable-vendor risk | No credentials attached |
| Install Python dependencies | Requires normal package-install approval | Use isolated `.venv`; pinned direct versions |
| Run local worker | Safe with scoped development credentials | Development project only |
| Deploy Cloud worker | Requires explicit operator action | Review account/project and generated deployment files |
| Create dispatch/SIP resources | Guarded | Explicit confirmation and stable IDs |
| Place outbound call | Guarded, potentially billable | Explicit call confirmation plus legal/caller-ID review |
