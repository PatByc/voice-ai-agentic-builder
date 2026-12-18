# PR012 LiveKit worker — Railway handoff

This folder is the source of truth for `PR012 LiveKit Agent` (`a97e3c2d-2371-4088-9afd-a094300fe059`). `settings.json` has `clinic_approved=true`, approved OCR/FAQ facts and agent name `pr012-gabinet-pod-jablonia`.

Railway source:
- repository: `PatByc/voice-ai-agentic-builder`, branch `main`;
- root directory: `/agents/pr012 - GabinetPodJablonia`;
- config file: `/agents/pr012 - GabinetPodJablonia/railway.json`;
- one worker replica, 600-second drain, no public domain or healthcheck.

Use only PR012-scoped LiveKit key/secret, private PR012 dashboard EOCR endpoint/secret and PR012-Recordings bucket references. Never give the worker database credentials or PR011 storage credentials. The current LiveKit URL/project boundary is shared with PR011, while API credentials, worker name and Railway service are separate.

The configured `gpt-live-client` variant uses prompt-injected approved facts. Do not enable the dormant cascade/Upstash path without a separate review. Recordings and durable report outbox use the isolated PR012 bucket; `PR012 Recordings Archive` replays queued reports every 15 minutes.

Deployment activates LiveKit registration but does not change SIP/telephone routing. Before phone cutover, verify worker registration, run browser/Agent Console staging conversations, inspect factual and safety behavior, and confirm EOCR reaches `https://gabinetpodjablonia.liniavet.pl` through the private endpoint. Production routing requires separate owner approval.

Known follow-up: lock transitive Python dependencies with reviewed hashes and keep screenshot evidence outside the runtime build context where practical.
