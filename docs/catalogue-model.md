# Catalogue model

Status: working standard for the public record and the website, set by punk6529 on 29 November 2026; not
yet an adopted governance policy.

The Museum's record and its website describe ten kinds of thing. Every public page presents one of them.
Every record in this repository either describes one of them or is evidence for one. A visitor who knows
the ten kinds knows where anything is.

## The ten kinds

| Kind | What it is | Its page answers |
| --- | --- | --- |
| **Decision** | A decision of the 6529 Network on Museum business, made in a Wave under TDH governance | What was decided, by whom, when, on what text, and what followed from it |
| **Policy** | A standing rule adopted by a decision | What the rule is, which decision adopted it, and what it governs |
| **Collection** | The Museum's permanent Collection. There is one | What the Museum holds |
| **Acquisition** | Works that came to the Museum together under one decision: a gift, a purchase or the outcome of a program. It carries one accession number | How and when the works came, from whom, under which decision, and why the Museum wanted them |
| **Series** | A body of work made together by an artist, a collective, a publisher or a platform: a project, an edition, a release. It exists apart from the Museum | What the series is, how it was made, and which of its works the Museum holds |
| **Exhibition** | A selection the Museum curates, drawing works from across acquisitions | What the exhibition argues and which works it shows |
| **Work** | One artwork, usually bound to one token | What the work is, who made it, when, in what medium, and how the Museum holds it |
| **Artist** | A person or collective who made works. Organizations (an agency, a publisher, a platform) use the same page | Who the artist is, what their life's work is, and which works the Museum holds |
| **Essay** | Writing the Museum publishes about art that belongs to no single work, artist, acquisition, series or exhibition | Its argument |
| **Tool** | An instrument for looking closely at a series or a work: a system explorer, a comparison, a trait analysis | What it shows and how to use it |

### Words

- **Collection** means the Museum's permanent Collection and nothing else. A group of works is an
  acquisition, a series or an exhibition. A token contract is a contract.
- An acquisition carries one accession number, such as `6529NM.2026.007`. Each of its works carries an
  object number within it.
- Works and acquisitions carry one of three public status words: **In the Collection**, **Coming** and
  **Proposed**. Decisions carry **Adopted**, **Not adopted** or **Open**. No other status reaches a page.
- An acquisition's title names what was acquired: a single work's own title, or a group's curatorial
  name. Its path appears in its label, as one of the four path names below, and in its credit line, not
  in its title.

### One home for every text

Each text lives on one page. Other pages show a card that links to it and never repeat it.

| Text | Its home |
| --- | --- |
| Label, extended entry, technical note | Work |
| Artist study | Artist |
| Acquisition essay, gift narrative, source and chronology | Acquisition |
| Series essay | Series |
| Exhibition essay | Exhibition |
| Proposal text as decided | Decision |
| Policy text | Policy |
| Any other writing | Essay |

Records of provenance, custody, title, condition, technical state, rights and revisions sit at the foot of
the Work or Acquisition page they belong to, under **Record**.

## How the kinds connect

| From | Link | To | Count |
| --- | --- | --- | --- |
| Decision | adopts | Policy | one decision adopts one policy or revision |
| Decision | authorizes | Acquisition | at least one decision for every acquisition |
| Acquisition | brings in | Work | each work belongs to exactly one acquisition |
| Collection | contains | Work | each accessioned work |
| Work | belongs to | Series | none, one or more |
| Work | made by | Artist | one or more |
| Series | made by | Artist | one or more |
| Exhibition | shows | Work | one or more |
| Essay | is about | any kind | any |
| Tool | looks at | Series or Work | one or more |

## The state model

A thing moves along tracks. Each step names the evidence that establishes it, and no step is inferred from
another. The steps of track 3 are the register flags of the [accession standard](accession-standard.md).

### Track 1: decision

| Step | Evidence |
| --- | --- |
| Proposed | The Wave drop, its ID and the content hash of its text |
| Open | The live Wave API status, with its observation time |
| Adopted or Not adopted | The live Wave API status and decision time, with its observation time. A vote total alone never establishes adoption |

### Track 2: acquisition

| Step | Evidence |
| --- | --- |
| Proposed | A proposal in the Museum Wave or a Main Stage card, linked to its decision track |
| Authorized | An adopted decision: gift acceptance, purchase, program funding or selection |
| Paid | For a purchase or a program: each payment transaction |
| Minted | For a work made for the Museum: the primary mint transaction |
| Received | Each transfer into the Museum's custody, and an on-chain state reading that shows the Museum holds every work |
| Title | For a gift: the executed title instrument, bound to the transfers |
| Accessioned | The accession decision and its accession number |

An acquisition can also close as **Declined** or **Withdrawn**, with the decision or statement that closes
it.

Every acquisition names its path into the Museum and the people and decisions behind it:

| Path | How it works | First example |
| --- | --- | --- |
| Gift | A holder offers works, and the Network accepts them | The Casey Reas gift, `6529NM.2026.001` |
| Community purchase | A member proposes a purchase, and those who vote for it share the price | MAX PAIN #4188, bought by 25 contributors |
| Meme Card purchase | A Meme Card's proceeds pay for a chosen work | Chromie Squiggle #6529 |
| Open call | A Meme Card funds a call, a Wave selects the works, and the artists are paid | Keys and Gates |

The path, the funders, the voters' decision and the payments are records, so the site can draw each
acquisition's route from source to Collection.

### Track 3: each work after accession

| Flag | Evidence |
| --- | --- |
| `catalogued` | The object record and catalogue entry |
| `technically_verified` | Technical analysis and fixity, as the [stewardship standard](digital-art-stewardship-standard.md) requires |
| `preservation_complete` | Retained copies, fixity manifests and a recovery test |
| `display_ready` | Display derivatives and the public page exist, and the work renders. The Museum displays every work it holds |

A step that is marked reviewed needs a review by an identified reviewer who is not the record's constructor
([record model](record-model.md#constructor-and-reviewer)). The full completion gate of the
[accession standard](accession-standard.md#completion-gate) applies to the `accessioned` transition.

### From steps to status words

- **Proposed:** the acquisition is proposed and its decision is open.
- **Coming:** the acquisition is authorized and not yet accessioned. Works selected and paid for but not
  yet minted are Coming, as are works received and awaiting accession.
- **In the Collection:** the work is accessioned.

An acquisition that is In the Collection shows the day its works entered the Museum's custody. One that
is Coming shows the date of the decision that selected or authorized them, labelled as the decision date.
Both dates come from the acquisition's `collection_entry`
([ontology](public-entity-ontology.md#closed-entity-profiles)).

A status word on a page is computed from the records. A page never states a status its records do not
establish.

## Mapping to 6529 Provenance

The Museum publishes its record to the 6529 Provenance registry. Each kind and each step maps to one
profile family and kind. A release is complete when every status word on the site can be computed from the
records it publishes.

| Kind or step | Provenance family and kind |
| --- | --- |
| Decision | `PRV_DECISION`: `governance`, `policy_adoption`, `gift_acceptance`, `approval`, `selection`, `grant_award` or `accession`, with a `PRV_OBSERVATION` `api_status` as evidence |
| Vote tally | `PRV_OBSERVATION` `api_status`, `<decision>.TALLY-NN`, and `body.vote` on the decision ([Vote tallies](#vote-tallies)) |
| Policy | `PRV_DOCUMENT` `policy_text`, adopted by its `PRV_DECISION` `policy_adoption` |
| Collection | `PRV_ENTITY` `collection` |
| Acquisition | `PRV_ENTITY` `set`, classified as an acquisition lot |
| Series | `PRV_ENTITY` `set`, classified as a series |
| Exhibition | `PRV_ENTITY` `exhibition`; each showing a `PRV_EVENT` `exhibition_showing` |
| Work | `PRV_ENTITY` `work`, with its `token` and `digital_object` entities |
| Artist | `PRV_ENTITY` `agent`, one subject per person or collective; an organization is `group` |
| Essay, artist study, catalogue entry | `PRV_DOCUMENT` `essay` or `catalogue_entry`, linked by `documents` |
| Tool | `PRV_ENTITY` `digital_object` for the software, its files in the file index, linked by `documents` to what it looks at |
| Paid | `PRV_EVENT` `sale` |
| Minted | `PRV_EVENT` `mint` |
| Received | `PRV_EVENT` `transfer` for each transfer, and `PRV_OBSERVATION` `chain_state` |
| Title | `PRV_DOCUMENT` for the instrument, `bound_to` the transfers |
| Accessioned | `PRV_DECISION` `accession` |
| Condition, technical state, fixity | `PRV_OBSERVATION` `condition`, `technical_analysis`, `fixity` |
| Rights | `PRV_RIGHTS` `copyright_status` and `licence` |
| Links | `PRV_RELATION`: `member_of` (work to acquisition, series, collection and exhibition), `created_by`, `documents` |

The classification of each `set` uses a Getty AAT term confirmed by a second source when the release is
built. The Museum's separate artist and agent records for one person publish as one `agent` subject.

### Vote tallies

Each decision put to a Wave vote has a tally: a `PRV_OBSERVATION` `api_status` subject named
`<decision>.TALLY-01`, whose `about` names the decision with role `primary`. Its `body.result` lists every voter
with the 6529 profile ID, and the handle and primary wallet as the API gave them. Each voter's direction is `for`,
`against`, or `withdrawn` for a vote set back to 0 before the time lock began. Each voter also has the weight the Wave counted
at its decision (`counted`), the vote as last set before the decision (`cast`), and each change to the vote with its
time (`changes`). While voting is open, `counted` is the
vote at the read. Beside the list the result gives the Wave's rules, when the proposal was posted (`proposed_at`), when
the Wave decided (`decision_time`), and the totals.
The observation cites the 6529 API answers it was derived from, each by its SHA-256 digest and CID; the
repository keeps them in `evidence/wave-vote-tallies-<date>/`.

| Field of `body.result` | Meaning |
| --- | --- |
| `wave_serial`, `drop_id`, `drop_type`, `place` | The proposal's drop and its status when read: `WINNER`, or `ACTIVE` while voting is open |
| `wave` | The Wave's `id`, `name`, `type`, `credit`, `time_lock_ms`, `winning_threshold` and `winning_threshold_min_duration_ms`, and whether it takes votes against |
| `proposed_at`, `decision_time`, `voting_open` | When the drop was posted, when the Wave decided it (absent while undecided), and whether voting was open when read |
| `for`, `against`, `voters_listed` | The sums of the list's counted weights by direction, and the number of voters listed |
| `vote_total`, `voter_count`, `list_minus_vote_total` | The final vote the Wave stored for the drop (while voting is open, its total at the read), the number of voters with a weight above 0, and `for - against - vote_total` |
| `recompute` | How many counted weights the vote changes reproduce under the time lock (`checked`, `matching`) |
| `voters` | Each voter, largest counted weight first: `profile_id`, `handle`, `primary_wallet`, `direction`, `counted`, `cast`, `last_voted_at`, `changes` |

The three Waves count TDH with a time lock of 24 hours. A voter's counted weight is the mean of their vote over the
24 hours before the decision, rounded down, where a vote against is a negative number. A vote set late counts in
part, and can count 0.

The decision cites its tally with `supports: vote_tally`. Once the Wave has decided, the decision also gives
`body.vote` with `for` and `against`, the sums of the list, so a reader can check them against the voters. The
`wave_status` evidence stays with the decision's Wave status observation, `<decision>.API-01`. A later reading of
the same vote is a new subject, `<decision>.TALLY-02`.

The tally is a subject of its own. The list is a reading of an API at a time, which is what an observation
records, while the decision is the Network's act. A decision's profile fields hold the totals (`body.vote`) and who
decided (`decided_by`). Each voter's weight and vote changes would sit in `ext`, which the toolkit's exports leave
out, while an observation's `body.result` is a profile field. And the list stays out of the decision's
payload: the largest, 133 voters, is under 50,000 bytes.

### Record versions

A record in this repository carries a `record_version`. The registry gives each version of a subject its own
number, and the two numbers are independent.

- A record that is constructed and pending review is regenerated in place when its facts or its builder
  change. Its `record_version` changes only when the builder writes a new one, so a record can change and
  keep 1.0.0, the version most pending records carry.
- The registry numbers the versions of each subject from 1, in the release that publishes them. Release 1
  of the registry at `0xD21b24aE64D82685B0752db11Fe6af473999A55C` carries every subject the catalogue then
  held as version 1. Each later release adds the next version of each subject whose record has changed, and
  version 1 of each new subject.
- The versions those subjects had before release 1, and the corrections between them, stay on the earlier
  registry `0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03`, which the current registry's declaration names as
  its predecessor.

One repository record can therefore stand behind several registry versions while its `record_version` stays
the same. Each release header names the Museum commit it was built from (`sourceCommit`), so the repository
state behind a registry version can be read from Git.

## The website

The site is organized by the ten kinds and nothing else.

### Navigation

**Collection · Artists · Acquisitions · Decisions · Essays · About**, and search across all kinds.
Exhibitions joins the navigation with the first exhibition. Series and tools are reached from their works
and artists, and from the Collection's filters. Policies are reached from Decisions and About.

### Pages

| Kind | Address | Index page |
| --- | --- | --- |
| Decision | `/museum/network/decisions/{id}` | `/museum/network/decisions`, newest first, filterable by type and outcome |
| Policy | `/museum/network/policies/{slug}` | under Decisions and About |
| Collection | `/museum/network/collection` | filters: artist, series, acquisition, medium, date, and **Coming** |
| Acquisition | `/museum/network/acquisitions/{slug}` | `/museum/network/acquisitions` |
| Series | `/museum/network/series/{slug}` | linked from works and artists |
| Exhibition | `/museum/network/exhibitions/{slug}` | `/museum/network/exhibitions` |
| Work | `/museum/network/works/{workId}` | the Collection |
| Artist | `/museum/network/artists/{slug}`; organizations at `/museum/network/organizations/{slug}` | `/museum/network/artists`, A to Z |
| Essay | `/museum/network/essays/{slug}` | `/museum/network/essays` |
| Tool | `/museum/network/tools/{slug}` | linked from its series and works |

Every page of a kind has the same blocks in the same order. A work page opens with the work, full width,
then its tombstone: artist, title, date, medium, object number and credit line. The label follows, then the
extended entry, then links to its artist, series, acquisition and decision, then the Record. Every work the
Museum holds is displayed, with zoom and full screen.

Every kind and every item is reachable in two clicks from the home page. Existing addresses redirect
permanently to their new homes: `/projects/{slug}` to `/series/{slug}`, and each Research article to the
page that owns its text. The Research section closes when its last text has moved.

### Search engines and sharing

Every page has:

- its own `<title>`, in the form *Title, Artist · 6529 Network Museum*, and a meta description written for
  that page;
- a canonical URL, Open Graph and social-card tags, and the work's display image where there is one;
- structured data: `VisualArtwork` for a work, `Person` or `Organization` for an artist, `Article` for an
  essay or study, `ExhibitionEvent` for an exhibition, `Collection` for the Collection, an acquisition or a
  series, and `BreadcrumbList` everywhere;
- a breadcrumb trail that names the kind.

The site publishes a sitemap of every page and keeps one address per thing.

### Language

Every word a visitor reads meets the standard of the major museums: titles, headings, navigation, buttons,
captions, status words, alt text, meta descriptions, labels and essays. The Museum's language judge grades
each change before it merges, and a grade below 8 of 10 blocks it. Internal statuses, record vocabulary and
process notes stay in the records and never reach a page.

## Relation to other standards

- [Public entity ontology](public-entity-ontology.md): its source entity types map onto the ten kinds.
  `CURATED_ACQUISITION` and `ACCESSION` are one Acquisition. `PROJECT_OR_SERIES` is a Series.
  `ACQUISITION_PROGRAM` appears as its Decisions and the Acquisition it produces. `RESEARCH_PUBLICATION` is a
  text with its home above. `MEDIA_REFERENCE` belongs to its Work. `AGENT`, `ARTIST` and `ORGANIZATION` are
  one Artist. `INSTITUTION` is About.
- [Public information architecture](public-information-architecture.md): this standard replaces its
  primary navigation and route table when the site adopts it.
- [Accession standard](accession-standard.md) and
  [stewardship standard](digital-art-stewardship-standard.md): their register flags and gates stand. This
  standard orders them into tracks and names the evidence for each step.

## Order of work

1. Bring the record current: decisions, policies, acquisitions .004 to .007, programs.
2. Publish Provenance release 3 from this mapping.
3. Rebuild the site's navigation and page templates on the ten kinds, with redirects, structured data and
   the sitemap. Frontend merges and deploys follow the 6529.io release windows.
4. Enforce the state model in `scripts/bootstrap_validate.py` once the open record PRs have merged.
