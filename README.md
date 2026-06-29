# Negotiator Sidekick

> A Claude / Agent skill that reads any contract — SOW, vendor agreement, employment offer, NDA, term sheet — and returns a structured red/yellow/green analysis with exact counter-position language and a dollar number for the money currently being left on the table.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-29%20passing-brightgreen)](tests/)
[![Skill format](https://img.shields.io/badge/format-Anthropic%20Skill-blue)](SKILL.md)

Created by **[Rafael Nikogosian](https://www.instagram.com/rafael.founder)** · Founder of **[Wronce.com](https://wronce.com/)** · **[@rafael.founder](https://www.instagram.com/rafael.founder)**

Built for **founders, freelancers, agency owners, and operators** who sign contracts at 90% of fair value because they don't know which 10% is negotiable. This skill names that 10% out loud — with exact language to push back and a dollar number you can hold in your head.

---

## What it does

```
you  ───▶ paste a contract (SOW, MSA, NDA, offer, term sheet)
                       │
                       ▼
       ╔══════════════════════════╗
       ║  Mechanical pre-analysis ║   ← clause map, type detection,
       ║  (deterministic script)  ║     common-clause pattern matches
       ╚══════════════╤═══════════╝
                      │
                      ▼
       ╔══════════════════════════╗
       ║  Structured analysis     ║   ← red/yellow/green flags,
       ║  (model + skill prompt)  ║     counter-positions, $ estimates
       ╚══════════════╤═══════════╝
                      │
                      ▼
       ┌──────────────────────────┐
       │  💰 Money on the table   │
       │  📄 Summary              │
       │  🚩 Red flags (push hard)│
       │  🟡 Yellow flags         │
       │  ✅ Green (accept)       │
       │  📊 Market context       │
       │  🚪 Walk-away triggers   │
       └──────────────────────────┘
```

Three things that distinguish it from a generic "review my contract" prompt:

1. **A dollar number, not a vague warning** — every red and yellow flag carries an `estimated_cost` field. They sum into a single headline number: *Money currently on the table: $70,000.*
2. **Paste-ready counter-positions** — for every flag, the exact sentence the user could send back to the counterparty, written in plain language. Not "consider revisions to Section 5.2" — the actual sentence.
3. **Walk-away triggers** — named conditions under which to walk away rather than sign. Most operators don't have explicit walk-aways and sign anyway. This forces them upfront.

---

## Quick example

**Input** (agency reviewing a $45k client SOW):

> Section 11 — Non-Compete: *"Contractor shall not provide services to any company in adjacent industries to Client for a period of twenty-four (24) months following termination of this Agreement."*

**Generic AI output:**

> *"This non-compete clause is quite broad. You may want to consider asking for clarification on what constitutes 'adjacent industries' or negotiating a shorter time period."*

**Negotiator Sidekick output:**

> 🚩 **Section 11 — Non-Compete — $25,000**
>
> **Issue:** 24-month non-compete prohibiting work with any company in 'adjacent industries' to the client.
>
> **Why it matters:** 'Adjacent industries' is undefined and could be interpreted broadly. For a $45k engagement, this could remove 30-50% of your sales pipeline for 2 years. If your typical client is in B2B SaaS and they're a B2B SaaS company, you've just locked out your entire core market.
>
> **Counter-position (paste-ready):**
> > "Section 11 is too broad for a $45k engagement. Can we either (a) remove the non-compete entirely — it's not standard for agency work at this contract size, or (b) limit it to direct competitors you name in writing, with a 6-month term? 24 months across 'adjacent industries' would functionally end my business."
>
> **Fallback:** 12 months, limited to 3-5 specifically named direct competitors, with $5k/month buyout clause.

Same clause. One reads like a Wikipedia summary. The other reads like a sharp friend who's seen 200 contracts.

---

## Why this exists

Most operators sign contracts at 90% of fair value for two reasons:

1. They don't know which clauses are actually negotiable and which are standard.
2. Even when they notice a problem, they don't have the exact language to push back without sounding aggressive or unsophisticated.

This skill solves both. The market context section calibrates what's actually norm vs. aggressive. The counter-position field gives copy-paste language that reads like a normal email, not a redline.

---

## Output is structured JSON

Every output validates against a schema, so you can:

- Pipe it into your contract management system (Ironclad, PandaDoc, DocuSign workflow).
- Run it in CI on incoming contracts and auto-flag anything with money_on_table > $X.
- Chain it into other agents (a "counter-offer drafter" that uses the red flags as input).

```json
{
  "contract_type": "client_sow",
  "user_role": "contractor",
  "summary": "...",
  "red_flags": [
    {
      "clause": "Section 5.2",
      "issue": "...",
      "why_it_matters": "...",
      "estimated_cost": 25000,
      "counter_position": "Hey — on Section 5.2, can we...",
      "fallback_position": "If they refuse, accept..."
    }
  ],
  "yellow_flags": [...],
  "green": [...],
  "market_context": "...",
  "walk_away_triggers": [...],
  "estimated_money_on_table": {
    "total_usd": 70000,
    "low_estimate": 45000,
    "high_estimate": 100000,
    "currency": "USD"
  },
  "confidence": 0.87,
  "caveats": ["operator-perspective analysis, not legal advice"]
}
```

Schemas in [`schemas/`](schemas/). The `output_renderer.py` script converts the JSON to the user-facing markdown report shown above.

---

## Install

**Anthropic's Claude Code / Agent SDK / Cowork:**

```bash
git clone https://github.com/rnarturovich/negotiator-sidekick.git \
  ~/.claude/skills/negotiator-sidekick
```

Then restart your client. The skill auto-triggers on prompts like *"can you review this contract?"*, *"is this offer fair?"*, *"what should I negotiate?"*, or pasted contract language.

**Manual / programmatic use:**

```bash
cd negotiator-sidekick
python scripts/contract_preprocessor.py --input contract.txt > stats.json
# Feed stats.json + raw contract into your model of choice
python scripts/validate_schema.py --input model_output.json
python scripts/output_renderer.py --input model_output.json
```

---

## Files

```
negotiator-sidekick/
├── SKILL.md                       # the core — what the model reads
├── schemas/                       # JSON schema for output
├── scripts/
│   ├── contract_preprocessor.py   # type detection + pattern matching
│   ├── output_renderer.py         # JSON → user-facing markdown
│   └── validate_schema.py         # validates outputs against schema
├── examples/                      # 4 worked examples (client SOW, vendor MSA, employment, NDA)
├── tests/                         # 29 pytest cases — all green
├── LICENSE                        # MIT
└── README.md                      # this file
```

---

## Worked archetypes

Four full examples covering the most common contract types operators face:

| File | Archetype | Money on table |
|---|---|---|
| `agency_client_sow.json` | Agency receiving $45k client SOW | $70,000 |
| `saas_vendor_agreement.json` | Buyer reviewing $48k/yr SaaS MSA | $73,500 |
| `employment_offer.json` | Senior engineer Series B offer | $186,000 |
| `mutual_nda_bigco.json` | Founder reviewing enterprise NDA | $126,000 |

The dollar numbers are not vibes — they sum from specific clause-level cost estimates. Read [`examples/`](examples/) for the full breakdowns.

---

## Anti-vague guardrails

The skill ships with explicit guardrails for failure modes that turn "contract review" into "ChatGPT word salad." The model is instructed to strip:

- Vague concern statements ("this clause is concerning", "you may want to consider")
- "Consult a lawyer" as the main output (it's a one-line caveat at the end, not the answer)
- Legal jargon without translation
- "Everything is negotiable" (it's not — calibrate)
- Padding the red flag list with items that have no real $ impact
- Counter-positions written in legalese (must read like a normal email)

The full list lives in [`SKILL.md`](SKILL.md#anti-vague-guardrails).

---

## Run the tests

```bash
pip install pytest
pytest tests/ -v
```

All 29 tests pass. They cover contract-type detection, dollar-amount extraction, red-flag pattern matching, schema validation, and the JSON-to-markdown renderer.

---

## Roadmap

- [ ] PDF/DOCX input support (auto-extract text)
- [ ] Multi-language support (Spanish, Portuguese, Russian)
- [ ] Industry-specific clause libraries (SaaS, agency, construction, healthcare)
- [ ] Counter-offer drafter — takes red flags + walk-aways and generates a clean counter-proposal email
- [ ] Track-changes export — outputs a Word redline matching the counter-positions

PRs welcome.

---

## Ethics

This skill helps operators negotiate from a stronger position. That's it. Don't use it to draft bad-faith contracts, exploit counterparties, or push through terms you know are predatory. The skill is calibrated for fair negotiation, not extraction.

If you're reviewing a contract where someone is being coerced or pressured into signing — that's a legal/ethical issue this skill cannot solve. Refer them to actual counsel.

For real legal opinions on enforceability, jurisdictional issues, or complex clauses, this skill is not a substitute for a licensed attorney. It's operator-perspective analysis, intentionally — that's the niche it fills.

---

## License

MIT © **[Rafael Nikogosian](https://www.instagram.com/rafael.founder)** — build whatever you want with it.

---

<div align="center">

### Built by [Rafael Nikogosian](https://www.instagram.com/rafael.founder)

**Founder & Developer** · **[Wronce.com](https://wronce.com/)**

Web Studio & Digital Agency · Los Angeles, CA
AI Automation · SaaS Development · SEO · Web Development

<br />

[![Website](https://img.shields.io/badge/🌐_Website-Wronce.com-1f6feb?style=for-the-badge&labelColor=24292e)](https://wronce.com/)
[![Wronce.com](https://img.shields.io/badge/WRONCE.COM-000000?style=for-the-badge&logoColor=white)](https://wronce.com/)
[![Instagram](https://img.shields.io/badge/📷_Instagram-@rafael.founder-E4405F?style=for-the-badge&labelColor=24292e)](https://www.instagram.com/rafael.founder)
[![GitHub](https://img.shields.io/badge/💻_GitHub-rnarturovich-181717?style=for-the-badge&labelColor=24292e)](https://github.com/rnarturovich)

<br />

*If this skill ever made you push back on a clause you'd have signed —
drop a ⭐. That's how the next operator finds it before they leave
another $25k on the table.*

</div>
