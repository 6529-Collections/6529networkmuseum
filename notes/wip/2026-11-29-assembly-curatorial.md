# Assembly Collection: series, platforms and the Curated Acquisition (29 Nov 2026)

Lot `6529NM.2026.007`. Module `scripts/assembly_curatorial_007.py`, hooked last in
`migrate_public_entities.build_records`. Essays in `records/accessions/6529NM.2026.007/public/series/`.

## Rule

A series is a body of work an artist, collective or publisher made together and released: a project, an
edition, a drop, a collection on a platform. It exists apart from the Museum, which may hold one of its works. A
platform is an organization. A grouping formed by a platform, a format or the donor is not a series. Only a
one-of-one with no release context has no series. (Owner, 29 Nov: "even if Quantum is a platform, then the series
within quantum are series".)

## Series (64)

Named in the gift proposal's groups (15): *Dream House* `PRJ-0200`, *Dog Days, Bogotá* `0201`, *The Afronauts*
`0202`, *WHO WE ARE* `0204`, *The Alejandro Cartagena Archive* `0205` (the proposal calls it *20th Century
Photographs*), *Library of Obsolescence* `0207`, *Aeroglyph Variations* `0208`, *Apiary* `0209`, *God's People*
`0210`, *Southern Horror* `0211`, *Serce Matki* `0212`, *Bastard Countryside* `0215`, *Privileged Mediocrity* `0216`,
*In Translation* `0217`, *The Endings* `0218`; and *Magnum Photos 75* (`PRJ-0006`), extended by amendment.

Releases on platforms (49): *Guadalupe* `0203`, *Carousel Drop #1* `0206`, *Enough* `0213`, *Divine* `0214`,
*Rumors of Arctic Belonging* `0219`, *Bushes and Succulents* `0220`, *Touching Strangers* `0221`, *Homegrown*
`0222`, *Ethiopia* `0223`, *New Yorkers* `0224`, *Rizzo Collection* `0225`, *Anxious Pleasures* `0226`, *Tea Soaked
Madeleines* `0227`, *POINT OF ENTRY* `0228`, *TIME & AGAIN* `0229`, *Hanami Blocks* `0230`, *49/23* `0231`,
*Buscando a Bolívar* `0232`, *Soul Shapes* `0233`, *One Sun, One Shadow* `0234`, *Lost Diaries* `0235`, *The
In-Between* `0236` (Summer Wagner; the *Druid's Prayer* pair belongs to it), *City* `0237`, *Imagine The Earth Is
Your Lover* `0238` (The One Minutes), *Cape Light* `0239`, *A Portrait Study of Hair* `0240`, *28 Hats for Lamu*
`0241`, *Behold The Ocean* `0242`, *TV Series* `0243`, *Andromeda of Aethiopia* `0244`, *Selected People* `0245`,
*NEWSSTANDS* `0246`, *Bruce Gilden New York* `0247`, *Portfolio #1, 2022* `0248` (Guy Bourdin), *Bethells* `0249`,
*Some Kind of Heavenly Fire* `0250`, *Polyarnye Nochi* `0251`, *Strong Hair ጠንካራ ፀጉር* `0252`, *The Heights* `0253`,
*Color Block Party* `0254`, *Urban Anomalies* `0255`, *Centralia* `0256`, *SK876* `0257`, *From The Other Side*
`0258`, *Ondas* `0259`, *Bikes of Burden* `0260`, *Amazon Facades* `0261`, *Portrait Studio* `0262`, *North Korea*
`0263`.

No series (one-of-ones with no release context): n 11, 12, 17 (Amy Woodward, single Foundation works; 11 and 12 are
each half of a titled pair, with no series name), 19 (Diana Sinclair, *Reimagining Black Gold*, a later reworking
of her series *I Am the Black Gold of the Sun*), 22 (Claudia Pawlak, *Impulse - Self Portrait*), 24 (Devendra
Banhart, *Crystal Scum*).

## Organizations (ORG 0120–0129)

Quantum Art `0120`, Obscura `0121`, Carousel Curated `0122`, Foundation `0123`, OpenSea `0124`, Nifty Gateway `0125`,
Assembly `0126`, Fellowship `0127`, Rhapsody Curated `0128`, The One Minutes `0129`. Each publishes the series
released through it (`ORGANIZATION_PUBLISHES_PROJECT`); Obscura originates *WHO WE ARE*, Carousel Curated
originates *Carousel Drop #1* and The One Minutes originates *Imagine The Earth Is Your Lover*
(`ORGANIZATION_ORIGINATES_PROJECT`). Foundation has a `platform` role on the seven Foundation one-of-ones and on de
Ridder's work. Five series have no platform organization: *The Afronauts* (CXIP), *Behold The Ocean* (the artist's
Manifold contract), *TV Series* and *Bethells* (artists' own contracts), *NEWSSTANDS* (the artist's thirdweb drop).

## The Curated Acquisition

`6529NM-CA-2026-007`, *The Assembly Collection*, brings together every Assembly Work in the graph and lists all 160
object IDs as source works. Lifecycle observations `CA-OBS-0020` (Wave selection, cited as decision
`6529NM-GOV-1623969`), `0021` (formal acceptance) and `0022` (accession). The Gift Acquisitions program
(`AP-ENT-0001`) produces it. `ACC-ENT-0006` belongs to the object modules.

## Identifiers

REL `2500–2659`: acquisition to Work, by schedule number. From `2660`, in order: series to Work (154, in `SERIES`
order, then Magnum), makers (63), originators (3), publishers (59), platform to Work (7), program to acquisition (1),
ending at `2944`. `2500–2699` is the curatorial block and `2700–2799` the lot shell's, which it passed to whoever
built the acquisition; `2800–2999` lies above every allocated block and is reserved here.

## How the module composes

It binds only the Works the identity inventory already holds, so it is inert on a branch without Assembly Works and
correct at every intermediate merge. A series is built only when at least one of its Works is present.
`python scripts/assembly_curatorial_007.py --inventories` appends its rows as text and is safe to rerun. It sets
`project_or_series_entity_ids` and `acquisition_entity_ids` on each Work and refinalizes it; the object modules leave
both empty.

## Open

- Three Carousel Works (n 83, 84, 86) have unknown photographers and no creator entity, so no Work exists for them
  yet; the acquisition and *Carousel Drop #1* take them when they arrive.
- Corrections for other streams, found while writing the essays: B07's study describes the wrong video for *water
  makes us wet* (it is one fixed shot of a sunlit mountainside); B01's study says the car in *The Heights #21* faces
  away (it faces the camera); `tokens.json` still lists n 10, 60 and 109 as unattributed (B10 names Ahmet Sel, Eman
  Ali and Yener Torun).
- Independent review of every record.

## 3 December 2026: Foundation's platform relations retired

The seven `platform` relations from Foundation to Works (`2937`–`2943`) are
retired, with tombstones in the relation identity inventory. Foundation issued
the seven works and did not make them, and an exporter read the role as a
second maker. Each Work names Foundation in its medium and mint fact. The plan
keeps the seven places, so `2944` stays the program-to-acquisition relation.
See [the release 4 corrections](2026-12-03-release-4-record-corrections.md).
