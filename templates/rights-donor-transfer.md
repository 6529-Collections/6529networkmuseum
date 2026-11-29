# Rights, donor, and transfer record

Status: documentation-only draft template. This form records rights and transfer evidence; it is not a governed record, current CI-validated schema, legal advice, a tax opinion, an appraisal, or a promise of deductibility or value.

## Record envelope

- Record ID: `6529NM.<lot-or-object-id>-RIGHTS01`
- Record-control block: `[instantiate exactly from record-control.md]`
- Lot/object IDs covered: `[...]`
- Acquisition method/pathway: `[...]`
- Instrument version/date: `[...]`
- Public credit line: `[...]`
- Restricted annex reference: `[...]`
- Prepared / reviewed / effective: `[...]`

## Separate acceptance and acquisition events

Do not collapse donor receipt, institutional acceptance, acquisition, legal title passage, custody receipt, or formal accession into one transfer label.

- Offer/receipt record and date: `[...]`
- Institutional acceptance status: `[not_started | pending | accepted | rejected | conditional | not_applicable]`
- Institutional acceptance date: `[...]`
- Acceptance authority and decision evidence: `[...]`
- Acquisition date/method/evidence: `[...]`
- Legal title-passage date/evidence: `[...]`
- Custody-receipt date/type/evidence: `[...]`
- Formal accession date/authority/evidence: `[...]`

## Donor/transferor and authority

- Public donor/transferor name or credit: `[...]`
- Private identity reference (restricted only): `[...]`
- Role and authority basis: `[owner | authorized agent | artist | executor | institution | other]`
- Authority evidence reference/hash: `[...]`
- Representations/warranties received: `[...]`
- Exceptions or qualifications: `[...]`
- Conflict-of-interest/curatorial-independence review: `[...]`

## Transfer and title binding

| Object ID | Asset/token | Instrument URI/hash | Custodian ref | Tx/receipt | From | To | Block/time | Title result | Reviewer |
|---|---|---|---|---|---|---|---|---|---|
| `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` | `[verified/pending/disputed/not_applicable]` | `[...]` |

The `to` address must be the designated Museum custody address for the binding to evidence a Museum receipt. A transfer to a Museum-associated wallet is not, alone, an accession.

For a `non_token_digital_object` or `hybrid` object, use the off-chain event path in [`provenance-chain-history.md`](provenance-chain-history.md) for the executed instrument, object receipt, legal title passage, and custody receipt. The absence of a blockchain transaction is not evidence that those off-chain events did not occur, and an on-chain transfer is not a substitute for the off-chain instrument.

## Rights matrix

Record the status, basis, scope, territory, term, conditions, and evidence for every material use. `unknown` is a valid recorded outcome. The Museum's display of a work it holds, on its own site and in its own records, is not a row in this matrix: every held work is displayed ([rights map](../RIGHTS.md#display-of-the-collection)).

| Use class | Status | Basis/license/consent | Scope/territory/term | Conditions/credit | Evidence ref/hash | Reviewer |
|---|---|---|---|---|---|---|
| Loan or exhibition by another venue | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Print or third-party publication | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Reproduction or download by others | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Print/merchandising | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Derivative/adaptation | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Preservation/backup | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Migration/emulation/format conversion | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| AI training/mining | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |
| Accessibility materials | `[granted/not_granted/conditional/unknown/not_applicable]` | `[...]` | `[...]` | `[...]` | `[...]` | `[...]` |

Keep copyright, moral rights, trademark, token ownership, contractual rights, and licenses as separate claims. Do not use CC0 or another label as a shorthand for rights not actually established for the relevant use.

## Conditions and restrictions

- Artist display instructions (orientation, aspect, sound, timing, placement): `[...]`
- Required artist/collector/donor credit: `[...]`
- Embargo, privacy, consent, or sensitive-content restrictions: `[...]`
- Naming, promotion, resale, market, valuation, or related-acquisition conditions: `[...]`
- Technical hosting or service obligations: `[...]`
- Curatorial-independence decision: `[acceptable/rejected/needs escalation]`
- Restriction review date/owner: `[...]`

## Donor communication and acceptance boundaries

- Terms supplied to donor/transferor: `[...]`
- Donor acknowledgment of terms: `[...]`
- Tax/valuation disclaimer delivered: `[yes/no/not_applicable]`
- Acceptance or rejection conditions: `[...]`
- Unsolicited/unsupported assets separated from accepted objects: `[yes/no/not_applicable]`

## Attestation

- Constructor: `[...]`
- Registrar/title reviewer: `[...]`
- Rights reviewer: `[...]`
- Independent reviewer: `[...]`
- Effective date/version/signature hash: `[...]`
