# Authority of Wave decisions in the registry

Contributor: maxand98. Date: 2 January 2027. Status: community contribution for review.
Issue: [#198](https://github.com/6529-Collections/6529networkmuseum/issues/198). Based on Museum commit `ba75e938`.

## Previous and proposed mapping

The registry builder set `body.authority` on each Wave decision to the first governance record in the Museum record's `references`. That list contains related records. In the [PRV_DECISION definition](https://github.com/6529-Collections/6529-provenance-app/blob/main/profile/docs/families/PRV_DECISION.md), `authority` is optional and names the policy or mandate the decision rests on.

Following [the maintainer's recommendation](https://github.com/6529-Collections/6529networkmuseum/issues/198#issuecomment-8287009342), the builder now omits `body.authority` for Wave decisions and keeps the references in `ext.6529networkmuseum.references`. The source records in `records/governance/` are unchanged. The historical copies in `tools/registry-release/museum-b3r6/` are unchanged.

## Evidence

On 2 January 2027, the Ethereum mainnet registry `eip155:1:0x03412407fb9b9c38ffba1046712a6d8cd9d52707` held one sealed release at finalized block 26,762,541 (hash `0x64b6bc9cf9d75d44c995c51fb45d47fbba66760e222a3333505d9837ff53041f`). The keccak256 hash of a local copy of its release 1 manifest matches the manifest hash stored by the registry. All 20 Wave decision payloads fetched from the 6529 IPFS gateway match the CIDs and digests in that manifest.

Of these 20 decisions, 18 have an authority taken from the first governance reference. In four of them, the referenced decision took effect after the decision that cites it. `6529NM-GOV-1052604` and `6529NM-GOV-1052812` name each other.

Also on 2 January 2027, I read all 20 proposals from the public 6529 API. All 38 text parts match copies already stored in the Museum's evidence. The CryptoPunks proposal, `6529NM-GOV-1052437`, does not name the later collecting policy that its published record gives as authority.

The proposal for Themes and Variations #210, `6529NM-GOV-1296797`, says that if the proposal clears the vote, "the Museum may proceed under its adopted Art Blocks and Donation Acceptance policies". Those policies describe how the Museum proceeds after the vote. The published record names the Art Blocks preapproval, `6529NM-GOV-1052156`, as its authority. With this change that field is also omitted, and both references remain.

## Comparison

I ran the old and new `wave_decision` methods on the 20 Museum governance records, with stand-ins for the other builder methods. The old method reproduces the authority in each published record. In each of the 18 changed records, removing `body.authority` is the only difference between the old and new output. The two records without published authority are unchanged.

| Decision | Authority in mainnet release 1 | Decision time (UTC) | Authority took effect later | Published payload SHA-256 |
| --- | --- | --- | --- | --- |
| `6529NM-GOV-1052148` | `6529NM-GOV-1052604` | 2026-06-05T02:10:15.875Z | yes | `27c35da2b8192723083bdfa4ef56264fb88718195570cf5419ae703b7b1760b7` |
| `6529NM-GOV-1052156` | `6529NM-GOV-1052604` | 2026-06-05T05:25:15.304Z | no | `1054bc7522ab07454145acac26a733dd3e66fa608449392fe27ae1d328b0ff61` |
| `6529NM-GOV-1052401` | `6529NM-GOV-1052604` | 2026-06-04T15:44:15.789Z | yes | `f4f9f145be135e9028edcf2c81e3f61013d4ad01449d9eef8909a7493e5e6371` |
| `6529NM-GOV-1052437` | `6529NM-GOV-1052604` | 2026-06-04T11:50:19.818Z | yes | `4da7e2ba6b7c2fc66b1001df46eb483e11e6519d2bf11d085eb9cb2ee8f8ad57` |
| `6529NM-GOV-1052604` | `6529NM-GOV-1052812` | 2026-06-05T02:46:14.156Z | yes | `55d448ab18331aabf176bc22e402ec88543c8be600ae4269fc4788e24697ce8b` |
| `6529NM-GOV-1052714` | `6529NM-GOV-1052604` | 2026-12-07T22:05:34.254Z | no | `6be30d44d33bb4dcffb356653f4374146e9cd38f5faa798caa233a46928b5d65` |
| `6529NM-GOV-1052812` | `6529NM-GOV-1052604` | 2026-06-05T03:56:15.259Z | no | `5f709c4e3fdedcb92d46146cbd586c7c46dacfd2c77ce70307f83456c033130a` |
| `6529NM-GOV-1069256` | `6529NM-GOV-1052604` | 2026-08-10T03:30:07.380Z | no | `314bb8cdd7bf7095438c2d0e3694bb3559ae788694f9a3259ba37b5660267588` |
| `6529NM-GOV-1276093` | `6529NM-GOV-1052604` | 2026-08-08T09:51:10.179Z | no | `0719a08c4aa9429a3e64eb382315e4839b76e9eaf0a0b42f5595a99a5071684f` |
| `6529NM-GOV-1282091` | `6529NM-GOV-1052812` | 2026-08-10T09:55:07.644Z | no | `f7933ad3d69b2dba8ec9d8b4116fbfa99a9ad6dfc99dde153afd8ca90fc6ca66` |
| `6529NM-GOV-1282949` | `6529NM-GOV-1052604` | 2026-08-11T09:03:09.156Z | no | `8b5eefbf495a86b3edb49db7d68f6335b6bd2c6cc649b56c18fb5b971a315b39` |
| `6529NM-GOV-1296797` | `6529NM-GOV-1052156` | 2026-08-15T09:40:04.359Z | no | `18caac56d75f8f585a47bab2032c3b26d2cc2faade92f8aec43ea00ebf9f641d` |
| `6529NM-GOV-1310268` | `6529NM-GOV-1052604` | 2026-08-21T21:42:09.935Z | no | `70543154b54a6e343d73073f5b3a8dbab25ecfc0c2db72f05f98cb45ce09fb2e` |
| `6529NM-GOV-1336667` | `6529NM-GOV-1052604` | 2026-08-27T18:30:18.491Z | no | `dfc25be1fd5e470a3ab9ed62379309f7d1d307c1124de06809e648c74471b9f1` |
| `6529NM-GOV-1344468` | `6529NM-GOV-1052604` | 2026-08-30T14:50:07.040Z | no | `fd0f263e50bec791cc8041dd0bbc358fa00b526ecd49713e64bcae7546bb4fdb` |
| `6529NM-GOV-1400081` | none | 2026-09-16T16:00:00.000Z | no | `68ed6bd02a2a389e92aee57cae238517ca67aee24e3c83b205ccb37839b6276f` |
| `6529NM-GOV-1430698` | `6529NM-GOV-1052401` | 2026-09-18T16:00:00.000Z | no | `b91ac82f9801f867fa51d0588b9d1bc88dbae4ec160adeaa736c39179ec193f3` |
| `6529NM-GOV-1623969` | `6529NM-GOV-1052604` | 2026-11-06T11:21:57.560Z | no | `18d0f55b4a1986f181fe906968e73b58f060e3f7f4fd048be196498921c373f3` |
| `6529NM-GOV-1661405` | `6529NM-GOV-1052604` | 2026-11-16T17:44:57.534Z | no | `a2259a4299a34bb12fe6f33d2bb5906fd91f3cda96fff2794204a7998c918f6d` |
| `6529NM-GOV-943899` | none | 2026-05-06T16:00:00.000Z | no | `4a1fc4b5ff7015755758a2662d1c095edbd08b1125bc90ed6a37da312600f431` |

## Remaining questions

The published release 1 remains on the registry until the Museum publishes new versions. Each changed subject needs a reason in the next release's reasons file. Maintainers decide whether to publish a corrected version.

The Museum's governance records have no separate field that names the supporting mandate. If maintainers identify a mandate for a particular Wave decision, the builder needs an explicit way to read it.

`museum-b3r17/review_checks.py` rejects a removed body field when its Museum source has not changed. Most of these governance records have not changed since that check's baseline, so the review check now accepts this specific removal when the references remain.
