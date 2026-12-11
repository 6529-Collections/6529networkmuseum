"""Curated tables: routes, artist attributions, membership citations.
Every entry carries its source. Status words: PROVEN / INFERRED / UNKNOWN."""
SNAP = 'https://snapshot.org/#/rawdao.eth/proposal/'
FW = {
 'FP_INCUB': 'Fingerprints Snapshot "RAW DAO Incubation Proposal" (7 Oct 2021, id QmPjqdJMGBUAVG9khaXjmt17kMfJTUEguFrhj2yz3Rh3jk): scores Option 1 0 / Option 2 25,002 / Option 3 1,227,896 / Option 4 35,000 / Option 5 1,770,567; 45 voters; its text names Twin Flames #49 as the founding piece (notes/public/FINDINGS.md P3)',
 'A08': 'A08 Curation Committee Internal Regiment (19-24 Jan 2022, ' + SNAP + '0x0b7e56a939ec50a9a1e6a52dd06521b8c1f5caebb33dc11582340c3fe7922bec): 42,942.50 For / 9,750.97 Against / 0 Abstain, 45 voters; text opens "We have just completed the tenure of our first curation committee"',
 'A09': 'A09 Curation Committee Formation 2022-01 (19-24 Jan 2022, ' + SNAP + '0x13889ea2cdcff745440aac8a7491b74bdab76be23ffa6e7ba0ac1e17abc07e43): 22,917.50 For / 9,000.97 Against / 21,255.00 Abstain, 46 voters; budget 100 ETH, tenure 2 months',
 'A10': 'A10 Community Curation Proposal (31 Jan-4 Feb 2022, ' + SNAP + '0xe6edac623adb7d5548b5e755f4cb53e1a4e4b300771b976b507c5b523ba38659): 51,511.44 For / 750.00 Against / 500.00 Abstain, 52 voters',
 'A16': 'A16 Update to the Community Curation System (7-14 Apr 2022, ' + SNAP + '0x4eb7766e68116f0d184e6a5bcbc18bc7ffba74fdc5050928ffb6cd089cfd4507): 32,192.91 For / 1,000.00 Against / 500.00 Abstain, 27 voters',
 'A19': 'A19 Update to the Curation System (16-23 Jun 2022, ' + SNAP + '0x59e0a450f59ed564d147f24be7fbd9e403ebcd5b9b0944ba3bb7c4dfdb40635e): 26,867.19 For / 0 Against / 1,500.00 Abstain, 32 voters; text: committee guidelines suspended indefinitely, Ad Hoc curation defined',
 'A14A15': 'A14 (' + SNAP + '0x852d76a54c...) 39,450 yes / 0 no, 35 voters, and A15 (' + SNAP + '0xbd4db353bd...) 36,700 yes / 0 no, 34 voters, both 27 Mar 2022, "Vote to receive gift of dt luiz" parts 1 and 2',
}
ROUTES = {
 'FOUND_TF49':  'Founding deposit (14 Oct 2021): Twin Flames #49 contributed by Fingerprints DAO members',
 'FOUND_OWNER': 'Deposit by a Safe owner (no vote on record)',
 'PREDAO':      'Pre-DAO launch: THE AFRONAUTS (Oct 2021)',
 'CC_FIRST':    'First Curation Committee window (Dec 2021 - Jan 2022)',
 'CC_2022_01':  'Curation Committee 2022-01 (formed by Snapshot A09; 100 ETH, 2 months)',
 'CS_S1':       'Community Curation, first season (March 2022 season)',
 'CS_APR':      'Community Curation, April season (acquisitions announced 11 May 2022)',
 'CS_S3':       'Community Curation Season 3 (April/22 thread)',
 'CS_S4':       'Community Curation Season 4 (June/22 thread)',
 'CS_S5':       'Community Curation Season 5 (July/22 thread)',
 'CS_S6':       'Community Curation Season 6 (August/22 thread)',
 'CS_S7':       'Community Curation Season 7 (September/22 thread)',
 'ADHOC_QUANTUM': 'Ad hoc acquisition: Quantum Art Season 1 pass (bought from member homerfan33)',
 'ADHOC_MAGNUM':  'Ad hoc acquisition: Magnum Photos 75',
 'ADHOC_FELLOW':  'Ad hoc acquisition: Fellowship 137 Collection',
 'DONATION_DTLUIZ': 'Donation by DT Luiz (Snapshot A14/A15 vote to receive the gift)',
 'DONATION_DAMICO': "Donation by Henrique D'Amico (Mirror \"RAW Data\", 6 Jul 2022)",
 'GIFT':        'Gift announced by RAW on X',
 'AIRDROP_ARTIST': 'Airdrop or mint to the Safe by the artist or platform (not a purchase)',
 'MINT_6529':   '6529 mint or airdrop to the Safe',
 'UNCLEAR':     'Unclear: no payment found, no announcement found',
 'NOT_RAW':     'Not RAW: never in the Main Vault (acquired by the Assembly wallet; delivered to the museum 29 Nov 2026)',
}
S = {}
def add(prefixes, route, status, source, vote, fw):
    for p in prefixes.split():
        S['0x'+p] = (route, status, source, vote, fw)
add('dba7dcbc', 'FOUND_OWNER', 'INFERRED', 'Sender 0xDbA7Dc is an owner of the Main Vault Safe (notes/onchain/safes.json). No public record names this transfer.', 'none', 'FP_INCUB')
add('cb269f33', 'PREDAO', 'PROVEN', 'RAW on X, 2 Nov 2021, "THE AFRONAUTS is SOLD OUT" (https://twitter.com/theRAWdao/status/1455643546153852945), described as RAW\'s "first soft launch of a project, pre-formation of the DAO" (notes/public/FINDINGS.md); Mirror 17 Aug 2022: "the first artist that RAW brought to the NFT space with her series THE AFRONAUTS". The register finds no ETH payment for the five tokens.', 'none', None)
FIRST = ('1632608d cf24ac5b 66a31e7e 3d66c6ba 525679a6 ef0b5449 771f2e7d f4893670 7fc6b439 7b63f487 d2ea4eb7 8389ca3e ad802a69 91d7d923 d5e8cb9a 16c22c89 dfda93d7')
add(FIRST, 'CC_FIRST', 'INFERRED', 'INFERRED by date: the Safe paid the seller between 9 Dec 2021 and 23 Dec 2021 (before A09 formed the 2022-01 committee). Snapshot A08 (19 Jan 2022) states "We have just completed the tenure of our first curation committee". No public record lists that committee\'s picks.', 'none', 'A08')
add('5006dc09 5665c2a5 1b672e08 0bc4f582', 'CC_FIRST', 'INFERRED', 'INFERRED by date only (entry in the same Dec 2021 - Jan 2022 window); no payment found, so the route could equally be a donation.', 'none', 'A08')
add('8fe2113f c4f970e0 6a9fda46 bb8ad94e 12983b3c 7b272d15 3a332366', 'CC_2022_01', 'INFERRED', 'INFERRED by date and payer: ETH reached the seller from agent wallet 0x78055C4F (funded by the Safe with 40 ETH on 23 Feb and 40 ETH on 2 Mar 2022) between 23 Feb and 11 Mar 2022, inside the 2-month tenure of the 2022-01 committee (A09). No public record lists its picks.', 'none', 'A09')
add('7ed0b3cc d4da3d8d 25f418f4 8dc81640 eb264ed1', 'CS_S1', 'INFERRED', 'INFERRED by date and payer: agent wallet 0x35DBc695 paid the seller between 28 Mar and 12 Apr 2022. RAW on X, 11 May 2022: "Since March 2022, we\'ve adopted Community Curation as our main mechanism". X 5 Apr 2022: "live members-only curatorial poll to decide which works to acquire from 3 collections" (1511284392261468161). The 26 Jun 2022 site gallery shows the work.', 'discord', 'A10')
add('eee71619 b0c43116 f987f27e', 'CS_APR', 'INFERRED', 'INFERRED by date and payer: agent wallet 0x147DEe2b paid the seller on 3 May 2022. RAW on X, 11 May 2022: "During April\'s curation season we acquired works by @lightchronicler, @ben_zank, and two additional collections" (1524441977768579072). The 26 Jun 2022 site gallery shows the work.', 'discord', 'A10')
add('763372be', 'CS_APR', 'PROVEN', 'RAW on X, 11 May 2022 (1524441977768579072) names Ben Zank among the April season acquisitions; the work is by Ben Zank (museum list-of-works) and agent wallet 0x147DEe2b paid its seller on 3 May 2022.', 'discord', 'A10')
add('13530051 e936f43b 884454a7 a814bb28', 'CS_S3', 'INFERRED', 'INFERRED by nominee match and date: the artist or collection is a named nominee in the forum thread "CC Season 3 (April/22) Nominations Discussion" (topic 17, 12 May 2022; notes/forum/DIGEST.md) and agent wallet 0x8B145840 paid the seller on 2 Jun 2022. The forum records no winner list. The 26 Jun 2022 site gallery shows the work.', 'discord', 'A10')
add('2a970d0d 6cbfda28 0125f2d7', 'CS_S4', 'INFERRED', 'INFERRED by nominee match and date: named nominee in "CC Season 4 (June/22)" (topic 46, 3 Jun 2022); agent wallet 0x41f02460 paid the seller 27 Jun - 5 Jul 2022. No winner list is preserved.', 'discord', 'A10')
add('aa367753 de1fdb5e e53b43c5', 'CS_S5', 'INFERRED', 'INFERRED by nominee match and date: named nominee in "CC Season 5 (July/22)" (topic 54, 14 Jul 2022); a Disperse call from agent wallet 0x5b7B7175 paid the seller on 9 Aug 2022. Assembly congratulated RAW on acquiring Centralia #7 on 31 Aug 2022 (notes/public/assembly-announcements.md).', 'discord', 'A19')
add('bb704fc8 c2ef05f9 4999a273', 'CS_S6', 'INFERRED', 'INFERRED by nominee match and date: named in "CC Season 6 (August/22)" (topic 57, 10 Aug 2022); the Safe paid the seller on 6 Sep 2022.', 'discord', 'A19')
add('2ac14053', 'CS_S7', 'INFERRED', 'INFERRED by nominee match and date: "North Korea" is a nominee in "CC Season 7 (September/22)" (topic 58, 13 Sep 2022); the Safe paid the seller 1.5 ETH on 28 Sep 2022; the token reached the Safe on 7 Nov 2022.', 'discord', 'A19')
add('9f203c4d', 'ADHOC_QUANTUM', 'PROVEN', 'Mirror (RAW Reflections), 1 Sep 2022: the Season 1 pass "bought from DAO member homerfan33" as an "Ad hoc acquisition"; X 1565381069104463873. Mirror dates it June 2022; the chain shows the 41 ETH payment and the 12 tokens on 30 May 2022.', 'discord', 'A19')
add('f4b5de22', 'ADHOC_MAGNUM', 'PROVEN', 'Mirror 17 Aug 2022 "RAW Welcomes Magnum Photos to NFTs" (ad hoc acquisition); RAW on X, 19 Jul 2022 (1549504866187415552) lists the five works.', 'discord', 'A19')
add('b691897f 56282950', 'ADHOC_FELLOW', 'PROVEN', 'RAW on X, 18 Aug 2022 (1560401655090356224): "Fellowship 137 Collection (ad hoc)", Crewdson Untitled 2002 "set of 5 = final + 4 studies", two Bourdin, two Meyerowitz.', 'discord', 'A19')
add('5a6a2f4c', 'DONATION_DTLUIZ', 'PROVEN', 'RAW on X, 4 Apr 2022 (1511064292392677377): @luizgram "I\'ve just completed the transaction donating Twin Flames #57 + five Carpoolers (6,10,12,38,49)"; Snapshot A14/A15 voted to receive the gift on 27 Mar 2022. The chain sender 0x5A6a2f4C carries no label, so the link between that wallet and DT Luiz is INFERRED (same day, same token).', 'vote', 'A14A15')
add('0bc4f582', 'DONATION_DTLUIZ', 'PROVEN', 'same X post as Twin Flames #57; the five Carpoolers are named by number (6, 10, 12, 38, 49). The chain sender 0x0BC4f582 carries no label; sender-to-DT-Luiz link INFERRED (same day, same tokens).', 'vote', 'A14A15')
add('c8a803ea', 'GIFT', 'PROVEN', 'RAW on X, 5 Jul 2022 (1544341126668230656): "gift from @ben_zank (editioned photograph)". The sender wallet is not labelled.', 'none', None)
add('533a6c87', 'GIFT', 'PROVEN', 'RAW on X, 9 Jul 2022 (1545680831351787521): gift from @Mehdi_Nazeri88. The token is dated the same day; its photographer is not named on the token.', 'none', None)
add('8611abf2', 'UNCLEAR', 'UNKNOWN', 'No payment, no announcement and no nominee match found for Small Set (Ryan Struck).', 'none', None)
add('e9be4d7d', 'UNCLEAR', 'UNKNOWN', 'A gm NFT; no payment, no announcement found.', 'none', None)
add('e052113b', 'AIRDROP_ARTIST', 'PROVEN', 'RAW on X, 7 Sep 2022 (1567325129331318784): a Strong Hair piece and an "airdrop from ANDROMEDA OF AETHIOPIA VOL II (@yatreda)".', 'none', None)
add('3d1df783', 'UNCLEAR', 'UNKNOWN', 'A second Caitlin Cronenberg work (The Endings 431) arrived 2 Sep 2022 from a wallet that was not paid; no announcement found.', 'none', None)
add('164c3df0', 'UNCLEAR', 'UNKNOWN', 'Sender 0x164C3DF0 received RAW compensation payments in 2022 (a Disperse recipient); the token itself has no payment or announcement.', 'none', None)
add('448cea2b', 'UNCLEAR', 'UNKNOWN', 'Larva Lads and y00ts tokens arrived 12 Aug 2023 from an unpaid wallet; not photography; no announcement found.', 'none', None)
AG = 'These two tokens came from agent wallet 0x41f02460, funded by the Safe with 5 ETH on 27 Jun 2022, which paid three Season 4 sellers and returned 0.4796 ETH to the Safe on 26 Jul 2022 (the day it delivered these two). About 0.02 ETH of its funding is unaccounted for, so they may be a donation by the agent address or paid from its own funds; the record does not say.'
add('41f02460', 'UNCLEAR', 'UNKNOWN', AG, 'none', None)
add('00000000', 'MINT_6529', 'INFERRED', 'Mint or airdrop from the zero address to the Safe.', 'none', None)
RO = {
 0: ('FOUND_OWNER', 'INFERRED', 'Same sender (Safe owner 0xDbA7Dc) and same day as the founding Twin Flames #49 deposit; no public record names this ENS name.', 'none', 'FP_INCUB'),
 1: ('FOUND_TF49', 'PROVEN', 'Fingerprints Snapshot incubation proposal: "A couple members from Fingerprints will contribute the founding piece Twin Flames #49" (notes/public/FINDINGS.md P3); RAW Mirror "Launching RAW DAO" 12 Nov 2021. Sender 0xDbA7Dc is a Main Vault Safe owner. Identification of the token (contract named "Justin Aversano", token 0) is INFERRED from the date, the sender and the exit to the PartyBid/Zora address.', 'vote', 'FP_INCUB'),
 7: ('FOUND_OWNER', 'INFERRED', 'Safe owner 0xDbA7Dc sent it on 15 Nov 2021. X (9 Apr 2022, 1512765433702756353): Amy Elkins "Anxious Pleasures" sits "right next to our Twin Flames". No record of a vote or a payment.', 'none', None),
 14: ('FOUND_OWNER', 'INFERRED', 'Sent by 0x5C2a00d4, an owner of the Finance and OPEX Safes, on 20 Dec 2021; no payment found; no public record.', 'none', None),
 15: ('FOUND_OWNER', 'INFERRED', 'Sent by 0x5C2a00d4, an owner of the Finance and OPEX Safes, on 20 Dec 2021; no payment found; no public record.', 'none', None),
 20: ('DONATION_DAMICO', 'PROVEN', "Mirror \"RAW Data\", 6 Jul 2022 (notes/public/FINDINGS.md): \"September 20: Set 1 #1\" by Carlo Van de Roer, won at auction 23 Sep 2021 by founding member Henrique D'Amico and donated to RAW. The chain sender is 0x5C2a00d4 (Finance/OPEX Safe owner); that this wallet is D'Amico is not stated anywhere.", 'none', None),
 21: ('CC_FIRST', 'INFERRED', 'INFERRED by date only (20 Dec 2021, same day as the first-wave payments); no payment found.', 'none', 'A08'),
 25: ('CC_FIRST', 'INFERRED', 'INFERRED by date and payer: the Safe paid the seller 3.0 ETH on 21 Dec 2021.', 'none', 'A08'),
 26: ('UNCLEAR', 'UNKNOWN', 'Sender 0x0BC4f582 (also the sender of the five Carpoolers donated in April 2022) sent it on 22 Dec 2021; no payment found.', 'none', None),
 44: ('UNCLEAR', 'UNKNOWN', 'A gm NFT dated 29 Jan 2022; sender unpaid; no announcement.', 'none', None),
 102: ('FOUND_OWNER', 'INFERRED', 'ENS name delivered 19 May 2022; sender 0x1506EC8A unpaid; the first ENS name left the Safe on 17 May 2022 to the A08/A09/A10 author wallet 0x586Bc439. No public record.', 'none', None),
 104: ('ADHOC_QUANTUM', 'PROVEN', 'Mirror 1 Sep 2022: the Season 1 pass includes "Mercedes Jelinek - Miscommunicated Secrets"; this token arrived in the same 12-token delivery.', 'discord', 'A19'),
 122: ('CS_S4', 'INFERRED', 'INFERRED by nominee match and date: NEWSSTANDS is a named nominee in CC Season 4 (topic 46) and agent wallet 0x41f02460 paid its seller 0.5 ETH on 27 Jun 2022. The token was delivered 6 Jul 2022.', 'discord', 'A10'),
 131: ('UNCLEAR', 'UNKNOWN', AG, 'none', None),
 132: ('UNCLEAR', 'UNKNOWN', AG, 'none', None),
 158: ('MINT_6529', 'INFERRED', 'Mint of a 6529 MEMES card (Meme 2, Season 1, Card 4) from the zero address to the Safe; the artist field says "6529 Collections".', 'none', None),
 159: ('AIRDROP_ARTIST', 'INFERRED', 'Minted from the zero address on the QuantumUnlocked contract on 25 Jan 2023; no payment; no announcement.', 'none', None),
 160: ('AIRDROP_ARTIST', 'INFERRED', 'Minted from the zero address on 27 Jan 2023 (Amanda Lopez, Pasado, Presente, Futuro); no payment; no announcement.', 'none', None),
 162: ('MINT_6529', 'INFERRED', 'Mint of a 6529 Meme Lab token from the zero address to the Safe on 18 Mar 2023; the artist field says "6529 Collections".', 'none', None),
 166: ('AIRDROP_ARTIST', 'INFERRED', 'Minted from the zero address on 23 Dec 2023 (Newsstand 068, Trevor Traynor); no payment; no announcement.', 'none', None),
}
ART = {
 1:  ('Justin Aversano', 'INFERRED', 'contract is named "Justin Aversano", token 0; RAW founding piece Twin Flames #49 "Alyson and Courtney Aliano"'),
 9:  ('Isaac Wright', 'PROVEN', 'token description: "Thin Line  Artist: Isaac Wright"'),
 20: ('Carlo Van de Roer', 'PROVEN', 'Mirror "RAW Data" 6 Jul 2022 (notes/public/FINDINGS.md): "September 20: Set 1 #1" by Carlo Van de Roer'),
 21: ('UNKNOWN', 'UNKNOWN', 'the token description names only the sitter Carlo McCormick; no photographer named'),
 25: ('UNKNOWN', 'UNKNOWN', 'SuperRare token; the description names no artist'),
 26: ('Robin Friend', 'INFERRED', 'series Bastard Countryside, same series as the museum-catalogued Bastard Countryside #13 Skull attributed to Robin Friend'),
 44: ('UNKNOWN', 'UNKNOWN', 'gm NFT; no artist named'),
 45: ("Summer Wagner", 'INFERRED', "series Druid's Prayer; #1 and #2 are attributed to Summer Wagner in the museum catalogue"),
 79: ('Alejandro Cartagena', 'INFERRED', 'series Carpoolers (token description: laborers in Mexico photographed from an overpass, Monterrey); the token does not name its artist'),
 80: ('Alejandro Cartagena', 'INFERRED', 'series Carpoolers'),
 81: ('Alejandro Cartagena', 'INFERRED', 'series Carpoolers'),
 82: ('Alejandro Cartagena', 'INFERRED', 'series Carpoolers'),
 83: ('Alejandro Cartagena', 'INFERRED', 'series Carpoolers'),
 84: ('Justin Aversano', 'PROVEN', 'token description: "Artist: Justin Aversano"'),
 104: ('Mercedes Jelinek', 'PROVEN', 'RAW Mirror 1 Sep 2022 lists "Mercedes Jelinek - Miscommunicated Secrets" in the Season 1 pass'),
 122: ('Trevor Traynor', 'PROVEN', 'token description: "minted on the blockchain by Trevor Traynor"'),
 125: ('UNKNOWN', 'UNKNOWN', 'the token does not name its photographer; RAW named Mehdi Nazeri only as the donor'),
 131: ('n/a (Quantum Space LA key, not a photograph)', 'PROVEN', 'token description: Quantum Space LA community hub key'),
 132: ('Justin Aversano', 'PROVEN', 'token description: "Quantum and Justin Aversano unveil a collection of 1000 unseen outtakes"'),
 133: ('Roe Ethridge', 'PROVEN', 'token description: "Roe Ethridge and Zome.art present 22 Pigeons"'),
 134: ('Alessandra Sanguinetti', 'PROVEN', 'token description: "Belinda and Rosita by Alessandra Sanguinetti"'),
 158: ('6529 Collections (MEMES card)', 'PROVEN', 'artist field of the token metadata'),
 159: ('UNKNOWN', 'UNKNOWN', 'token description names no artist'),
 161: ('UNKNOWN', 'UNKNOWN', 'token description "newsstands.xyz reimagined"; no artist named'),
 162: ('6529 Collections (Meme Lab)', 'PROVEN', 'artist field of the token metadata'),
 163: ('UNKNOWN', 'UNKNOWN', 'Larva Lads collection; no individual artist named'),
 164: ('UNKNOWN', 'UNKNOWN', 'y00ts Yacht Club collection; no individual artist named'),
 0:  ('n/a (ENS name)', 'PROVEN', 'Ethereum Name Service token'),
 102: ('n/a (ENS name)', 'PROVEN', 'Ethereum Name Service token'),
}
TITLE = {
 0: 'ENS name (token known by label hash only)',
 1: 'Twin Flames #49 "Alyson and Courtney Aliano" (token 0; metadata blank)',
 102: 'ENS name (token known by label hash only)',
}
MY = {
 'Justin Aversano': 'founding artist: Fingerprints text quoted in notes/forum/DIGEST.md ("founding members include ... Justin Aversano, Alejandro Cartagena, Michelle Viljoen") and Mirror "RAW Data" 6 Jul 2022 (notes/public/FINDINGS.md)',
 'Alejandro Cartagena': 'founding artist (same sources); curated Magnum 75 for RAW (notes/public/FINDINGS.md); alejandrocartagena.eth voted on A08 and A09',
 'Michelle Viljoen': 'founding artist (Fingerprints text quoted in notes/forum/DIGEST.md; Mirror "RAW Data" 6 Jul 2022)',
 'Carlo Van de Roer': 'founding artist: Mirror "RAW Data" 6 Jul 2022 (notes/public/FINDINGS.md); forum handle carlovanderoer',
 'Chadwick Tyler': 'founding artist: Mirror "RAW Data" 6 Jul 2022 (notes/public/FINDINGS.md); Fellowship founder, "all RAW DAO key members" (X 1560401655090356224)',
 'Claudia Pawlak': 'founding artist and logo-mock member (Mirror 19 Jul 2022); claudiapawlak.eth voted on A19',
 'Omar Z. Robles': 'RAW on X, 21 Apr 2022 (1516542161759744002): "one of our Founding Artists"',
 'Shane Lavalette': 'RAW on X, 14 Jun 2022 (1535003728994000897): "founding artist @shanelavalette"; Mirror 19 Jul 2022 lists him among members who made logo mocks',
 'Fernando Gallegos': 'RAW on X, 18 Aug 2022 (1560401655090356224): Fellowship founders "(all RAW DAO key members as well)"',
}
