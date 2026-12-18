# PRX02 calendar-tool rebuild evaluation

Date: 2026-10-17

## Change

Replace ambiguous `requestedTime` calendar input and inferred availability with:

- `checkCalendar-Make(requestedDate)` using Cal.com's Slots API;
- `bookCalendar-Make(selectedStart, name, email)` using an exact returned slot;
- fixed `Europe/Warsaw` handling inside Make;
- deterministic structured availability and booking results.

## Assumptions and verification

| Assumption | Verification | Result |
|---|---|---|
| All PRX02 meeting times are interpreted for Poland | Product-owner direction: caller timezone input is unnecessary | Accepted; fixed `Europe/Warsaw` |
| Availability should come from bookable slots, not inferred gaps between bookings | Cal.com Slots API reference states slots account for schedule, bookings, busy times, buffers, minimum notice, and booking limits | Verified |
| Booking must use the exact slot returned by availability | Cal.com booking documentation requires a UTC/ISO start; slot response provides an exact ISO start | Verified |
| Current Slots API query uses `start` and `end` | Live API rejected `startTime`/`endTime` and explicitly required `start`/`end`; the corrected request returned HTTP 200 | Verified against live endpoint |
| Timezone/DST should not be calculated by the voice model | Live Slots responses returned `+02:00` before the 2026 DST transition and `+01:00` afterward | Verified |
| Weekend availability should not be hardcoded | Live data returned slots on some weekends and none on others | Verified; Cal.com remains authoritative |

## Primary references

- Cal.com API v2 booking reference: https://cal.com/docs/api-reference/v2/bookings/create-a-booking
- Cal.com maintained API skill, slots and availability: https://github.com/calcom/cal.diy/blob/main/agents/skills/calcom-api/references/slots-availability.md

## Live provider measurement

Twenty read-only requests were made against the real Cal.com Slots endpoint for event type `3073479`, covering 2026-10-19 through 2026-11-07.

- HTTP/API success: 20/20
- Dates with slots: 8/20
- Dates without slots: 12/20
- Typical available date: 16 half-hour slots
- Weekend behavior: mixed; some weekends had slots and others did not
- DST behavior: `+02:00` through 2026-10-24 and `+01:00` from 2026-10-25
- No booking or other write operation was performed by this suite

This measurement caught two consequential differences from the initial proposal:

1. The live endpoint requires `start` and `end`, not `startTime` and `endTime`.
2. The live response places date keys directly under `data`, not under `data.slots`.

Both mappings were corrected before final verification.

## End-to-end Make measurement

Twelve read-only requests were sent through the production Make webhook using the Vapi tool-call payload shape.

| Date | Slots | First | Last |
|---|---:|---|---|
| 2026-10-19 | 16 | 09:00 +02:00 | 16:30 +02:00 |
| 2026-10-20 | 0 | — | — |
| 2026-10-22 | 16 | 09:00 +02:00 | 16:30 +02:00 |
| 2026-10-24 | 16 | 09:00 +02:00 | 16:30 +02:00 |
| 2026-10-25 | 16 | 09:00 +01:00 | 16:30 +01:00 |
| 2026-10-26 | 0 | — | — |
| 2026-10-29 | 0 | — | — |
| 2026-10-31 | 0 | — | — |
| 2026-11-01 | 0 | — | — |
| 2026-11-03 | 16 | 09:00 +01:00 | 16:30 +01:00 |
| 2026-11-04 | 16 | 09:00 +01:00 | 16:30 +01:00 |
| 2026-11-07 | 0 | — | — |

Results:

- HTTP success: 12/12
- Correct tool-call correlation ID: 12/12
- Structured `availability_result`: 12/12
- Empty availability represented as an empty `slotsByDate`: 6/12
- Exact ISO slot starts preserved: 6/12 dates with availability

## Booking-path verification

A deliberately invalid `selectedStart` was sent through the booking route.

- HTTP response: 200
- Tool result: `status: failed`
- Calendar booking created: no

A successful booking was intentionally not tested because it would create a real external appointment. It still requires controlled UAT with a disposable slot and immediate manual verification in Cal.com.

## Security observations

- The hardcoded Cal.com Authorization header was removed from both HTTP modules.
- The Make API-key connection remains configured on the modules.
- The previously exposed Cal.com API key should still be rotated because removing it from the blueprint does not invalidate the old credential.
- Rollback exports containing credentials are stored only under `C:\Users\aiagent\AppData\Local\Temp\voice-agent-backups`, outside the repository.

## Event-type configuration centralization

The Cal.com event type is now defined once in Make:

```text
eventTypeId = 3073479
```

Both availability and booking reference this variable. The blueprint contains one literal occurrence of the ID, the scenario remains active and valid, and post-change checks returned 16 slots for an available date and zero slots for an unavailable date.

Runtime caller and booking data remain separate from static workflow configuration.

## SMS-only booking integration

After enabling phone-based booking and an SMS workflow on the Cal.com event type, the integration was updated to:

- read the caller number from Vapi's documented `message.customer.number` field;
- send `attendee.phoneNumber`, `timeZone: Europe/Warsaw`, and `language: pl` to Cal.com;
- remove email from the Make mapping and Vapi booking tool;
- use booking API version `2026-02-25`;
- require explicit consent to both booking and SMS confirmation in the live speaker/reasoner prompts;
- replace `prospectEmail` with `prospectPhone` in the attached Structured Output.

Post-change verification:

- Make scenario active and valid;
- availability returned 16 slots through the webhook;
- an intentionally invalid phone-based booking returned structured `status: failed` without creating an appointment or sending SMS;
- live Vapi tool uses the SMS-only booking fields configured for that test revision;
- all three Vapi tools remain attached;
- live prompts and Structured Output match the SMS-only flow.

## Test-call phone variable and duplicate-booking fix

A live web-call test supplied `assistantOverrides.variableValues.phoneNumber`, while Make read only `message.customer.number`. Because web calls have no caller ID, Cal.com received an empty phone number. The same call also revealed that the reasoner automatically retried a failed booking (`book → check → book`) and that the speaker requested consent before collecting the full name. A later partial Vapi tool update also removed the booking tool's server URL, causing Vapi to fail before contacting Make.

Fixes:

- restored and verified the `bookCalendar-Make` server URL;
- Make resolves SMS destination with `ifempty(message.artifact.variableValues.phoneNumber; message.customer.number)`;
- test calls can provide `variableValues.phoneNumber`, while telephone calls fall back to verified caller ID;
- the booking tool now structurally requires `firstName`, `lastName`, and `selectedStart`;
- Make combines the two confirmed name fields for Cal.com;
- the speaker asks once for “imię i nazwisko” before readback and consent;
- one explicit consent authorizes exactly one booking call;
- after any booking result, the reasoner may not make another calendar call in the same delegation;
- failed booking is reported immediately, and a new check or booking requires a later explicit caller request.

Verification:

- booking tool server URL is present;
- live tool schema requires both `firstName` and `lastName`;
- synthetic booking with artifact `phoneNumber` and separate name fields reached Make without mapping errors;
- synthetic booking with caller-ID fallback reached Make without mapping errors;
- deliberately invalid starts returned structured `failed` without creating bookings or sending SMS;
- hosted assistant advanced to `v19` and contains the full-name and no-automatic-retry rules.

## Phone-based Cal.com Link reference

Cal.com's newer Links editor exposed a phone-based public booking link rather than a numeric event-type editor URL:

```text
https://cal.com/patryk-byczynski-qnkisi/phonecontakt-optimizelabs
```

Make now identifies this booking configuration with the supported API pair:

- `username = patryk-byczynski-qnkisi`
- `eventTypeSlug = phonecontakt-optimizelabs`

The old numeric `eventTypeId = 3073479` was removed from both availability and booking requests.

Verification:

- direct read-only Slots API: HTTP 200 and 26 slots for 2026-10-18;
- Make availability webhook: HTTP 200, same 26 slots, 08:00–20:30 Europe/Warsaw;
- safe past-date booking reached this phone-based configuration and was rejected only because it was in the past, with no email-required error;
- Vapi injects the test-call `phoneNumber` into the booking tool through a server-side Static Body Field;
- the phone link's required `name` and `attendeePhoneNumber` booking-field responses are mirrored alongside the canonical attendee object;
- a direct safe past-date request with those responses passed field validation and reached only the expected “meeting in the past” rejection;
- Make scenario remains active and valid.

## Verdict

Availability path: **verified against live data and safe to use**.

Booking failure path and phone-variable mapping: **verified**.

Successful booking and SMS delivery: **requires one controlled UAT booking before relying on it for production calls**.
