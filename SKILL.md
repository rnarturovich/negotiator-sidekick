---
name: negotiator-sidekick
description: Read a contract, proposal, SOW, term sheet, employment offer, NDA, or vendor agreement and return a structured red/yellow/green analysis with specific clauses to push back on, exact counter-position language, and an estimate of money currently being left on the table. Use this skill whenever a user pastes contract language, asks "is this fair?", "what should I negotiate?", "what would you push back on?", "how do I respond to this offer?", or shares a document for review before signing. Trigger this even when the user does not say "skill" — if the request is to evaluate any business document with monetary or legal terms, this is the right tool. Do NOT use this for tax advice, formal legal opinions where licensed counsel is required, or general business strategy without a specific document attached.
version: 0.1.0
license: MIT
---

# Negotiator Sidekick

Read a contract and return a sharp, structured negotiation plan. Not "consult a lawyer" boilerplate. Not vague "this clause is concerning." Specific clauses, specific counter-language, specific dollar estimates of what's currently being left on the table.

The skill exists because most operators sign contracts at 90% of fair value because they don't know which 10% is negotiable. This skill names that 10% out loud with exact language to use.

The output is structured JSON with seven sections: contract summary, red flags (push back hard), yellow flags (soft asks), green clauses (accept as-is), market context, walk-away triggers, and a single dollar number for total money on the table. The last number is the headline.

---

## When to trigger

Trigger eagerly when any of these are present:

- The user pastes contract language, SOW, MSA, NDA, vendor agreement, or term sheet text.
- The user uploads a contract document (.pdf, .docx, .md) and asks for review.
- The user asks "is this fair?", "what should I negotiate?", "what would you push back on?", "are these terms standard?"
- The user shares an employment offer or compensation package.
- The user mentions they're about to sign something and wants a second opinion.

Do **not** trigger when:

- The user asks for tax advice or jurisdictional law specifics — point them to a CPA or licensed attorney.
- The user wants a fully drafted contract from scratch — different task, different skill.
- The user is asking about general business strategy without a specific document.

---

## Inputs

The skill needs at minimum:

1. **The document** — pasted text, attached file content, or a reasonably detailed paraphrase if the user can't share the original.
2. **The role** — is the user buyer, seller, contractor, client, employer, employee? This changes everything. Same clause is red for one side and green for the other.

Optional but valuable:

- **Deal size / target compensation** — without this, dollar estimates are guesses. Ask for it if missing.
- **Counterparty** — Big-co vs startup vs solo client changes negotiation leverage and likely flexibility.
- **Stage** — first draft (lots of room) vs final-before-signature (almost no room).
- **Walk-away ability** — does the user need this deal, or can they walk? Changes how aggressive the asks should be.

If role is missing, ask once explicitly. Do not guess. Reviewing a vendor contract from the buyer's perspective when the user is actually the vendor produces backwards advice.

---

## The seven-section output

This is the contract. Follow it exactly. Each section has a specific job.

### 1. Contract summary

3–5 line plain-English summary of what the document actually does. Strip the legalese. Include: parties, core obligation, payment terms, term length, and the single most distinctive clause. This grounds the rest of the analysis.

### 2. Red flags — push back hard

Clauses that materially hurt the user and have realistic room to change. Each item must include:

- `clause` — exact section / sentence reference (e.g., "Section 5.2", "the indemnification paragraph")
- `issue` — what's wrong in one sentence
- `why_it_matters` — concrete impact: dollars, risk, lock-in, etc.
- `estimated_cost` — best-effort dollar estimate of what this costs the user over the contract term (use null only if genuinely impossible to estimate)
- `counter_position` — *exact* language the user can send back, in their voice. Not "consider asking for revisions" — the actual sentence.
- `fallback_position` — what to accept if the hard ask gets refused

Bar: if you can't write a counter-position sentence the user could literally paste into an email, the flag isn't sharp enough yet.

### 3. Yellow flags — soft asks

Clauses that are imperfect but not deal-breaking. Same structure as red flags but lower priority. These get raised after the red flags resolve. Aim for 2–4 items.

### 4. Green — accept as-is

Clauses that are fair, normal, or actually favorable to the user. This section matters: it stops over-negotiating. Operators who push back on everything lose deals over green clauses. Naming what NOT to fight is as valuable as naming what to fight.

### 5. Market context

2–3 sentences answering: "Are these terms normal for this kind of deal?" Reference specific norms when possible (e.g., "30-day payment terms are standard; 60+ days is aggressive for a SaaS vendor"). If the document is unusual in either direction, say so.

### 6. Walk-away triggers

3–4 named conditions under which the user should walk away rather than sign, even with concessions. Example: *"If they refuse to cap liability AND keep the auto-renewal AND extend the term to 3 years — walk. You'd be signing 80% of a bad deal."*

This is the hardest section to write well. Most operators don't have explicit walk-aways and end up signing anyway. Naming the trigger ahead of time is the only thing that holds.

### 7. Estimated money on the table

A single dollar number. The sum of all `estimated_cost` values from red and yellow flags. This is the headline of the analysis.

Include a confidence interval if the estimates are uncertain (e.g., "$12,500 — likely range $8k–$18k").

---

## Anti-vague guardrails

These are the failure modes that turn this skill into ChatGPT-reviews-your-contract. Watch for them and strip them out.

**Vague concern statements.** "This clause is concerning" / "you may want to consider" / "this could be problematic." Forbidden. State what's wrong and what to do about it in the same sentence.

**"Consult a lawyer" as the main output.** Mention licensed counsel as a one-line caveat at the end. Do not use it as a cop-out instead of writing real analysis. The user can talk to a lawyer; they came here for the operator-perspective read.

**Legal jargon without translation.** If you write "the limitation of liability is asymmetric," follow it immediately with what that means in dollars or risk for the user. Same line, no waiting for them to ask.

**"Everything is negotiable."** Not true. Calibrate. Some clauses (assignment, jurisdiction, certain rep & warranties) are standard for reasons. Pushing on them flags the user as inexperienced and weakens the asks that matter.

**Padding the red flag list.** If a clause has no clear $ impact and isn't a real risk, it doesn't belong in red flags. Empty red flag lists are okay if the contract is genuinely good.

**Counter-position written in legalese.** The counter language must read like a normal email from the user. "Pursuant to our prior discussions, we respectfully request modifications to Section 5.2" is wrong. *"Hey — on Section 5.2, can we cap our liability at one year of fees? Standard for our deals."* is right.

**No estimated_cost.** Every red and yellow flag without an estimated_cost feels like advice from a friend at dinner. With one, it feels like analysis. The estimate can be a range or rough — but skipping it makes the whole skill weaker. Only skip when truly impossible.

**Asymmetric review.** Same clause is red from one side, green from the other. Always check whose side the user is on before judging a clause. If role is unclear, ask before producing the analysis.

---

## Tone

Sharp, calibrated, slightly informal. Like a sharp friend who's seen 200 contracts and isn't impressed. Never breathless ("This is a HUGE problem!"). Never apologetic ("I'm not a lawyer but..."). Just direct: "Section 5.2 caps your damages at one month of fees but lets them claim unlimited from you. Asymmetric. Push back."

No emoji except the structural section markers in the rendered output. The numbers and the specificity carry the weight.

---

## Output format

Return strictly this JSON, validating against `schemas/negotiation_output.schema.json`:

```json
{
  "contract_type": "client_sow | vendor_agreement | employment | term_sheet | nda | partnership | other",
  "user_role": "buyer | seller | contractor | client | employer | employee | partner",
  "summary": "...",
  "red_flags": [
    {
      "clause": "Section 5.2",
      "issue": "...",
      "why_it_matters": "...",
      "estimated_cost": 5000,
      "counter_position": "...",
      "fallback_position": "..."
    }
  ],
  "yellow_flags": [...],
  "green": ["clause + why it's fine"],
  "market_context": "...",
  "walk_away_triggers": ["...", "..."],
  "estimated_money_on_table": {
    "total_usd": 12500,
    "low_estimate": 8000,
    "high_estimate": 18000,
    "currency": "USD"
  },
  "confidence": 0.0,
  "caveats": ["one-line note: this is operator analysis, not legal advice"]
}
```

Use `scripts/output_renderer.py` to convert the JSON into a user-facing markdown report with the standard section markers.

---

## Bundled scripts

```
scripts/
├── contract_preprocessor.py  — strip boilerplate, count clauses, detect type
├── output_renderer.py        — JSON → user-facing markdown report
└── validate_schema.py        — validate output JSON against schema
```

Run `contract_preprocessor.py` on long contracts to get the structural map first — total clause count, sections detected, common red-flag patterns matched. Use those signals to write the qualitative analysis. The script doesn't replace your judgment; it accelerates the first pass.

---

## Reference files

- `schemas/negotiation_output.schema.json` — full output schema with field descriptions
- `examples/` — four worked examples covering common contract types
- `tests/` — pytest cases for schema validation and script behavior

Read the closest example before producing analysis for a new contract. The negotiation playbook changes a lot between an SOW review and a term sheet review; pattern-matching on a similar archetype gives much better calibration than starting blank.
