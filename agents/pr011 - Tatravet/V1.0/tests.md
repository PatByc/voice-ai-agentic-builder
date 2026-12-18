# pr011 static assistant checks

- `prompt.md` must match both prompts and the first message in `vapi.config.json`.
- The configuration has no webhook, `clinic_action`, server messages or provider secret.
- `# Input data` contains the prompt-only Calendar and FAQ.
- Calendar date uses Vapi’s timezone-aware `now` variable and no fixed calendar date.
- A maximum of one fictional booking is remembered only for the current call.
