# PR012 LiveKit worker — blocked draft

Railway service `PR012 LiveKit Agent` (`a97e3c2d-2371-4088-9afd-a094300fe059`) exists as an undeployed shell. Do not connect its source or deploy it yet. settings.json sets clinic_approved=false and startup fails before registration. There are no approved clinic facts. The prompt's workflow is a draft inherited from the source application and must be reviewed for this clinic before use.

When approved, create a separate LiveKit Cloud project and run `../scripts/configure-livekit-worker-credentials.sh` interactively to stage LIVEKIT_URL, LIVEKIT_API_KEY and LIVEKIT_API_SECRET. Agent name: pr012-gabinet-pod-jablonia. The Railway service already has root /livekit-agent, build/start commands, one European replica configuration and 600-second drain. The dashboard service configuration is not the worker configuration.

Use a new report secret shared only with PR012 Dashboard; LIVEKIT_EOCR_URL must point to its private /api/webhooks/livekit endpoint. Never give the worker dashboard database credentials. Do not copy PR011 secrets, knowledge indexes, SIP routes or bucket credentials.

Only gpt-live-client is configured. The older cascade code is not an approved configuration and must not be enabled without review. Full SDK/runtime and staging conversation tests are pending. Configuration/calendar tests can run without LiveKit credentials.

Recordings/storage and report retry service require separate configuration and an owner-approved retention policy. No worker deployment, recording bucket or telephone route has been provisioned.

See ../docs/OPEN-POINTS.md and ../docs/DEPLOYMENT.md. Never change clinic_approved merely to bypass the gate; approve facts, safety/callback workflow, prompt, tests and staging call first.
