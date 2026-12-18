# Vapi Inbound Call — Audio Distortion Troubleshooting

**Date:** 2026-08-07
**Status:** UNRESOLVED
**Problem:** Inbound calls to +48843077006 have severe audio distortion — user's voice is heard as noise/static by Deepgram STT (confidence 0.49-0.61 vs normal 0.90+). Outbound calls work perfectly with crystal-clear audio.

## Root Cause Analysis

From Vapi call logs, the pattern is clear:

| Transport Provider | Direction | Audio Quality | Example Transcript |
|-|-|-|-|
| `vapi.sip` | Outbound | Perfect | "Tak, a ty mnie?", "Zgadza się o co chodzi?" |
| `telnyx` (Call Control) | Inbound | Broken | "Na ten", "Nie słychać", "Na to" |
| `telnyx` (Call Control) | Outbound | Broken | silence-timed-out, no user speech detected |

**Conclusion:** The issue is Telnyx's Call Control media path, NOT specific audio settings. When Vapi uses its own SBC (`vapi.sip`), audio is clean. When Telnyx Call Control handles media (`telnyx` provider), audio is distorted.

**Known community issue:** [Vapi community thread](https://vapi.ai/community/m/1422254805111275711) reports identical symptoms — "unintelligible audio" on Telnyx ↔ Vapi calls. Thread is UNRESOLVED as of Aug 2026.

---

## Infrastructure

- **Telnyx Number:** +48843077006 (ID: `3020649683920881061`)
- **Telnyx SIP Connection:** "OptimizeLabs" (FQDN, ID: `3000461665838826981`), AnchorSite: Amsterdam
- **Telnyx Voice API App:** "Vapi" (ID: `3000482393057396592`), webhook: `https://api.vapi.ai/telnyx/inbound_call`
- **Vapi BYO SIP Trunk Credential:** `a70a1db0-92cf-429d-9fe3-ec04e706966c`
- **Vapi Native Telnyx Credential:** `9cd5ab1a-a3eb-4d14-a1fc-63119f8129d8` (tied to Voice API app `3000482393057396592`)
- **Keyholder Telnyx Proxy:** `http://127.0.0.1:9100/telnyx/api/{path}` (added 2026-08-07, deployed)
- **Legacy Agora Webhook (obsolete):** `https://agora.optimizelabs.pl/api/webhooks/vapi`

**Current rule:** Do not set this legacy URL as `server`, `serverUrl`, or a phone-number webhook on new Vapi SIP numbers. For directly assigned assistants, leave the phone-number server configuration unset unless a current webhook requirement is explicitly verified.

---

## What Works

1. **Dynamic assistant selection (assistant-request):** Fully working. Agora looks up caller phone in DB, returns known-lead or unknown-caller assistant with `{{var}}` placeholders replaced inline. `variableValues` is NOT valid in assistant-request response — must replace directly.

2. **Outbound calls via `vapi.sip` provider:** Crystal clear audio, Deepgram confidence 0.90+. Uses Vapi's own SBC infrastructure.

---

## Attempts (chronological)

### Attempt 1: Disable comfort noise on SIP Connection
- **What:** In Telnyx portal, disabled `default_on_hold_comfort_noise_enabled` on OptimizeLabs SIP Connection
- **Result:** No change. Audio still distorted.

### Attempt 2: Disable noise suppression on SIP Connection
- **What:** In Telnyx portal, set `noise_suppression: "disabled"` on OptimizeLabs SIP Connection
- **Result:** No change.

### Attempt 3: Change codec settings on SIP Connection
- **What:** In Telnyx portal, changed codecs on SIP Connection inbound settings
- **Result:** No change.

### Attempt 4: Disable `backgroundDenoisingEnabled` in Vapi assistant JSON
- **What:** Changed `backgroundDenoisingEnabled: true` to `false` in both `data/vapi-inbound-assistant-known-lead.json` and `data/vapi-inbound-assistant-unknown.json`
- **Result:** No change.

### Attempt 5: Native Telnyx import in Vapi (instead of BYO SIP Trunk)
- **What:** Deleted BYO SIP phone number, imported +48843077006 as native Telnyx number in Vapi using credential `9cd5ab1a-a3eb-4d14-a1fc-63119f8129d8`. Number stayed on "Vapi" Voice API app in Telnyx.
- **Vapi Phone ID created:** `4819f945-7f90-4477-a897-c7c36360e5c7`
- **Result:** Call connected, assistant worked, but same audio distortion. Transport showed `provider: "telnyx"` (Call Control path). Confirms the issue is the Telnyx Call Control media path regardless of how the number is configured in Vapi.

### Attempt 6: BYO SIP Trunk + SIP Connection (direct SIP to Vapi)
- **What:** Created BYO SIP phone number in Vapi with credential `a70a1db0-92cf-429d-9fe3-ec04e706966c`. Moved Telnyx number to OptimizeLabs FQDN connection. FQDN: `sip.eu.vapi.ai:5060`.
- **Gateway IPs in Vapi credential:** `192.76.120.10`, `64.16.250.10` (US), `185.246.179.10`, `185.246.179.11` (wrong EU IPs!)
- **Result:** Call never reached Vapi. Call ended immediately. No call showed in Vapi logs.
- **Diagnosis:** The EU IPs were WRONG. `185.246.179.x` are not Telnyx IPs.

### Attempt 7: Add Keyholder Telnyx proxy + fix number-level settings via API
- **What:** Added generic Telnyx API proxy to Keyholder (`/telnyx/api/{path}`). Restarted Keyholder. Then via API:
  - `PATCH /phone_numbers/{id}`: Set `noise_suppression: "disabled"` (was `"both"`)
  - `PATCH /phone_numbers/{id}/voice`: Set `t38_fax_gateway_enabled: false` (was `true`), `inbound_call_recording_enabled: false` (was `true`)
  - Attempted `media_handling_mode: "proxy"` — API ignored it (stayed `"default"`)
  - Attempted `hd_voice_enabled: true` — error: "This number does not support HD Voice"
- **Result:** Settings changed successfully, but audio still distorted on next test (was still on Voice API app / Call Control path).

### Attempt 8: Move number to Vapi Voice API app + native Telnyx import (with fixed number settings)
- **What:** After fixing number-level settings (noise_suppression disabled, T.38 off, recording off), moved number to "Vapi" Voice API app, re-imported as native Telnyx number.
- **Vapi Phone ID created:** `c2181525-4548-4b4d-90c5-8e0839ca2d59`
- **Result:** Same distortion. The number-level settings didn't help because the issue is Telnyx Call Control media path, not number-level audio processing.

### Attempt 9: Fix Vapi gateway IPs with correct Telnyx EU IPs
- **What:** Researched correct Telnyx EU SIP signaling IPs from `sip.telnyx.com/voice.json`:
  - EU SIP signaling: `185.246.41.140`, `185.246.41.141`
  - EU UAC (origination): `192.76.120.72`
  - US signaling: `192.76.120.10`, `64.16.250.10`
- Updated Vapi SIP trunk credential gateways with all 5 correct IPs.
- Deleted native Telnyx phone number, created BYO SIP Trunk phone number `c8b7d965-db29-4f58-94f1-e00e0e712f74`.
- Moved Telnyx number back to OptimizeLabs FQDN connection.
- Updated Agora DB `vapi_phone_number_id`.
- **Result:** Call still never reached Vapi. Ended immediately.

### Attempt 10: Update FQDN to include Vapi credential ID subdomain
- **What:** Vapi SIP URI format is `{phoneNumber}@{credential_id}.sip.eu.vapi.ai`. Updated Telnyx FQDN from `sip.eu.vapi.ai` to `a70a1db0-92cf-429d-9fe3-ec04e706966c.sip.eu.vapi.ai`. Verified DNS resolves to same IP (`63.182.83.170`). Verified port 5060 is open.
- **Result:** Call still never reached Vapi.

### Attempt 11: Brute-force add Telnyx EU IP range to Vapi gateways
- **What:** Added 26 gateway IPs covering `185.246.41.128` through `185.246.41.150` plus US IPs and EU UAC IP, to cover the entire EU signaling range.
- **Result:** Call still never reached Vapi.

---

## Current State (as of last attempt)

- **Telnyx number:** On OptimizeLabs FQDN connection
- **FQDN:** `a70a1db0-92cf-429d-9fe3-ec04e706966c.sip.eu.vapi.ai:5060`
- **Vapi phone number:** BYO SIP Trunk `c8b7d965-db29-4f58-94f1-e00e0e712f74`
- **Vapi credential:** 26 gateway IPs from Telnyx ranges
- **Agora DB:** `vapi_phone_number_id = c8b7d965-db29-4f58-94f1-e00e0e712f74`
- **Number-level settings:** `noise_suppression: disabled`, `t38_fax_gateway_enabled: false`, `inbound_call_recording_enabled: false`
- **Assistant JSON:** `backgroundDenoisingEnabled: false`

## Diagnosis Summary

| Path | Call Delivery | Audio Quality |
|-|-|-|
| Voice API app → Telnyx Call Control → Vapi | Works | BROKEN (noise) |
| FQDN Connection → SIP to Vapi | Does NOT work (call never arrives) | N/A |
| Outbound via vapi.sip | Works | PERFECT |

### Attempt 12: Change Voice API app codecs to G711A only
- **What:** Changed Voice API app `3000482393057396592` inbound codecs from `["G711U", "G711A"]` to `["G711A"]` only — matches Polish PSTN (A-law), eliminates transcoding.
- **Result:** Call connected, assistant worked, but same audio distortion. Confirmed by SIP trace that PSTN side uses PCMA (A-law) correctly — no transcoding issue.

### Attempt 13: numberE164CheckEnabled: true on BYO SIP phone
- **What:** Created BYO SIP phone number with `numberE164CheckEnabled: true` (instead of false). Theory: Vapi might match by E.164 number + source IP without needing credential subdomain.
- **Result:** Call ended immediately. Did not reach Vapi. Same `480` issue.

### Attempt 14: Translated Number on Telnyx number
- **What:** Set `translated_number` on Telnyx number's voice settings to Vapi's `providerResourceId` without hyphens (`12ebb5424d2f4dffad389e616e21d165`). Telnyx rejects hyphens in this field. Theory: SIP INVITE user part would become the Vapi resource ID, helping Vapi match.
- **Result:** Call ended immediately. Vapi still returned `480 no configured application`. The translated number changes the user part of the SIP URI but Vapi requires the credential ID in the HOST (subdomain), not the user part.

---

## SIP Trace Findings (from Telnyx SIP Call Flow Tool)

### Trace 1: FQDN Connection → Vapi (Attempt 9, FQDN = `sip.eu.vapi.ai`)
```
INVITE sip:+48843077006@sip.eu.vapi.ai:5060 SIP/2.0
From: 185.246.41.140:5060

→ 100 Trying
→ 480 Temporarily Unavailable (X-Reason: no configured application)
```
**Finding:** SIP INVITE reaches Vapi (`63.182.83.170`), source IP `185.246.41.140` IS in gateway list. Vapi responds `480` because the credential ID is NOT in the host subdomain. Vapi requires `{phoneNumber}@{credential_id}.sip.eu.vapi.ai` format but receives `{phoneNumber}@sip.eu.vapi.ai`.

### Trace 2: FQDN with credential subdomain (Attempt 10)
FQDN set to `a70a1db0-92cf-429d-9fe3-ec04e706966c.sip.eu.vapi.ai`. **No SIP trace at all** — Telnyx's internal routing breaks with the long subdomain FQDN. Calls drop before any SIP is sent.

### Trace 3: Voice API (Programmable Voice) path — PSTN side
```
INVITE from LoVo_Hiperus_SBC (195.162.16.102) → Telnyx (185.246.41.140)
Codec offered: PCMA, G722, PCMU, GSM
Codec negotiated: PCMA/8000 (G.711 A-law)
Telnyx media server: FreeSWITCH at 185.246.41.167:16708
SDP: a=silenceSupp:off
```
**Finding:** PSTN audio arrives at Telnyx cleanly in PCMA (A-law). No transcoding. The distortion is introduced INSIDE Telnyx's Call Control when relaying audio from FreeSWITCH to Vapi's media server. This is the internal Telnyx → Vapi media leg that we can't control or see.

### Key Blocker: Telnyx ↔ Vapi SIP Routing Mismatch

| What Telnyx Can Do | What Vapi Requires |
|-|-|
| FQDN: `sip.eu.vapi.ai` (works) | Host: `{credential_id}.sip.eu.vapi.ai` |
| FQDN: `{credential_id}.sip.eu.vapi.ai` (breaks routing) | ← This is exactly what's needed |
| Translated Number: alphanumeric only, no hyphens | UUID with hyphens |

Telnyx cannot construct a SIP INVITE with the credential ID subdomain that Vapi requires. And Vapi cannot match inbound SIP without it.

---

## SOLUTION (2026-08-07) — RESOLVED

### Root Cause
Telnyx Call Control corrupts audio when mediating between PSTN and Vapi. Both inbound AND outbound calls routed through Call Control (`transport.provider: "telnyx"`) have distorted audio. Calls routed through Vapi's own SBC (`transport.provider: "vapi.sip"`) are crystal clear.

### Fix: Bypass Call Control entirely — use Vapi SIP phone numbers + FQDN connection

**Inbound fix:**
1. Created a **Vapi SIP phone number** (`provider: "vapi"`) with SIP URI `sip:+48843077006@sip.vapi.ai` — ID: `d757d256-964a-471b-964a-f2ef7fa06f4a`
2. Set Telnyx FQDN to `sip.vapi.ai` (not `sip.eu.vapi.ai` — Vapi API only accepts `sip.vapi.ai` or `sip-cluster.vapi.ai` for SIP phone numbers)
3. Moved Telnyx number from Voice API app to FQDN connection
4. Cleared `translated_number` (not needed — the called number `+48843077006` already matches the SIP URI user part)
5. Vapi matches incoming `INVITE sip:+48843077006@sip.vapi.ai` to the SIP phone number by URI — **no credential subdomain needed**

**Outbound fix:**
1. Created a **BYO phone number** for +48843077006 — ID: `530983e4-f53f-4dcc-992f-1d59d9ddb6b8`
2. Uses credential `a70a1db0-92cf-429d-9fe3-ec04e706966c` with `outboundAuthenticationPlan` (username: `patryk123456789`)
3. Added `outboundEnabled: true` to gateway IPs `192.76.120.10` and `64.16.250.10`
4. Outbound calls route through `vapi.sip` SBC → Telnyx SIP gateway (authenticated) → PSTN
5. Set `vapi_phone_number_id` in Agora DB to the BYO number for outbound use

**Why this works:**
- Inbound: PSTN → Telnyx FQDN → direct SIP to `sip.vapi.ai` → matched by SIP URI → `vapi.sip` handles media
- Outbound: Vapi SBC (`vapi.sip`) → SIP to Telnyx gateway (auth) → PSTN
- Neither direction touches Telnyx Call Control

### Key insight from Vapi docs
The previous BYO SIP Trunk approach required Vapi's credential UUID in the SIP hostname subdomain (`{credential_id}.sip.eu.vapi.ai`), which Telnyx couldn't provide. The **Vapi SIP phone number** approach (`provider: "vapi"`) matches by the full SIP URI instead — the phone number in the user part + `sip.vapi.ai` domain. No credential subdomain needed.

### Final Configuration

| Component | Value |
|-----------|-------|
| **Telnyx number** | +48843077006 on FQDN connection "OptimizeLabs" |
| **Telnyx FQDN** | `sip.vapi.ai:5060` (ID: `3000494667528668315`) |
| **Vapi SIP phone (inbound)** | `d757d256-964a-471b-964a-f2ef7fa06f4a`, URI: `sip:+48843077006@sip.vapi.ai` |
| **Vapi BYO phone (outbound)** | `530983e4-f53f-4dcc-992f-1d59d9ddb6b8`, credential: `a70a1db0-92cf-429d-9fe3-ec04e706966c` |
| **Agora DB `vapi_phone_number_id`** | `530983e4-f53f-4dcc-992f-1d59d9ddb6b8` (BYO, for outbound) |
| **Native Telnyx import** | `1210fd18-038b-452e-9892-694aba7f14bd` (kept as fallback, NOT used for calls) |
| **Number settings** | `noise_suppression: disabled`, `t38_fax_gateway_enabled: false`, `translated_number: ""` |

### Vapi phone numbers summary
| ID | Provider | Number | Purpose |
|----|----------|--------|---------|
| `d757d256-964a-471b-964a-f2ef7fa06f4a` | `vapi` (SIP) | +48843077006 | Inbound — matched by SIP URI |
| `530983e4-f53f-4dcc-992f-1d59d9ddb6b8` | `byo-phone-number` | +48843077006 | Outbound — uses vapi.sip SBC |
| `1210fd18-038b-452e-9892-694aba7f14bd` | `telnyx` (native) | +48843077006 | Legacy fallback — NOT used |
| `37e462da-4eb6-4264-9d10-423d908108cf` | `byo-phone-number` | +48618347083 | Number 1 — outbound only |
