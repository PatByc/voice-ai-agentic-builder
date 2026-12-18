# PR012 client demo → production-equivalent LiveKit handoff

## Decision

`/demo/pr012?key=j8cni` must use the active PR012 LiveKit agent and treat the browser call like a normal call. It replaces only PSTN/Telnyx/SIP ingress with browser microphone ingress. It must still produce recording, transcript, post-call analysis, callback classification, EOCR delivery and dashboard analytics through PR012 infrastructure.

Do not use Vapi/Daily for PR012. Existing Vapi demos must remain unchanged.

## Existing building blocks to reuse

- Client demo page and public link gate: `demo/pages/client-demo-page.mjs`, `demo/projects/demos/pr012/config.mjs`.
- Trusted demo registry: `demo/projects/demos/index.mjs`, `demo/projects/demos/types.mjs`.
- Existing provider rendering seam: `demo/components/demos/assistant-renderer.mjs` and current Vapi adapter.
- Shared lifecycle/UI: `app/voice-controller.mjs`.
- Current Vapi browser transport: `app/voice-transport.mjs` (do not overload its Vapi-specific descriptor; add a LiveKit adapter).
- Session API and routing: `api/session.mjs`, `api/voice.mjs`, `app/vercel-handler.mjs`.
- Durable session store: `app/supabase-store.mjs`, `supabase/migrations/202606150001_demo_sessions.sql`.
- Existing LiveKit room/token implementation: `app/livekit-demo-session.mjs`, `app/livekit-demo-registry.mjs`, `app/livekit-demo-profiles.json`.
- Existing tests: `tests/livekit-demo-session.test.mjs`, `tests/persistent-demo.test.mjs`, `tests/voice-service.test.mjs`, `tests/vercel-handler.test.mjs`, `tests/voice-controller.test.mjs`, `tests/demo-registry.test.mjs`.
- Build/routes/tracking: `scripts/build.mjs`, `vercel.json`, `demo/hooks/use-demo-tracking.mjs`, `app/analytics.mjs`.

## Trusted routing contract

1. `client-demo-page.mjs` derives `projectId=pr012` from the route and validates the public UI gate as today.
2. Session creation sends the route project ID and public gate to the backend once. The gate is not API authorization; it only proves the same public link selection the UI made.
3. `vercel-handler.mjs` validates the project using the server-side demos registry and persists an authoritative voice profile in the session state: project ID, provider and server-owned agent name/config version. Extend the existing Supabase session contract/migration; do not keep this binding only in process memory.
4. Subsequent `/api/voice` takes only the bearer session and language. It reads provider/project/agent from the session. Reject browser fields that attempt to provide or override project ID, provider, agent name, prompt, assistant ID or room.
5. For existing Vapi profiles, call the current `voice-service.mjs` flow unchanged.
6. For PR012 LiveKit, use the existing server-side token/room logic in `app/livekit-demo-session.mjs`, but route trusted PR012 config to agent `pr012-gabinet-pod-jablonia` rather than the shared DPR demo agent. Do not copy the prompt into vetvoice; the active agent source remains `voice-ai-agentic-builder/agents/pr012 - GabinetPodJablonia`.
7. Return a discriminated safe descriptor. It may contain provider, LiveKit URL, one-room participant token, room name and max duration. It must not expose API key/secret, prompt, configuration or arbitrary dispatch controls.
8. Add a LiveKit browser transport adapter selected by `assistant-renderer.mjs`; preserve `voice-controller.mjs` lifecycle, microphone ownership, timers, errors, start/end events and tracking.

## Full-call parity requirement

PR012 Railway worker has `LIVEKIT_EOCR_INCLUDE_BROWSER=true`. Therefore browser rooms must NOT be excluded from EOCR. A completed browser call must:

- be recorded to the isolated `PR012-Recordings` bucket;
- persist durable report outbox before dashboard delivery;
- be replayable by `PR012 Recordings Archive`;
- appear in PR012 dashboard PostgreSQL as `isDemo=false`;
- include transcript, summary, reason, urgent/callback decision and recording state;
- prompt for callback phone when needed because browser ingress has no SIP caller number.

Dashboard is already `DEMO_MODE=false`; the 10 synthetic showcase rows remain stored as `isDemo=true` but are intentionally hidden from the real view.

## LiveKit environment

Vercel needs server-side LiveKit URL/key/secret that match the same LiveKit project used by registered worker `pr012-gabinet-pod-jablonia`. Do not reuse browser-visible values as credentials. Validate URL/key/secret together and fail closed. Keep current origin checks, TTL, rate limits and one voice claim per session.

The existing `app/livekit-demo-session.mjs` dispatches `shared-demo-agent` for DPR profiles. Deepen it or add a server module so registry data determines the trusted agent name. Never accept agent name from browser input. Avoid a second unrelated LiveKit implementation.

## Provider/frontend changes

- Update `demo/projects/demos/pr012/config.mjs` to select the LiveKit assistant type and server-routed profile; remove Vapi runtime claims that no longer apply.
- Extend `demo/projects/demos/types.mjs` only with fields needed for trusted routing and validate them strictly.
- Extend `assistant-renderer.mjs` to select the LiveKit adapter while preserving Vapi behavior.
- Keep `client-demo-page.mjs` tracking `project_id=pr012`; add provider metadata only if the existing analytics schema allows it.
- Do not use PR012's legacy `prompt.md`, `settings.json` or `vapi.config.json` under `demo/projects/demos/pr012` as the active agent source.

## Security invariants

- `?key=j8cni` stays a public UI gate, not a bearer credential.
- Session bearer remains random, hashed at rest and short-lived.
- Project/provider/agent binding is server-validated once and immutable.
- Browser receives a room-scoped, short-lived participant token only.
- Token grants only the required join/publish/subscribe capability for one room.
- Browser cannot dispatch arbitrary agents, select rooms or submit prompts.
- Origin checks and session/call claim limits stay in force.
- Do not log tokens, transcripts, phone numbers, LiveKit credentials or complete provider errors.
- Apply per-IP/project/session abuse controls before public exposure; every public link holder can incur real LiveKit/model/storage cost.

## Tests required before merge

1. PR012 registry selects LiveKit and trusted agent `pr012-gabinet-pod-jablonia` server-side.
2. Existing Vapi demo descriptors/lifecycle remain unchanged.
3. Unknown/inactive project and invalid public gate fail before token signing.
4. Session persists immutable project/provider/agent binding through Supabase RPCs and concurrent updates.
5. `/api/voice` rejects project/provider/agent/prompt/room override fields.
6. Token is scoped to the generated room and dispatch uses only trusted registry agent.
7. LiveKit descriptor does not leak credentials/config.
8. LiveKit transport preserves permission, connect, active, speech, timeout, end, reconnect/error and cleanup behavior expected by `voice-controller.mjs`.
9. PostHog lifecycle retains `project_id=pr012`.
10. Browser room is intentionally eligible for PR012 EOCR (do not add client-side assumptions that it is excluded).
11. Existing build creates `/demo/pr012` and Vercel routes APIs/static assets correctly.
12. Run `npm run check`; distinguish mocked tests from live acceptance.

## Live acceptance (explicitly billable/external)

After owner approval for a live test:

1. Open `/demo/pr012?key=j8cni` on the deployed Vercel origin.
2. Complete one short browser conversation and request callback data so missing SIP caller-number behavior is exercised.
3. Confirm worker logs show job/session without errors.
4. Confirm PR012 dashboard shows one new `isDemo=false` call with transcript/classification.
5. Confirm audio exists in `PR012-Recordings` and playback is session-protected.
6. Confirm archive queue is empty after accepted delivery.
7. Verify no PR011 database/bucket/agent receives the call.

Do not change Telnyx/SIP or production phone routing for this feature.

## External references

- Agent source: `PatByc/voice-ai-agentic-builder`, `agents/pr012 - GabinetPodJablonia`, currently deployed from commit `1156a44` or later.
- Dashboard/runtime handover: `PR012 - GabinetPodJablonia/docs/RAILWAY-TOPOLOGY.md`, `docs/RECORDINGS.md`, `docs/AGENT-SOURCE.md`.
- Active dashboard: `https://gabinetpodjablonia.liniavet.pl`.
