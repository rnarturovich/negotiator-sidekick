# Examples

Four full worked examples spanning the most common contract types operators
face. Each file contains an `input_summary` (the deal scenario) and the
full `output` (a structured analysis matching the schema).

Use them as:

- **Few-shot prompts** when calling the model. Pass the closest archetype.
- **Test fixtures** for the schema validator and the test suite.
- **Calibration reference** when you're not sure how aggressive a flag
  should be. Compare your draft against the closest archetype.

| File | Archetype | What it tests |
|---|---|---|
| `agency_client_sow.json` | Agency receiving $45k client SOW | Contractor-side IP, non-compete, termination, indemnity |
| `saas_vendor_agreement.json` | Buyer reviewing $48k/year SaaS MSA | Auto-renewal, price escalation, data lock-in, asymmetric liability |
| `employment_offer.json` | Senior engineer Series B offer | Option strike pricing, IP carve-out, non-compete, bonus discretion |
| `mutual_nda_bigco.json` | Founder reviewing enterprise pre-meeting NDA | Derivative-work language, asymmetric jurisdiction, marking requirements |

## What makes these examples worth keeping

Each one demonstrates a specific failure mode the skill must avoid:

- `agency_client_sow` shows what a *non-vague* red flag looks like — every
  flag has an exact dollar estimate and a counter-position the user could
  literally paste into an email.
- `saas_vendor_agreement` shows handling compound risk — the auto-renewal
  + price escalation interact, and the analysis names that interaction
  rather than treating clauses in isolation.
- `employment_offer` shows the highest-leverage single insight (option
  strike spread = $84k of intrinsic value being given up silently). The
  skill's job is to surface these one-shot wins.
- `mutual_nda_bigco` shows how to read an asymmetric document labeled
  "mutual" — the structural pattern matters more than any single clause.

If you extend the skill with new examples, the bar is: every red flag
must have a counter-position the user could paste into Gmail today.
