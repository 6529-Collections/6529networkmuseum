# Assembly metadata status correction (2 Jan 2027)

Contributor maxand98 proposes this correction for [issue #188](https://github.com/6529-Collections/6529networkmuseum/issues/188). It affects 31 works in lot `6529NM.2026.007`: `.011` to `.024` (Foundation, 14) and `.028` to `.044` (Quantum Art, 17).

## Correction

At [288778c9](https://github.com/6529-Collections/6529networkmuseum/tree/288778c9af2dcddd3075a99e6b6855aa0b4d30dd), each work record gave `condition.metadata` as `amber`, while the condition report for the same work gave `assessments.metadata` as `green`. The work records now give `green`. `scripts/build_assembly_objects_o2.py` copies this value from the condition report it builds. The earlier records remain in Git, and the table below lists the content hash of each earlier record.

Both records describe the observations of 29 November 2026. The [accession evidence](../../evidence/assembly-collection-objects-o2/summary.json) shows that the metadata for all 31 works was retrieved from IPFS and matched the harvested copies byte for byte. The [stewardship standard](../../docs/digital-art-stewardship-standard.md#41-component-and-condition-status) defines green as a component that is retrievable, integrity-checked and verified within the stated protocol. It also says that green is a bounded observation, not a promise of permanent availability.

The condition reports still rate the contracts and dependencies amber. The Foundation proxy admin can replace the contract code, and the Quantum Art owner can change the base URI. The work records retain these uncertainties. Other works, including `.045`, are outside this correction and keep their existing ratings.

These 31 work records and their dependent entities and relations were pending independent review. Following the [record version rules](../../docs/catalogue-model.md#record-versions), they are regenerated in place and remain pending review. Their observation dates, title, custody and rights are unchanged. Registry publication is a separate step.

`scripts/validate.py` now compares the shared status fields between each work record and the condition report with the same filename in the same accession lot. Fields that exist only in one of the two records, such as the Casey Reas metadata retrieval field, are not compared.

## Later observations

On 2 January 2027, between 00:02:42 and 00:02:47 UTC, `tokenURI` was read for all 31 works at Ethereum finalized block 26,760,762 (`0xb6bf9d21896f95f3a44fb233b7b791ebf13883e86fb4968cc97718a874294167`) through `https://ethereum-rpc.publicnode.com`. `https://eth.drpc.org` returned the same URIs at that block. The metadata at each URI was fetched through `https://ipfs.filebase.io`.

- Foundation: all 14 token URIs and metadata files are byte-identical to those recorded at accession.
- Quantum Art: all 17 token URIs changed at block 26,662,402 on 19 December 2026 at 05:45:11 UTC. Each of the 17 returned its earlier URI in the preceding block and its current URI in this block. The [transaction](https://etherscan.io/tx/0x76ef7b480b6e0a76fb43ee609e2ceabd508bc4dc2854b68349324c734bd01c2b) to the contract owner `0xc40a8b5a93e7e597b1ee60ac89d1ca0841f43132` contains calls to the Quantum Art contract's `setBaseURI(string)`.
- The 17 new metadata files are also on IPFS. Each differs from its accession copy only in `external_url`, which now links to that work on [Quantum Art's site](https://quantumart.space/c/anxious-pleasures/). Names, descriptions, artist addresses, attributes and image addresses are unchanged. The Museum's accession copies are unchanged.

This correction aligns the dated accession assessments. Whether the current metadata rating should change because a contract can redirect the token URI remains a question for maintainers. Other Assembly works, such as `.045`, rate mutable metadata amber in both records. A separate condition assessment would be needed to replace the 29 November observations with current ones.

## Checks for each work

The previous content hash is the `envelope.contentHash.digest` of the work record before this correction.

| Work | Platform token | Current token URI | Metadata compared with accession | Previous content hash |
| --- | --- | --- | --- | --- |
| [`.011`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.011.json) | Foundation 118019 | `ipfs://QmV5pukEFsbN1etLozYX2WcTyyhpHgqUBG8YiWJvnBsaEF/metadata.json` | Identical | `0x59aca471f3e1b70236c87e0556617b678ceee8890fd056bca0c5ca4777a03f58` |
| [`.012`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.012.json) | Foundation 107673 | `ipfs://Qmevffi2fvixdYgQtNRLmNerSze4wEvdW91o9ANcvuUYVp/metadata.json` | Identical | `0x34fc3f3575501e00bcca9cb67982a06b2ab0ed83a788c879791f760de1c65f8d` |
| [`.013`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.013.json) | Foundation 96688 | `ipfs://QmPP9WBSZQAmbt5YDEog4vJUfGox6Abiqofow4JxHDZpf1/metadata.json` | Identical | `0x6b31823e2cbc8b7a847cb3e4efaa0baa822de249593cfb03efed018d0e676316` |
| [`.014`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.014.json) | Foundation 96686 | `ipfs://QmQCVWWRQWy89CzQvH1X14YtPt6hkaTVLJfJg9eM9cf61c/metadata.json` | Identical | `0xdd0aea9f02a2e7926c6a2d294df4d67b2944c2a59696ca36118ffa108693d887` |
| [`.015`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.015.json) | Foundation 78183 | `ipfs://QmeJE4UsrCY29TSThnqn8LhZYUmJTEe7U92FYphMNUcbsR/metadata.json` | Identical | `0x9768e61954cf016407958b3e1fbcc7449f6e19a39622b28074df5ef03c334c7b` |
| [`.016`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.016.json) | Foundation 77388 | `ipfs://QmSAYYY7EfuyVc5ptfyrq2kg7zdSbW23gDxVjgZ9kPhDvK/metadata.json` | Identical | `0x419f1ba585d7582656514fe592504be8e7f3647f240a425cb44f5ce8cb09a375` |
| [`.017`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.017.json) | Foundation 75801 | `ipfs://QmXXLqHxZf7Xv8CaZdTXr6BMFQnSPo3GTD7YvE8NHTjNbC/metadata.json` | Identical | `0x16ff86f3e2db97344f3a372cbdbe89a5d1fe3647df0b05cc4435a45ae0142217` |
| [`.018`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.018.json) | Foundation 72018 | `ipfs://QmWwrCH5okCKCmQ7H9bZmWPbCscXVMkbJu47DcoUSVZ7TU/metadata.json` | Identical | `0x5d169ea62b8809ca9f30f187565ea8971b383cddec21a534702729204013ce0c` |
| [`.019`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.019.json) | Foundation 71666 | `ipfs://QmYaZaHwKymbHTNWxj65NevfWWgFmu8N9noU4F9RgTARei/metadata.json` | Identical | `0x9fa8f2964ba21c0e1a9202b5b603bf580942652c83824cff95d8e98e86f27856` |
| [`.020`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.020.json) | Foundation 71439 | `ipfs://QmWiR9tvAXUUSL2SK9B8BXAPfbJNSQGetbEVYQCdgdfvYX/metadata.json` | Identical | `0x96c891caf6906afdbbaeeb3b688871339f115973f9e832d4095871b1636b6422` |
| [`.021`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.021.json) | Foundation 65252 | `ipfs://QmYEsuBNcfPHnW8Qw6BLLvaQ9pQMC5MkePw8UECeJsfLQk/metadata.json` | Identical | `0x56b15a1a20ca4c7038ec05d6bc5ce98baa97db613dfe4f00011073dc6ecfd7cc` |
| [`.022`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.022.json) | Foundation 45314 | `ipfs://QmcBBzyNNPxeHfvW4bxjwhLpC83sFgirtYxFs5FoHyiUCd/metadata.json` | Identical | `0x1f659243f617a18fec22c6d5786328d6d57b3afe92c9b65b187973893c1243aa` |
| [`.023`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.023.json) | Foundation 33877 | `ipfs://QmdA2oT48x97LupbPAC82T1wqzKSuwdva5BZeDNdnPL4H3/metadata.json` | Identical | `0xfc6c4a095b4f5223f6d16554cc32490adf9f481cff9c7e863957c88e9ea4cc80` |
| [`.024`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.024.json) | Foundation 24006 | `ipfs://QmbPrpkP47gCBMsCdijt3JZKBzj2zBHH7oKd6gtxAvLMVm/metadata.json` | Identical | `0x0e3f879cdb047c5ed158f19b3d40dc372e6bc0d84d29d47f3673eabfaa5e999f` |
| [`.028`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.028.json) | Quantum Art 150024 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/15/24` | Only `external_url` changed | `0x2c411267174f4bcc31fd2d2a578f2bef6c144f930888053e92f8de4b1a8d3b43` |
| [`.029`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.029.json) | Quantum Art 120042 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/12/42` | Only `external_url` changed | `0x3620b717fe26cc0ffd2f7ded155726b02e7e04c307bee1d0b10878c0576d3a5b` |
| [`.030`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.030.json) | Quantum Art 110044 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/11/44` | Only `external_url` changed | `0x5ff4c60592bc1da11076b062fd2bc26027e911158e6a7f4a46ac1f52fb86e5d2` |
| [`.031`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.031.json) | Quantum Art 110028 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/11/28` | Only `external_url` changed | `0xb9f9b2afb46c72c8a04534cd8ae618cc6007a1df1ee4e30b0a0771a08a10c5e4` |
| [`.032`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.032.json) | Quantum Art 110016 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/11/16` | Only `external_url` changed | `0x17462a8b64aa9a12b3b4a0d8d88140b7aeb3b0421f941feae3117c687cb6848d` |
| [`.033`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.033.json) | Quantum Art 90013 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/9/13` | Only `external_url` changed | `0x53ba917cb6bdd31a3ead3a8adb2b96d70ed1588da23230e9ca0af638d42f5edc` |
| [`.034`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.034.json) | Quantum Art 80053 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/8/53` | Only `external_url` changed | `0xae834d166d790539b41177439daacfeee4a0e86f1293b42496682e04c4ada648` |
| [`.035`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.035.json) | Quantum Art 80041 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/8/41` | Only `external_url` changed | `0x6c5513554522831a2c6cf1449bfa93181a4670639b87aa71d3e11a0be8a056e8` |
| [`.036`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.036.json) | Quantum Art 70032 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/7/32` | Only `external_url` changed | `0x65c154f285934af2d4901dca7ceb2fc589a89fc1cc474eab2ad10b4d37adbe86` |
| [`.037`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.037.json) | Quantum Art 60059 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/6/59` | Only `external_url` changed | `0x1dbf7360817b53b9f2088f9aa380d3567a9e2392f880cdd91481911b85e6915b` |
| [`.038`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.038.json) | Quantum Art 60006 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/6/6` | Only `external_url` changed | `0x44a87c1b5f5b28b6218c79052a61c89b80c92fd91bf933537803151a8ad02a34` |
| [`.039`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.039.json) | Quantum Art 40022 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/4/22` | Only `external_url` changed | `0x53b1c0703717d4f7121af88dfeb2e290970f5eaef7780d6fd9b15517d3ea37be` |
| [`.040`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.040.json) | Quantum Art 30058 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/3/58` | Only `external_url` changed | `0x180f2cb570efe4b0033937a8ec5b290caee8099f64d5f8998bc140602f5d88fc` |
| [`.041`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.041.json) | Quantum Art 20011 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/2/11` | Only `external_url` changed | `0xc7a58892d31cd3e4802f930c6f9b7487e10757c8a03b536101eb6a709b6c1860` |
| [`.042`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.042.json) | Quantum Art 10072 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/1/72` | Only `external_url` changed | `0x6fa46507643b35c9dcd802dc4b8b828a9d9a7a6674be6996db019cbec2a97ac4` |
| [`.043`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.043.json) | Quantum Art 322 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/0/322` | Only `external_url` changed | `0xe78ee00ffc7c9942d289e8cfe2d0712ceb3a31c6958c077ea73421c3f0306130` |
| [`.044`](https://github.com/6529-Collections/6529networkmuseum/blob/288778c9af2dcddd3075a99e6b6855aa0b4d30dd/records/accessions/6529NM.2026.007/objects/6529NM.2026.007.044.json) | Quantum Art 115 | `ipfs://bafybeigqcws67j27mogdutfoveu2jecgt6xr3qutddj7o7w65w3j2chjae/0/115` | Only `external_url` changed | `0x47c88c6c0e5ce15589c890afab3d20d2441c079d6bf9a0c1e40408aa25a9258c` |

## Current Quantum Art metadata hashes

SHA-256 digests of the metadata files retrieved on 2 January 2027.

| Work | SHA-256 |
| --- | --- |
| `.028` | `sha256:f734c748228d93f8ae76a1b0815ada8f37ce360c777212ad84db26e35a54bafc` |
| `.029` | `sha256:d22a5b85d9f38f830aa183341af6f00bbf6d4a57a1bb2b147ba8d33211eac232` |
| `.030` | `sha256:3a6f51f219adb6d7c416eb238f2107d39b4d5b14191ab7ae1d17198b7c785b0c` |
| `.031` | `sha256:a0aa3aa3f1efd2bd702f29f3be57849d353be86bb138520d7dc9976b18d7fca5` |
| `.032` | `sha256:facbff82d97fd4c882f46b625c6abef35272befc0c88b900224b301bedb4bc86` |
| `.033` | `sha256:a5448ce43784134470cc7273b5e0dc6bfa5464e11d8caef31957f98bb19b5dc6` |
| `.034` | `sha256:52d6f8a901500d9aed4475e971d30a679948d79191c7a0569f0b4c8326cc7136` |
| `.035` | `sha256:3dce8e7bf5cabcbc83f8b9144a5008ac286cecabcdef493d62f64bec8264f5bd` |
| `.036` | `sha256:c26fd151c282617703ad5b41b798a95bfd40e74ee3ca97bebb7325eb86203142` |
| `.037` | `sha256:25365ccca4942a91021ee8c1667d1b8f0ad73d75bf1399190ee7a0537b879c06` |
| `.038` | `sha256:80b2af5423e98004c16a59209b85a0ba70850dab9302d450b7ec1754dedfc142` |
| `.039` | `sha256:25d5eff313bd13e227382ad04e6a57bba9021abdfd0f1dab3cd95d7911210af1` |
| `.040` | `sha256:b5a50d672faabbe52daced80a75fc72506c5f8fe9fe41244fac3092063f8933b` |
| `.041` | `sha256:8579462447406a345e7153b7a0e79ff7a9e7421a780903666a5423bda0f79b57` |
| `.042` | `sha256:76bf2430d693215f16cd6077051ec65640abb0b6546dcc9e1f748cb0147a2ef9` |
| `.043` | `sha256:3bad464ab596143d3fb7040a2a26ab5346e71d234f9f7797ac6191d440cf62e0` |
| `.044` | `sha256:d3a471ca68fe4f62fcba6c49b8afec5da9eab2ae7f37e7a5a058b6d10c9e6ffa` |
