# Keys and Gates — sources, bibliography, and chronology

This register supports the public corpus. It distinguishes canonical Museum records, direct program submissions, artist-controlled pages, independent/public biographies, and institutional context sources. Web sources were reviewed on `2026-08-08` UTC unless a local record gives a different observation time.

## Source grades

- **A — canonical or submitted evidence:** Museum-retained program/outcome record, direct Wave submission, or artist statement supplied with the selected outcome.
- **B — institutional or independent corroboration:** official site, public institution, scholarly catalogue, or reputable independent profile.
- **C — artist/platform context:** artist website, 6529 profile, Linktree, or platform page useful for public context but not sufficient alone for legal authority.
- **D — identity lead:** weak, indirect, or ambiguous association kept for correspondence only.
- **U — unresolved:** a conflict, missing instrument, or unsupported claim requiring direct review.

## Canonical Museum sources

| Source | Use |
|---|---|
| [`program.json`](../program.json) | Program rules, status, Wave, price, planned custody reference, registrar gates, and non-claims. Grade A. |
| [selected-works.json](../selected-works.json) | Sixteen ranked outcomes, handles, titles, selection status, and submission identifiers. Grade A for the submitted record; visitor-facing titles follow the Museum’s recorded display amendments. |
| [`outcomes/OUT-001.json`](../outcomes/OUT-001.json) through [`OUT-016.json`](../outcomes/OUT-016.json) | Direct submission text, artist declarations, source fixity, media linkage, and per-work rights/consent assertions. Grade A for the submitted assertion; not an executed rights instrument. |
| [`media-manifest.json`](../media-manifest.json) | Source observations, source hash/dimensions, deterministic transform metadata, and the current zero-derivative delivery state. Grade A for the recorded technical observation; not preservation or rights evidence. |
| [Current media-delivery amendment](media-delivery-withdrawal-amendment-2026-08-09.md) | Current all-sixteen image withdrawal, exact prior candidate commitment, and restoration gate. Grade A for the repository state and technical control. |
| [`docs/programs/keys-and-gates.md`](../../../../docs/programs/keys-and-gates.md) | Public program summary and status boundary. Grade A for the repository’s public control note. |
| [`notes/research/keys-and-gates-evidence.md`](../../../../notes/research/keys-and-gates-evidence.md) | Source/fixity inventory, Wave response review, selected-outcome evidence, negative mint/custody findings, and registrar uncertainties. Grade A/C constructed research. |
| [`docs/program-media-delivery.md`](../../../../docs/program-media-delivery.md) | Web-presentation transform, source/surrogate distinction, accessibility status, and rights boundary. Grade A active technical profile. |
| [`docs/data-architecture/profile.json`](../../../../docs/data-architecture/profile.json) | Working ontology and relation context; not adopted governance. Grade A for current working standard. |

## Direct selected-outcome source register

Every link below opens the program Wave at the selected submission drop. The direct submission title field was empty in the retained API responses; titles below follow the first heading/artist text retained in each outcome record and remain subject to artist authority review.

| Outcome | Rank / serial | Artist | Title | Direct source | Submission-content SHA-256 |
|---|---:|---|---|---|---|
| OUT-001 | 1 / 1085874 | GulYildiz | *Take the Key!* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=c3283930-101e-4e3a-b921-57d81649ca81) | `sha256:9ea93ea62fd6bd805cd298169e78dbb6628f29f957ad6935bae209cab9582138` |
| OUT-002 | 2 / 1171592 | HugoFaz | *the Artist in the Open Sea* ([display amendment](title-display-amendment-2026-08-18.md)) | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=35efbf4c-2633-4b14-aa6a-82ea7660b6b9) | `sha256:1984e94dbe7417b071dcf35af0b359f6375e5b14a242817880aaef9093c304a3` |
| OUT-003 | 3 / 980507 | nasimghanizadeh | *Managed Freedom* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=b47b7d58-6276-45ba-b707-ec0f623e39e2) | `sha256:48d3c7657b0c3b51402580b788e536e378c45c17d8df1bb54cdabad2aaf57052` |
| OUT-004 | 4 / 1152154 | intrepid | *No Key, Only Light* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=57c49f95-7854-4a2a-ba2c-d448bc7827fc) | `sha256:4eb3da8002606b875c5e8be662244d09337be77eb00b6a570d7256712f06d054` |
| OUT-005 | 5 / 981298 | ikertje | *Residual Barrier* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=52631c54-fcce-46e7-b88c-5100de46734c) | `sha256:87ef3daea36e02e1c5517ea18d26cc17e83dfa0bc72cc42188c60972cf71de4a` |
| OUT-006 | 6 / 1157117 | GIANT | *The Hostile Gate* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=73ecf8fc-9bde-492d-a624-39d0dd547587) | `sha256:9c41a16040a3af990fcd4685ee7c6f735fb486201ed0d83bc9f94e7fbb86d693` |
| OUT-007 | 7 / 1147422 | priyanka | *the cost of open* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=f24313f0-b335-4c16-9052-3a689f82f188) | `sha256:2453e5abd616ecea4d290f39b7baaf51d1f531a817473263a9437d067c458b0c` |
| OUT-008 | 8 / 973173 | Rakesh | *Dichotomy.* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=aa257b16-4309-48b6-9033-1e3d7fb9016d) | `sha256:8c43b3ca228e34987ffc46b0b825058c49d227826173c8f9ef29fd4ad69f22b7` |
| OUT-009 | 9 / 1029013 | pandelic | *Now Is Our Time* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=a9e1af00-7ac7-4b7d-a39e-31c7a662ee28) | `sha256:7db473bf65d0bbd631312deeb4fb8831502b777f512378f32d227ea4ed839d08` |
| OUT-010 | 10 / 1066664 | Minalisa | *Checkpoint* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=d68542bc-f05e-4f23-ae8b-fac730cd4b7b) | `sha256:534912e35abb0530aa8d26d6b73575cbc9f2c29fd2a218762551b418c7041adb` |
| OUT-011 | 11 / 1167034 | HugoFaz | *Sina Beizavi in Brazil* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=52b6f536-3ebc-4bf5-b7da-2ed775df7ad3) | `sha256:091bdabc3d668c143272ba9e275671191a95d90e78b1e4929291405691b6be14` |
| OUT-012 | 12 / 1002997 | Teyhu | *Rusted* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=7d3a31f8-41bf-4fc5-8756-ed67eccdcc96) | `sha256:41125d71170e32dd2a0ab778710d3f89b4892eb54e32971c3c6796abe38c570c` |
| OUT-013 | 13 / 1004919 | arsonic | *Nowhere To Esc.* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=51982d19-395a-4eaa-866c-8e89aa952cbb) | `sha256:941dabeb63fbcac5279dd767469aa084c39d6241f174d19b472f074c655f433b` |
| OUT-014 | 14 / 991838 | Zoku | *Morning Glory* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=dc75fe32-f3c2-49db-9069-d9975b5964f3) | `sha256:011d39808b3920d8056c607a0ee7705f4fb05e181c1cda44e87bcb5ff284f719` |
| OUT-015 | 15 / 993675 | shamspranto | *মুক্তিযুদ্ধ - Fight for Freedom* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=8ac2b1b8-64f9-48ef-b41b-04ee3a9ba3ab) | `sha256:2200f9952e8cd55ce105129eade6d8c818b70b276df73cb57854f12a9a6488d0` |
| OUT-016 | 16 / 1058703 | Veerendra | *No Access* | [Wave drop](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427?drop=13407a59-3b86-4a04-b68e-87e818ed3766) | `sha256:957b974fa7427a53520007861edfdb84b8dd0fe3cf70100b56f11cfe6c701dfe` |

## Public artist sources

The canonical artist profiles in [`artists/`](artists/) retain only public, source-graded biographies. These links are context and authority leads, not automatic identity normalization.

| Artist | Public sources |
|---|---|
| GulYildiz / Gül Yıldız | [Fujifilm profile](https://www.fujifilm-x.com/en-gb/photographers/gul-yildiz/), [6529 profile](https://6529.io/GulYildiz), [LinkedIn](https://tr.linkedin.com/in/gulyildiz) |
| HugoFaz / Hugo Faz | [Artist site](https://hugofaz.art/), [LensCulture](https://www.lensculture.com/hugo-faz), [6529 profile](https://6529.io/HugoFaz) |
| nasimghanizadeh | [Linktree](https://linktr.ee/Nasim_Ghanizadeh), [Bluesky](https://bsky.app/profile/nasimghanizade.bsky.social), [Julien Sunyé essay](https://www.juliensunye.com/journal/after-the-gold-rush), [Bideodromo catalogue](https://www.bideodromo.com/2019/CATALOGObideodromo2019.pdf) |
| intrepid | [6529 profile](https://6529.io/intrepid) |
| ikertje | [Artist biography](https://ikertje.com/about-me), [Linktree](https://linktr.ee/IKERTJE) |
| GIANT / Artem Humilevskiy (submitted variant: Humilevskyi) | [artist site](https://humilevskiy.com/), [Global Peace Photo Award](https://globalpeacephotoaward.org/submissions/winners-2022/giant), [Galerie Sechs](https://www.galeriesechs.ch/artists-featured/artem-humilevskiy) |
| priyanka / Priyanka Patel | [Farcaster](https://farcaster.xyz/priyanka), [public interview](https://paragraph.com/%40toadyhawk/vip-6-priyanka) |
| Rakesh / Rakesh Pulapa | [artist biography](https://www.rakeshpulapa.com/about), [Condé Nast Traveller](https://www.cntraveller.in/story/photographers-behind-indias-most-stunning-drone-shots-share-their-hottest-tips/), [The Hans India](https://www.thehansindia.com/andhra-pradesh/rajahmundry-youth-becomes-vivo-judge-814114), [EatMy.News interview](https://www.eatmy.news/2020/09/patience-and-perfection-is-important-to.html) |
| pandelic / Eric Pan | [Artist site](https://ericpan.org/), [15 Questions](https://www.15questions.net/interview/eric-pan-about-improvisation/page-1/), [catalog profile](https://legacy.catalog.works/pandelic) |
| Minalisa / Mina Rahmani | [Farcaster](https://farcaster.xyz/minalisa1991) |
| Teyhu | [Linktree](https://linktr.ee/teyhu) |
| arsonic | [6529 profile](https://6529.io/arsonic/xtdh), [artist X profile](https://x.com/Ars0nic), [indirect Fingerprints DAO context: Guillaume (Zeblocks)](https://fingerprintsdao.medium.com/artist-interview-guillaume-zeblocks-6342a0f9b36b) |
| Zoku | [6529 profile](https://6529.io/zoku), [The Line profile](https://www.theline.wtf/listing/zoku/) |
| shamspranto | [6529 profile](https://6529.io/shamspranto), [121Clicks](https://121clicks.com/photo-stories/shams-pranto-bangladesh-photography/) |
| Veerendra | [6529 collected profile](https://6529.io/veerendra/collected), [The Talented Indian](https://www.thetalentedindian.com/tag/veerendra-jillella/), [Chaibisket](https://www.chaibisket.com/blogs/blog/best-photographers-telugu-states) |

## Site and historical context bibliography

- [Fort Frederick, Grenada Tourism Authority](https://www.puregrenada.com/fort-frederick/) and [UNESCO tentative-list context](https://whc.unesco.org/en/tentativelists/1926/) — OUT-004.
- [Berlin Wall Memorial](https://www.berlin.de/en/museums/3109351-3104050-gedenkstaette-berliner-mauer.en.html) and [German Federal Archives](https://www.bundesarchiv.de/themen-entdecken/online-entdecken/dokumente-zur-zeitgeschichte/bau-der-berliner-mauer/) — OUT-005.
- [Parks Canada, Visiting Lake Louise and Moraine Lake](https://parks.canada.ca/pn-np/ab/banff/visit/parkbus/louise), accessed 8 August 2026 — current road-closure and shuttle-reservation policy for OUT-007; the artist’s 2024 capture conditions remain attributed.
- [RAW-Gelände official history](https://raw-gelaende.de/en/historie/) and [English site history](https://raw-gelaende.de/en/about-r-a-w/) — OUT-009.
- [Casa NUA](https://nua.casa/) and [Domínio Público](https://dominiopublico.nua.casa/) — OUT-011.
- [Liberation War Museum history](https://www.liberationwarmuseumbd.org/page/history) and [Bangladesh Army history](https://www.army.mil.bd/history) — OUT-015.
- The [INA hypolimnion water-quality study](https://www.ina.gov.ar/archivos/publicaciones/Cirsa_Limno_Hypolimnion_Water_Quality_2004.pdf) supplies the narrow 1944 dam-phase lead used in the [context register](contexts/index.md#san-roque-dam-claim--out-014). The [Argentine government dam inventory](https://www.argentina.gob.ar/sites/default/files/libropresas_3_compress_3_3-101-219.pdf), [INA/UNC study](https://www.ina.gov.ar/archivos/publicaciones/Cirsa-Limnologia-7-problem.pdf), and [APRHI operations note](https://www.aprhi.gob.ar/lluvias-en-cordoba-los-diques-se-acercan-a-su-nivel-maximo-y-aseguran-agua-para-todo-el-ano/) supply broader site and operations context for OUT-014.
- [Creative Commons CC0 and NFTs FAQ](https://creativecommons.org/cc-and-nfts/) — copyright dedication versus personality, privacy, publicity, and trademark rights.
- [Nikon focus-shift guidance](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/focus-shift-the-basics-stacking-focus) and [Adobe depth-of-field compositing](https://helpx.adobe.com/photoshop/desktop/create-masks/blend-images/create-a-composite-with-extended-depth-of-field.html) — OUT-016 technique context.

## External link audit

On 8 August 2026, stale external citations were removed from this public edition after endpoint checks returned error or DNS failures. No archive snapshot is asserted for those omissions. The retained bibliography above is the current source set; unresolved biography and context are stated as gaps rather than padded with low-authority mirrors.

| Audit disposition | Source treatment |
|---|---|
| Hive, PinchukArtCentre, Spilne Art, Berlin Q&A, and Get Bengal endpoints | Omitted after the recorded error responses; no replacement claim or archive snapshot is asserted. |
| Legacy Parks Canada access endpoint | Removed from the work bibliography and replaced by the current official [visitor-guidance page](https://parks.canada.ca/pn-np/ab/banff/visit/parkbus/louise), accessed 8 August 2026. |
| Shape of Pepe / Priyanka site | Omitted after DNS failure; the artist note remains evidence-proportionate to the Farcaster and interview sources. |
| Twstalker and mobile.twstalker mirrors | Omitted from Teyhu and Minalisa citations; first-party/platform sources and the signed submissions remain the public basis. |

## Chronology

| Date | Event | Evidence/status |
|---|---|---|
| 1779–1783 | Fort Frederick construction sequence | Institutional site history; context for OUT-004. |
| 13 Aug 1961 / 1990 | Berlin Wall construction and later mural/afterlife contexts | Berlin public sources; context for OUT-005, not exact site identification. |
| 16 Dec 1971 | Bangladesh independence at the end of the Liberation War | Liberation War Museum; historical context for OUT-015. |
| 1867–2015 | RAW-Gelände railway origin, shutdown, cultural use, and later ownership transition | RAW official history; context for OUT-009. |
| 1944 | San Roque dam phase cited in public technical records | Narrow context for OUT-014; operational claim remains under review. |
| 2011 | Artist-submitted date for OUT-005 and OUT-009 | Submission claims; exact site/provenance review remains open. |
| 2017 | Artist-submitted date for OUT-008 | Submission claim; drone permissions and facility identity unresolved. |
| 2020 | Artist-submitted dates for OUT-006 and OUT-015 | Submission claims; OUT-004 conflicts between 2020 and 2021. |
| 2023 | Artist-submitted date for OUT-003 | Submission claim; exact Kayseri site unresolved. |
| 2024 | Artist-submitted date for OUT-007 | Submission claim; Moraine Lake policy context independently supported. |
| 16 Apr 2020 | Artist-submitted creation date for OUT-006 | Submission claim; project context corroborated publicly. |
| 5 Jul 2026 | Artist-submitted date for OUT-011 | Submission claim; subject/venue permissions unresolved. |
| 18 May 2026 | Artist-submitted date for OUT-013 | Submission claim; workflow and staging unresolved. |
| 12 May 2026 | Artist-submitted date for OUT-014 | Submission claim; exact viewpoint/operation unresolved. |
| 1 Aug 2026 | Retained program/outcome observation | Sixteen selected outcomes, all `selected_unminted`; no acquisition/accession evidence. |
| 8 Aug 2026 | WP-4 public research and image review | This corpus build; sources, biographies, captions, media joins, rights gaps, and correspondence register added as Markdown content. |

## Source gaps requiring artist or registrar action

The major gaps are exact site/date/metadata confirmation; artist authority and preferred credit; executed CC0 instruments; depicted-person, minor, nude, passport, and sensitive-biography consents; graffiti/poster/site/miniature third-party rights; source-file and layered-work retention; and any future mint, purchase, title, custody, preservation, or accession evidence. The registrar work queue turns these gaps into questions without publishing private contact details.
