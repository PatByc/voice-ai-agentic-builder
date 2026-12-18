# Source

DPR012 dummy demo starts from PR011 V5 LiveKit runtime.

- Local source: `agents/pr011 - Tatravet/V5.0 Livekit`
- Upstream repository: https://github.com/PatByc/PR011-Tatravet
- Upstream commit: `ef2e2fc31e7559e29d57e1eb31ec8432e48e3c14`
- Demo project: `DPR012`

Intentional first changes:

- removed Upstash vector lookup and related tests/environment variables;
- removed cascade RAG variant;
- removed delegated GPT Responses backend (`gpt-5.4-mini`);
- retained one direct `openai/gpt-live-1` voice pipeline;
- replaced Tatravet facts with `knowledge.md`, a generic scraped-website scaffold;
- preserved PR011 V4 knowledge shape: `#` subject, `##` natural-language question, answer body;
- injects `knowledge.md` into `<approved_website_facts>` before session startup;
- set GPT-Live delegation to `client`, with local fallback guidance only if model delegates unexpectedly.

This is first demo-agent workspace, not a separate LiveKit Cloud deployment. `shared-demo-agent` is provisional shared dispatch name.
