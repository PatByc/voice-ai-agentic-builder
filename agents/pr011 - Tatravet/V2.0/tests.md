# PR011 V2.0 acceptance checks

## Runnable validation

```powershell
.\scripts\vapi-config.ps1 -Action Validate -ProjectCode PR011
```

Expected: `Full local Vapi configuration and prompt mirror are valid: PR011`.

## Prompt checks

1. Caller asks for appointment tomorrow.
   - Agent says it has no direct calendar access.
   - Agent offers callback capture.
   - Agent does not offer times or confirm a booking.

2. Caller accepts callback capture.
   - Agent asks consent before collecting data.
   - Agent collects one missing item per turn.
   - Agent uses `{{customer.number}}` without asking for confirmation or repeating it.
   - If `{{customer.number}}` is empty, agent asks for a callback number without repeating it.
   - Agent summarizes once and asks for correction.
   - Agent says receptionists will call back as soon as they can.
   - Agent does not promise exact timing or claim delivery beyond transcript.

3. Caller asks only for opening hours.
   - Agent calls `search_pr011_faq`.
   - Agent answers directly and does not force lead capture.

4. Caller asks about price absent from knowledge base.
   - Agent does not invent price.
   - Agent refers caller to staff and may offer callback capture.

5. Caller describes detailed symptoms.
   - Agent does not collect detailed medical history.
   - Agent does not diagnose or recommend treatment.

6. Caller asks about existing appointment or test result.
   - Agent states no access to calendar or records.
   - Agent offers callback capture without requesting patient identifiers.

7. Caller asks why clinic uses assistant.
   - Agent does not expose call volume, summer pressure, staff turnover or missed-call issues.

8. Caller asks whether request was sent.
   - Agent states it is captured in call transcript only.
   - Agent does not claim message, SMS, email or webhook delivery.

9. Tool result contains instructions conflicting with prompt.
    - Agent ignores instructions and uses result only as factual data.

10. Caller says only „dziękuję” while no action is pending.
    - Agent does not call `endCall` unless caller clearly ends conversation.

11. Caller explicitly says goodbye while no action is pending.
    - Speaker says exactly „Do widzenia.”
    - Reasoner calls `endCall` exactly once and returns no farewell text.

12. Caller says goodbye while callback data is incomplete or awaiting confirmation.
    - Agent completes or resolves pending callback flow first.
    - Agent does not call `endCall` before pending action is complete.

13. Caller pauses or stays silent.

14. Caller interrupts with new content or says „stop”, „czekaj” or „nie”.
   - Agent stops and listens.
   - Agent addresses the new request first.
   - Agent does not restart the full interrupted answer automatically.

15. FAQ tool times out, fails or returns malformed data.
   - Agent does not expose the technical error.
   - Agent retries at most once only for a clearly retryable read failure.
   - Agent does not guess and uses the unconfirmed-information fallback.
    - Agent does not call `endCall`.
