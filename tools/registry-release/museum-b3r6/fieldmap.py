"""Writes release3-field-map.md (shared notes folder) from the current build: the field map and one example
payload per kind and step, taken byte for byte from build/payloads (ext abridged where it only carries the
Museum's own source fields)."""
import json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
BUILD = HERE / "build"
# the shared notes folder (README: MUSEUM_NOTES_DIR); default: notes/ beside this folder
OUT = pathlib.Path(os.environ.get("MUSEUM_NOTES_DIR", str(HERE.parent / "notes"))) / "release3-field-map.md"
meta = json.loads((BUILD / "records.json").read_text(encoding="utf8"))
rows = {r["local_id"]: r for r in meta["records"]}


def ex(lid, keep_ext=False):
    r = rows.get(lid)
    if not r:
        return f"_(no record {lid} in this build)_\n"
    p = json.loads((BUILD / r["payload"]).read_text(encoding="utf8"))
    res = p.get("body", {}).get("result", {})
    for key in ("second_review_pending", "second_review_complete"):
        if isinstance(res.get(key), list) and len(res[key]) > 4:
            res[key] = res[key][:4] + [f"… {len(res[key]) - 4} more"]
    if isinstance(res.get("folded_records"), dict) and len(res["folded_records"]) > 3:
        res["folded_records"] = dict(list(res["folded_records"].items())[:3]) | {"…": "more"}
    if "ext" in p and not keep_ext:
        p["ext"] = {"6529networkmuseum": {"…": "the Museum record's other fields, unchanged"}}
    for e in p.get("evidence", []):
        if isinstance(e.get("label"), str) and len(e["label"]) > 90:
            e["label"] = e["label"][:87] + "…"
    hdr = f"`{lid}` — {r['record_type']} `{r['kind']}`, version {r['version']} ({r['reason']})"
    return f"{hdr}\n\n```json\n{json.dumps(p, indent=1, ensure_ascii=False)}\n```\n"


def first(prefix, suffix=""):
    return next((k for k in sorted(rows) if k.startswith(prefix) and k.endswith(suffix)), prefix)


doc = []
w = doc.append
w(f"""# Release 3 field map (profile V1.2)

For the website session. Built from Museum commit `{meta['museumCommit']}` (a preview merge of `main` and the open
record branches); the final build uses the integrator's final `main`, with the same map. Every record is
`PRV_PROFILE_V1.2` under the nine V1.2 schemas: no new profile version, family or kind. Kinds and roles below
are V1.2 values; role words and qualifier keys are free tokens the schema allows.

Reading rules that hold everywhere:

- **Current version.** A subject's newest version is the record. Release 3 publishes version 3 of release-2
  subjects it changes (reason `update`) and version 1 of new subjects (reason `initial`).
- **Superseded subjects.** `status: superseded` with `superseded_by` means "read the named subject instead".
  Release 3 uses it for the two merges below. Follow it when a reference lands on a superseded subject; never
  show a superseded subject as a page.
- **Review state is not publication state.** The Museum's second-review gate (`review_status`,
  `record_status` or `entity_status` `review_pending`) is the repository's internal review. Release 3
  publishes every such record as a normal `active` version and withholds, withdraws or hides nothing for it.
  The gate is a fact you may show, never a reason not to display: each Museum-sourced record carries
  `ext.6529networkmuseum.second_review` (`pending` or `complete`) as of its version, and one
  `PRV_OBSERVATION` `publication_capture`, `6529NM-REVIEW-<commit>`, lists every Museum record's gate at the
  release's commit (`result.second_review_pending`, `result.second_review_complete`). That observation is the
  current word for records whose review flag changed without a new version.
- **Subject references** are `{{record_type, local_id}}` in the registry's namespace `6529networkmuseum`.
- **Getty terms** are `http://vocab.getty.edu/aat/<id>`; each was confirmed on Getty's SPARQL endpoint on
  29 Nov 2026 (label, scope note, broader term) and, where Wikidata links it (P1014), there too.

## Kinds

| Catalogue kind | Family and kind | How to recognize it | Example |
| --- | --- | --- | --- |
| Decision | `PRV_DECISION`, kind `governance`, `policy_adoption`, `gift_acceptance`, `approval`, `selection`, `accession` or `correction` | Wave decisions: local ID `6529NM-GOV-<serial>`, one subject per decision, `decided_by[0].role` `tdh_vote`, agent the Wave URL. Museum decisions: `decided_by` the institution `6529NM-I-0001` | `6529NM-GOV-1336667` |
| Decision date | `PRV_DECISION.effective_at` | **the Wave decision time** from the Museum's per-decision governance record (`ext.6529networkmuseum.effective_at_basis` `wave_decision_time`), never an acceptance or accession date. Themes and Variations #210 (`6529NM-GOV-1296797`) is 2026-08-15T09:40:04Z; its acceptance (`6529NM.2026.003.GAA-01`) is a separate decision of 23 August. Every Wave decision has a per-decision record, the June ones included (#106). The Complaint Cards (1052714), not adopted, is dated at the 29 November reading, since it has no decision | |
| Decision status | `PRV_DECISION.body.outcome` | `adopted`, `not_adopted`, `open` (Wave); `formally_accepted`, `accessioned`, `selected` (Museum) | |
| Policy | `PRV_DOCUMENT` `policy_text`, **only for a policy the Network adopted** | a `policy_adoption` decision names it in `about` `{{role: "adopts", ref: <document>}}`. After release 3 the active policy texts are Donation Acceptance (`DOC-0028`), the General NFT Collecting Scope (`DOC-0030`), Gifts and Funding Assets POL-004 (`DOC-0187`) and Temporary Exclusion POL-005 (`DOC-0188`) | `6529NM-GOV-1282091` → `6529NM-DOC-0187` |
| About (the Museum's standards and founding note) | `PRV_DOCUMENT` `report` | `about` has `{{role: "about_museum", ref: 6529NM-I-0001}}`; `ext.6529networkmuseum.document_class` is `museum_standard`, `institutional_statement` or `founding_note` | `6529NM-DOC-0282` |
| Collection | `PRV_ENTITY` `collection`, local ID `6529NM-C-0001` only | the one subject with that ID | `6529NM-C-0001` |
| Acquisition | `PRV_ENTITY` `set`, `classified_as` contains `http://vocab.getty.edu/aat/300411308` (lots (object groupings)) | local ID `6529NM-CA-…` (the Museum's curated acquisition, the page entity) | `6529NM-CA-2026-001` |
| Series | `PRV_ENTITY` with `classified_as` containing `http://vocab.getty.edu/aat/300027349` (series (object groupings)) | kind `collection` for release 1's seven (`PRJ-0001`–`0007`: a kind never changes), kind `set` with `members` for new ones. **Recognize a series by the term, not the kind.** | `6529NM-PRJ-0006`, `6529NM-PRJ-0008` |
| Exhibition | `PRV_ENTITY` `exhibition` | none exists yet | |
| Work | `PRV_ENTITY` `work` (`identifiers`: `caip19`, `accession_number` = object number); the object as held is `PRV_ENTITY` `object` (local ID = object number, `6529NM.2026.004.01`); files are `digital_object` (`MED-…`) | | |
| Artist | `PRV_ENTITY` `agent` (organization: `group`), **one subject per person**: the Museum's `ART-` record | `ext.6529networkmuseum.merged_agent_records` lists the Museum `AGT-` records folded in | `6529NM-ART-0017` |
| Essay, study, entry | `PRV_DOCUMENT` `essay`, `catalogue_entry`, `report`, `dossier`, `finding_aid`, `program_text` | `about` names the acquisition (`CA-…`) or program its folder belongs to | |
| Tool | `PRV_ENTITY` `digital_object` | none: the Museum repository holds no tool yet | |
| Program | `PRV_ENTITY` `program` | Keys and Gates `6529NM-AP-ENT-0002`, Permanent Pepe `6529NM-AP-02`, Terraforms `6529NM-AP-03`, Gift Acquisitions `6529NM-AP-ENT-0001` | |

### Texts re-filed and withdrawn

Release 2 published twelve texts as `policy_text` and fifteen texts on how the Museum works as `essay`. The
catalogue model's Essay is the Museum's writing about art, and only an adopted policy is a Policy. A kind never
changes, so release 3 corrects them this way:

| Release-2 subject | Release 3 |
| --- | --- |
| `DOC-0028`, `DOC-0030` (adopted policies) | unchanged, still `policy_text` |
| `DOC-0004`, `0018`, `0019`, `0020`, `0024`, `0025` (standards, were `policy_text`) and `DOC-0005` to `0017` (data architecture, were `essay`) | version 3 `status: superseded`, `superseded_by` a new `report` under About, `document_class` `museum_standard` |
| `DOC-0021` (onchain-transition) and `DOC-0022` (open-museum), were `essay` | the same, `document_class` `institutional_statement` |
| `DOC-0029` (POL-001, the founding note, which no decision adopted), was `policy_text` | the same, `document_class` `founding_note` |
| `DOC-0002` (CONTRIBUTING), `DOC-0003` (Casey accession package), `DOC-0026` (public experience standard) | version 3 `status: withdrawn`: left off the published set, with no replacement |

The 22 new subjects are `DOC-0282` to `DOC-0303`, in path order; `build/doc-ids.json` maps each superseded ID to
its successor and lists the withdrawn ones. A withdrawn or superseded text is never listed.

### The two merges

| Merged | Survivor | How it reads |
| --- | --- | --- |
| Each person's Museum `AGT-` record | the same person's `ART-` record | Release-2 `AGT-` subjects get version 3, `status: superseded`, `superseded_by` the `ART-` subject. New `AGT-` records are not published; the `ART-` subject carries them in `ext.6529networkmuseum.merged_agent_records`. |
| Each lot's Museum accession entity `ACC-ENT-…` | the lot's curated acquisition `CA-…` | Release-2 `ACC-ENT-` subjects get version 3, superseded by the `CA-`; new ones are not published. The `CA-` carries the accession number in `identifiers` (`accession_number`). |

The lot itself as accessioned (`PRV_ENTITY` `set`, local ID = accession number, `6529NM.2026.001`, members = the
objects) stays: it is what the accession decision names. It carries no acquisition term, so it never counts as a
second acquisition.

## Acquisition path, funders and voters

| Path | Where it sits | Records that establish it |
| --- | --- | --- |
| gift | `classified_as` has `http://vocab.getty.edu/aat/300417637` (gift (method of acquisition)); `ext.6529networkmuseum.acquisition_path` `gift` | Wave `gift_acceptance` decision (`GOV-<serial>`), the Museum's `gift_acceptance` (`<lot>.GAA-01`), the Deed of Gift |
| community_purchase | `classified_as` has `http://vocab.getty.edu/aat/300417642` (purchase (method of acquisition)); `acquisition_path` `community_purchase` | Wave `approval` in the Museum Wave; the Museum's `approval` (`<lot>.AQA-01`); a `sale` event |
| meme_card_funding | purchase term; `acquisition_path` `meme_card_funding` | Main Stage `approval` (`GOV-<serial>`, `about[0]` a Main Stage drop URL); `transfer` events of the card proceeds (`meme_card_proceeds` → `museum_safe` → `purchasing_agent`); a `sale` event |
| open_call | purchase term; `acquisition_path` `open_call` | Main Stage `approval` funding the call (`GOV-943899`), one `selection` per selected work (`6529NM-AP-01-OUT-NNN`), one `sale` per artist payment (`…OUT-NNN.PAYMENT`) |

AAT has gift and purchase as methods of acquisition, and nothing finer, so the four-way path is the one field in
`ext` (namespace `6529networkmuseum`, key `acquisition_path`). The records above establish the same path without
it.

**Funding and funders** are `PRV_EVENT` participants (`body.participants[].role`):

| Event | Kind | Roles |
| --- | --- | --- |
| Meme Card proceeds into the Museum Safe | `transfer`, `objects: ["eip155:1/slip44:60"]` (ETH) | `meme_card_proceeds`, `museum_safe` |
| Safe to a purchasing wallet | `transfer` (ETH) | `museum_safe`, `purchasing_agent` |
| Residual back to the Safe | `transfer` (ETH) | `acquisition_agent`, `museum_safe` |
| Purchase of a work | `sale`, `objects` the token(s) | `buyer_agent`, `payee`, `acquiring_institution` (the Museum) |
| Open-call payment | `sale`, `objects` the work | `buyer` (the Museum), `artist_payee` |
| Gift receipt | `transfer`, `objects` the token(s) | `sender` (donor wallet), `recipient` (the Museum) |

Every event's `about` names its objects (`role: primary`) and, where the lot has a curated acquisition or the
event belongs to a program, that acquisition (`role: acquisition`) or program (`role: program`).
Agents are CAIP-10 accounts (`eip155:1:0x…`) or subject references.
Contributors the Museum does not identify (MAX PAIN's equal-share voters, MadaCollects' 0.5 ETH) have no event:
the Museum records only balance-derived inflows and deliberately no payer address; the credit line names them
(`ext.6529networkmuseum.public_credit` on the `AQA` decision).

**Voters**: a Wave decision's `decided_by` is `{{agent: "https://6529.io/waves/<wave>", role: "tdh_vote"}}`. Its
evidence names a `PRV_OBSERVATION` `api_status` (`<decision>.API-01`) whose `result` holds `drop_type`,
`rating` (TDH), `raters_count`, `decision_time` and `place` where the Museum's record gives them; the open call's
selections give `voter_count` and `vote_total`. No individual voter is recorded.

## State steps

| Step | Family and kind | Local ID pattern | Computes |
| --- | --- | --- | --- |
| Proposed / Open / Adopted | `PRV_DECISION` (Wave) + `PRV_OBSERVATION` `api_status` | `6529NM-GOV-<serial>`, `…API-01` | `outcome` and the observed `drop_type` with its time |
| Authorized | `PRV_DECISION` `gift_acceptance` or `approval` | `<lot>.GAA-01`, `<lot>.AQA-01`, `GOV-<serial>` | |
| Selected (open call) | `PRV_DECISION` `selection` | `6529NM-AP-01-OUT-NNN` | |
| Paid | `PRV_EVENT` `sale` | `<lot>.SALE.01`, `6529NM-AP-01-OUT-NNN.PAYMENT`, `6529NM-AP-02.PURCHASE.NN` | |
| Funded | `PRV_EVENT` `transfer` of ETH | `<lot or program>.FUNDS.NN` | |
| Minted | `PRV_EVENT` `mint` | `<object>.MINT` | |
| Received | `PRV_EVENT` `transfer`, one per transaction into the Museum | `<lot>.RECEIPT.NN` | |
| Held (chain state) | `PRV_OBSERVATION` `chain_state` | `<lot>.CHAIN.NN` | `result.owners` / `museum_holds_every_token` |
| Title | `PRV_DOCUMENT` (the instrument) + `PRV_RELATION` `bound_to` → each receipt event | `6529NM-DEED-2026-11-29-01`, `….BIND.NNN` | |
| Signed statement (someone who acted for the Network: a contributor, a purchasing agent) | `PRV_DOCUMENT` `report` (the exact signed bytes) + `PRV_OBSERVATION` `technical_analysis` (`….SIG-01`, the signature check) + one `PRV_RELATION` `bound_to` per transaction it names (`….BIND.NNN`, `qualifier.names`: `payment`, `purchase`, `museum_receipt`, `remainder`) | the Museum's statement ID, `<lot>.STMT-01`, e.g. `6529NM.2026.006.STMT-01` | the same fields as the deed; a payment no event recorded becomes a funding `transfer` with the signer as `contributor` |
| Statement added to the record | `PRV_DECISION` `correction`, `outcome: amended`; `about` the lot, the authorization it amends (`role: amends`) and the statement (`role: instrument`) | `<lot>.STMT-AMD-01` | the Museum's SIGNED_STATEMENT_AMENDMENT |
| Title amended | `PRV_DECISION` `correction`, `outcome: amended`; `about` the lot, the accession decision it amends (`role: amends`) and the deed (`role: instrument`) | `<lot>.TITLE-AMD-01` | the deed added to the title records of .001 to .003 |
| Accessioned | `PRV_DECISION` `accession`, `outcome: accessioned` | `6529NM-ACC-2026-NNN` | `about`: the lot set and each object |
| Condition | `PRV_OBSERVATION` `condition` | `<lot>.COND.NN` | |
| Technical | `PRV_OBSERVATION` `technical_analysis` | `<lot>.TECH.01` | |
| Fixity | `PRV_OBSERVATION` `fixity` | `<lot>.FIXITY.01` | |
| Rights | `PRV_RIGHTS` `copyright_status` (`status: in_copyright`) or `licence` (`licence.name`, `uri`; `status: licensed` or `public_domain`); release 1's eight stay `licence` | `<lot>.RIGHTS.NN` | information only, never a display gate |

Status words:

- **In the Collection:** an `accession` decision with `outcome: accessioned` names the work's object (or its lot).
- **Coming:** an `approval`, `gift_acceptance` or `selection` decision authorizes it, with no accession decision.
- **Proposed:** only an open Wave decision names it.

## The Deed of Gift

`PRV_ATTESTATION` does not fit: its `eip191` scheme signs the statement digest, and the donor signed the deed's
own bytes with EIP-191 personal_sign. The deed is therefore a title document plus a signature observation:

| What | Where |
| --- | --- |
| Exact signed message (1,266 bytes, UTF-8, LF, no final newline) | the document's `body.content`: `cid` `bafkreiapmwszcsvrxpyz7xckgvn4xn7elukp4o4tbhoqwnfoyjqxyq2qha`, `sha256` `0x0f65a591…c435038`, `media_type` `text/plain`, `RAW_BYTES_LF` |
| Signature, signer, scheme | the observation `6529NM-DEED-2026-11-29-01.SIG-01` (`technical_analysis`) `result`: `signature` (65 bytes hex), `signer` `eip155:1:0x6daa…7dad1`, `scheme` `eip191_personal_sign`, `recovered_signer`, `valid: true`, `message_cid`, `message_sha256`; the same four values in the document's `ext.6529networkmuseum` |
| Detached signature file | evidence item `supports: signature` on the document, the observation and every `bound_to`: a pinned RFC 8785 JSON (`scheme`, `signer`, `signature`, `message` by CID and SHA-256, and how to verify) |
| Verification | keccak256("\\x19Ethereum Signed Message:\\n1266" + message bytes), ecrecover with the signature, compare with the signer. The Etherscan page is one evidence item (`class D`, `supports: signature_publication`), never the means |
| What it covers | the document's `about`: the acquisitions of lots .001, .002, .003, .005 and .007; one `PRV_RELATION` `bound_to` from the document to each receipt event of those lots (`qualifier.lot`) |

## Examples

Each example is the payload in this build, with `ext` abridged where it holds only the Museum record's own
fields.
""")
examples = [
    ("Wave decision (approval) with its voters' observation", ["6529NM-GOV-1336667", "6529NM-GOV-1336667.API-01"]),
    ("Policy adoption", ["6529NM-GOV-1282091"]),
    ("A standard re-filed under About, and the superseded release-2 subject", ["6529NM-DOC-0282", "6529NM-DOC-0004"]),
    ("A withdrawn text", ["6529NM-DOC-0002"]),
    ("Gift decision with its Wave decision time (1296797, Themes and Variations #210)", ["6529NM-GOV-1296797", "6529NM-GOV-1296797.API-01"]),
    ("Lost Robbies, from its adoption record", ["6529NM-GOV-1069256"]),
    ("Title amendment", ["6529NM.2026.001.TITLE-AMD-01"]),
    ("Museum authorization and accession", ["6529NM.2026.006.AQA-01", "6529NM-ACC-2026-006"]),
    ("Open-call selection and payment", ["6529NM-AP-01-OUT-001", "6529NM-AP-01-OUT-001.PAYMENT"]),
    ("Acquisition set (keeps ext.acquisition_path)", ["6529NM-CA-2026-006"]),
    ("Series", ["6529NM-PRJ-0008", "6529NM-PRJ-0006"]),
    ("Artist (merged) and the superseded agent record", ["6529NM-ART-0017", "6529NM-AGT-0018"]),
    ("Superseded accession entity", ["6529NM-ACC-ENT-0001"]),
    ("Funding transfers", ["6529NM.2026.006.FUNDS.01", "6529NM.2026.006.FUNDS.02"]),
    ("Sale", ["6529NM.2026.006.SALE.01"]),
    ("Mint", ["6529NM.2026.006.01.MINT"]),
    ("Receipt and chain state", [first("6529NM.2026.007.RECEIPT."), first("6529NM.2026.006.CHAIN.")]),
    ("Fixity, technical analysis, condition, rights", [first("6529NM.2026.006.FIXITY"), first("6529NM.2026.006.TECH"),
                                                       first("6529NM.2026.006.COND"), first("6529NM.2026.006.RIGHTS")]),
    ("Second-review state at the commit (abridged lists)", [next(k for k in sorted(rows) if k.startswith("6529NM-REVIEW-"))]),
    ("Signed statement: MadaCollects' gift toward Chromie Squiggle #6529, its signature check, its binding, the payment and the amendment",
     ["6529NM.2026.006.STMT-01", "6529NM.2026.006.STMT-01.SIG-01", "6529NM.2026.006.STMT-01.BIND.001",
      "6529NM.2026.006.FUNDS.03", "6529NM.2026.006.STMT-AMD-01"]),
    ("Deed of Gift: document, signature observation, one binding", ["6529NM-DEED-2026-11-29-01",
                                                                     "6529NM-DEED-2026-11-29-01.SIG-01",
                                                                     "6529NM-DEED-2026-11-29-01.BIND.001"]),
]
for title, lids in examples:
    w(f"\n### {title}\n")
    for lid in lids:
        w(ex(lid, keep_ext=lid.startswith(("6529NM-CA-", "6529NM-DEED")) or ".STMT-01" in lid))
OUT.write_text("\n".join(doc), encoding="utf8")
print("wrote", OUT, sum(len(x) for x in doc), "chars")
