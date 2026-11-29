# Museum Wave governance decisions after the 1 August register

Status: active governance ledger
Opened: 2026-11-29
Branch: `museum-governance-decisions-2026-11-29`, from `museum-funding-assets-policy` `a6bfc1c`

## Scope

The governance register `records/governance/decisions.json` records the Museum
Wave proposals present at its snapshot of `2026-08-01T15:01:05Z`. Three
non-accession proposals were decided after that snapshot and are not recorded
on `main`: serials `1069256`, `1282949`, and `1310268`. Serial `1282091` is
recorded by the `museum-funding-assets-policy` branch, on which this change is
built.

This change records serial `1282949` as policy `6529NM-POL-005` and
governance decision `6529NM-GOV-1282949`, and serial `1310268` as governance
decision `6529NM-GOV-1310268`. It retains the readback of serial `1069256`.
It does not accept, acquire, or accession any work, change the approved
collections register, activate a publication catalog, or post to the Wave.

## Live readback

`python scripts/acquire_wave_governance_evidence.py`, package
`museum-wave-governance-2026-11-29`, completed at `2026-11-29T12:52:58.143Z`.
Each unauthenticated `GET https://api.6529.io/api/drops/<drop>` returned HTTP
200 from the Museum Wave with one text part and `is_signed` `true`, as reported
by the API; the signatures were not verified.

| Serial | Title | `drop_type` | Created | `winning_context.decision_time` | Rating | Raters |
|---|---|---|---|---|---|---|
| `1282949` | Temporary Exclusion of 6529-Origin Collections from Museum Accession | `WINNER` | `2026-08-08T17:50:43.514Z` | `2026-08-11T09:03:09.156Z` | 89,052,682 | 18 |
| `1310268` | Proposal: Grifters by XCOPY | `WINNER` | `2026-08-18T09:25:28.772Z` | `2026-08-21T21:42:09.935Z` | 74,868,028 | 15 |
| `1069256` | Proposal: Lost Robbies | `WINNER` | `2026-06-08T17:23:19.256Z` | `2026-08-10T03:30:07.380Z` | 93,673,163 | 27 |

Each decision record takes its effective time from `decision_time`. The rating
is recorded as observed and is not the basis of the adoption finding; the live
`drop_type` is.

## Content hashes

The digest input is the UTF-8 encoding of `parts[0].content` after JSON
decoding of the API response, retained at
`evidence/waves/museum-wave-governance-2026-11-29/parts/`.

| Serial | Proposal-content SHA-256 | UTF-8 bytes |
|---|---|---|
| `1282949` | `sha256:ee25100f3d3288c7c733fc212997cc65ae336ec62a8419c377853eca81b6f9e6` | 2,509 |
| `1310268` | `sha256:5bf32284f8519ad7ce10fd20955519b7039238b7087645338557eb7da0d2b24b` | 1,964 |
| `1069256` | `sha256:681c5b65ebc313105c9c7f22b7d0240aef5086ba33b3d25fd397f5e26ea70914` | 2,905 |

The digest for serial `1069256` equals the `proposal_content_hash` the
governance register records for `6529NM-GOV-1069256`.

## Serial 1069256

The governance register records `6529NM-GOV-1069256` as `PARTICIPATORY`, with
`no_adopted_effect_at_snapshot`, and the approved collections register lists
the original Lost Robbies under `not_approved_at_snapshot`. Both observations
predate the Wave decision of `2026-08-10T03:30:07.380Z`.

A second record with decision ID `6529NM-GOV-1069256` fails `scripts/validate.py`
as a duplicate embedded decision ID. The register can record the `WINNER` status
only through a revision bound to a new source snapshot, and the 1 August
snapshot retains profile fields that the public-safe evidence rule now excludes.
The readback above is retained for that revision. The form of the revision is
unresolved.

## Collection preapprovals

`scripts/bootstrap_validate.py` accepts an approved collection only when its
decision is an adopted `WINNER` row of the governance register. Grifters by XCOPY
(`6529NM-GOV-1310268`) and the original Lost Robbies (`6529NM-GOV-1069256`) are
therefore not added to `records/collections/approved-collections.json` by this
change. Their entry requires either a register revision or a validator that
admits adopted decision records outside the register.

## Evidence retention

Each `WINNER` response carries profile objects. The package retains a
public-safe projection, the exact part text, and the raw response's SHA-256 and
size, under a raw-byte manifest. No response body is retained byte-for-byte.

## Visitor text

A language review of pull request #77 graded the visitor-facing text 3 of 10
against a pass mark of 8. The follow-up change applies its replacements to the
text #77 added:

- `6529NM-POL-005` opens on the rule and the adoption date. The record
  identifiers, drop, decision time, readback status, and adopted-text SHA-256
  move to a Record section at the foot, which also explains TDH. The title and
  every line from `## Resolution` to the end of section 6 remain the adopted
  text; their SHA-256 is still
  `ee25100f3d3288c7c733fc212997cc65ae336ec62a8419c377853eca81b6f9e6`.
- Both decision records gain a `title`, and their `authority_effect`, evidence
  labels, and evidence notes are rewritten as page text. The governance
  decision schema gains an optional `title` string for this; no existing record
  changes. `contentHash` and `payload_sha256` are recomputed.
- Record status values stay as the schemas define them. `source.status`
  `WINNER` with `decision_status` `adopted` is a validator rule, and
  `record_status` and `review_status` carry the open independent review.
- `references` holds record identifiers only, so `6529NM-POL-004` and
  `6529NM-POL-005` are not added there. `6529NM-GOV-1282949` binds the policy by
  `proposal_text_sha256`, the same digest the policy's Record section states.

## Addendum, 2026-11-29: serial 1069256 recorded

The adoption of serial `1069256` is recorded as
`records/governance/6529NM-GOV-1069256-ADOPTION.json`. The record ID differs
from the register's embedded `6529NM-GOV-1069256`, which its `decision_id`
names, so the register snapshot stays unchanged. The readback is in
`evidence/waves/museum-wave-governance-2026-11-29-august-decisions/`. The
approved collections register amendment remains open.
