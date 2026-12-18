# GPT-Live farewell before `endCall`: research

**Date:** 2026-11-15  
**Case:** PR011 Tatravet on Vapi GPT-Live

## Finding

Vapi GPT-Live cannot currently guarantee this conversational sequence through prompt/config alone:

1. speak a complete farewell;
2. wait until caller hears all audio;
3. invoke `endCall`.

Vapi documents the race directly: the assistant may be cut off before finishing goodbye because call ending happens as soon as reasoner takes the action. Speaker and reasoner run concurrently, and that concurrency applies to every tool. [[Vapi GPT-Live quickstart](https://docs.vapi.ai/gpt-live/quickstart)] [[Vapi conversation design](https://docs.vapi.ai/gpt-live/design)]

PR011 reproduces exactly this behavior. Caller says `Nie, to tyle, dziękuję`; speaker emits short `Jasne.` while reasoner calls `endCall`; Vapi immediately ends call. Exact farewell instructions do not create playback ordering.

## Vapi architecture and limits

### Speaker and reasoner are concurrent

Vapi defines speaker as caller-facing voice and reasoner as tool-running worker. Speaker delegates; reasoner acts from transcript snapshot. They run at same time. Reasoner does not see speaker prompt, and speaker has no tools. [[Vapi conversation design](https://docs.vapi.ai/gpt-live/design)]

Consequence: phrase in speaker prompt and `endCall` in reasoner prompt are independent concurrent outputs, not ordered steps.

### Inline GPT-Live hangup has no playback-drain setting

Documented GPT-Live configuration is:

```json
{
  "model": {
    "reasoner": {
      "instructions": "Call endCall when the caller asks to end the call or says goodbye."
    },
    "tools": [
      { "type": "endCall" }
    ]
  }
}
```

No documented `delay`, `waitForSpeech`, `waitForPlayout`, `blocking`, or farewell field exists for inline GPT-Live `endCall`. [[Vapi GPT-Live quickstart](https://docs.vapi.ai/gpt-live/quickstart)] [[Vapi GPT-Live tools](https://docs.vapi.ai/gpt-live/tools)]

### Classic Hang Up behavior is not proof for GPT-Live

Classic Vapi Hang Up docs say configured goodbye plays before call ends and otherwise use `endCallMessage` or a language-default goodbye. GPT-Live has separate compatibility and execution semantics; its quickstart explicitly warns goodbye may be cut off. Do not transfer classic guarantees to GPT-Live. [[Vapi Hang Up tool](https://docs.vapi.ai/tools/hang-up)] [[Vapi GPT-Live quickstart](https://docs.vapi.ai/gpt-live/quickstart)]

### Hooks can order actions, but final goodbye may still be cut short

Vapi idle-call guidance supports a final hook that asks for goodbye and then ends call. However, Vapi's GPT-Live design page still warns: “The goodbye may be cut short.” Hooks solve silent-caller timeout policy; they do not provide a conversational playback-drain primitive. [[Vapi conversation design](https://docs.vapi.ai/gpt-live/design)] [[Vapi assistant hooks](https://docs.vapi.ai/assistants/assistant-hooks)]

## Why `Jasne.` appears

`Jasne.` is speaker output, not output from `endCall`. Generic speaker instructions permit short acknowledgments while backend work runs and list `jasne` among examples. Call termination is backend work, so speaker can choose shortest acknowledgment while reasoner acts. It reaches caller before longer farewell; then `endCall` cuts remaining output.

Scoping acknowledgment rules away from termination may remove `Jasne.`, but cannot guarantee replacement farewell finishes.

## OpenAI Realtime perspective

OpenAI's Realtime transports expose generated audio and transport events, but playback completion depends on transport architecture. With custom WebSocket playback, application owns PCM playback. With browser WebRTC, SDK/provider manages playback. Tool execution and media playback remain separate concerns. [[OpenAI Agents SDK: Realtime transport](https://openai.github.io/openai-agents-js/guides/voice-agents/transport/)]

A custom telephony bridge can therefore implement explicit drain semantics: receive farewell audio, enqueue it to carrier, wait for carrier playback acknowledgment/mark, then issue hangup. This is application orchestration, not model prompting.

A Telnyx/OpenAI Realtime reference implementation documents same race: function call arrives while goodbye audio remains queued. Its fix waits for Telnyx playback mark before hangup, with timeout fallback. This is useful implementation evidence, but not Vapi behavior or an official OpenAI guarantee. [[Telnyx realtime AI demo PR #5](https://github.com/team-telnyx/realtime-ai-demo/pull/5)]

## LiveKit comparison

LiveKit exposes primitives Vapi GPT-Live does not expose in assistant configuration:

- Python function-call context provides `wait_for_playout()`, documented to wait for spoken response before current tool finishes/runs.
- JavaScript `SpeechHandle` provides `waitForPlayout()`.
- Session shutdown supports graceful draining of pending speech.
- `EndCallTool` handles cleanup and call disconnection.

These primitives allow code-owned ordering: speak farewell, await playout, then delete room/end call. [[LiveKit Python voice API](https://docs.livekit.io/reference/python/livekit/agents/voice/)] [[LiveKit JS SpeechHandle](https://docs.livekit.io/reference/agents-js/classes/agents.voice.SpeechHandle.html)] [[LiveKit job lifecycle](https://docs.livekit.io/agents/server/job/)] [[LiveKit EndCallTool](https://docs.livekit.io/agents/prebuilt/tools/end-call-tool/)]

This does not mean LiveKit's default model behavior automatically solves farewell timing. It means developer can enforce sequence in code.

## Options for PR011

### A. Keep Vapi GPT-Live inline `endCall` — recommended now

Behavior:

```text
caller closes conversation → reasoner calls endCall → immediate hangup
```

Pros: reliable termination; no backend.  
Cons: farewell can be absent or clipped; short acknowledgment may escape.

Prompt policy should optimize honesty, not promise ordering:

```text
For call termination, delegate immediately. Do not use a generic acknowledgment.
```

A very short `Do widzenia.` may sometimes play, but remains best-effort.

### B. Custom delayed hangup service on Vapi

Would require a custom function/tool and a supported Vapi control path that can know caller-facing audio has drained before invoking hangup. A fixed sleep is not sufficient: generated audio duration, network buffer, carrier buffer, and interruptions vary. Current Vapi GPT-Live docs do not expose a playback-complete callback to assistant tool configuration, so feasibility requires Vapi support confirmation or lower-level media integration.

### C. Move termination orchestration to LiveKit/custom OpenAI Realtime

Implement:

```text
speak farewell → await playout/drain → hang up → timeout fallback
```

Pros: deterministic ordering under application control.  
Cons: architecture change; code, deployment, telephony, monitoring, and failure handling.

## Recommendation

Keep Vapi GPT-Live for PR011 and prioritize successful `endCall`. Remove `Jasne.` from termination path. Use either silence or best-effort `Do widzenia.`; do not promise full branded farewell.

Only change architecture if complete branded farewell is business-critical. If so, prototype LiveKit `wait_for_playout()` plus end-call sequence, or ask Vapi support whether GPT-Live offers an undocumented/roadmapped playback-drain event before investing in custom Vapi tooling.

## Test matrix

Run at least five fresh published calls for each:

1. `Nie, to tyle.` — must invoke `endCall`.
2. `Do widzenia.` — must invoke `endCall`.
3. `Dziękuję.` — should not hang up unless policy intentionally treats thanks as final.
4. `Dziękuję, mam jeszcze pytanie.` — must not hang up.
5. `Proszę chwilę poczekać.` — must not hang up.

For each call record:

- exact audible final words from recording;
- transcript;
- delegation event;
- `endCall` tool call/result;
- ended reason;
- time from final caller utterance to disconnect.
