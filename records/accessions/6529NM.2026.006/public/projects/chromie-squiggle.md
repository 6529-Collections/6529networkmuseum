# Chromie Squiggle: The Line That Opened Art Blocks

*Chromie Squiggle* is one script, stored on the original Art Blocks contract, that draws a thick coloured line from a 32-byte hash. Ten thousand hashes have given it ten thousand lines. The procedure behind them is the one Art Blocks was built to run: a collector calls the contract, the contract records a hash, and the artist's code draws a work no one has seen before. Most projects on the platform fold that procedure into dense images. The Squiggle shows it almost bare. It is project 0, and a Squiggle became the platform's logo. The Museum's token, #6529, was minted in January 2021, in the last days when anyone could still buy one, and it brings that early history into the Collection.

## The proof of concept

Erick Calderon, who works as Snowfro, did not set out to make the Squiggle as art. He has said that the idea for Art Blocks came to him while he was claiming CryptoPunks in 2017, and that the Squiggle began as its proof of concept: a test of how much variation one algorithm could draw.[^1] Art Blocks' own timeline dates the first squiggle experiments to 2018.[^2] An early printed Squiggle went out in a mailer to about two thousand people, of whom fourteen claimed the digital token that came with it.[^3] Calderon has said that the Squiggle was never meant to launch on Art Blocks at all, until friends told him it had to be project zero, and that he launched the platform expecting nobody to care.[^4]

That history matters for how the work is read. The Squiggle is a demonstration of a mechanism, made by the person building the mechanism, and its subject is the mechanism's range. Calderon came to generative colour from ceramic tile. He has described spending hours arranging colour transitions from twenty-two or so tile colours, which resolve only with the right arrangement and enough distance.[^5] The Squiggle keeps that interest. Its line is a gradient laid along a curve, and the curve is there to carry the gradient's travel.

## Launch day, 27 November 2020

The original Art Blocks contract records the opening in order. On the morning of 27 November 2020, three projects were entered on it: *Chromie Squiggle* as project 0 at 06:20 UTC, priced at 0.035 ETH; DCA's *Genesis* as project 1 at 06:58; and Jeff Davis's *Construction Token* as project 2 at 07:19. The first token the contract ever minted was *Construction Token* #0, at 15:58. *Genesis* #0 followed at 16:10, and *Chromie Squiggle* #0, minted by the project's artist address, at 16:12.[^6] *Construction Token* sold out its 500 at 18:26 and *Genesis* its 512 at 20:30. By midnight 542 Squiggles existed, numbers 0 to 541, minted at 0.035 ETH each to 72 addresses.[^6] The [Day 0 room](/museum/network/series/chromie-squiggle/day-0) sets out those mints one by one.

Calderon had messaged Jeff Davis on Thanksgiving night, and the three projects went live the next day. Of the Squiggle's ten thousand outputs, nine thousand were offered for public minting.[^3] The two smaller editions sold out within hours of their first mints; the Squiggle, twenty times larger, kept minting for seven weeks. Within four weeks about four hundred artists had applied to release work on the platform.[^3]

The order of those first mints is a small fact with a long shadow. Art Blocks' story begins with the Squiggle as project 0, and the number is right: the Squiggle was the first project entered on the contract. But the first token the contract minted was a *Construction Token*, and the platform opened as three projects by three artists. The Squiggle's place at the origin rests on its number and its authorship. It was the project of the person who built the platform, and the one that showed the platform's procedure most plainly.

## From hash to line

The script is 5,519 characters of JavaScript written for p5.js, stored on the contract and locked there.[^7] p5.js grew out of Processing, the programming environment that began with Casey Reas and Ben Fry and was first released in 2001; Lauren McCarthy developed p5.js in 2013 to bring Processing's approach to the browser.[^8] The script reads the token's hash as thirty-two numbers from 0 to 255. The first twenty or so become the heights of control points spaced evenly across the canvas, and p5.js joins them with Catmull-Rom curves, smooth curves that pass through every point. Along each span the script lays down discs of colour, two hundred for most lines, and advances the hue a little with every disc. Other bytes choose the line's starting hue, the direction its colour runs, how fast the colour spreads, and its type: Normal, Ribbed, Bold, Slinky, Pipe or Fuzzy.[^9] The Museum's [study of the script](../chromie-squiggle-project.md) gives each rule byte by byte, and the [script room](/museum/network/series/chromie-squiggle/script) shows the script drawing any token step by step.

Nothing in that list is pictorial in the usual sense. There is no composition apart from the line, and no subject except the line's passage through colour. What the hash decides is a set of tensions: how high the line swings, how fast its colour turns, whether grey interrupts it or a spray of dots dissolves it. A Squiggle with a slow spread holds one colour across most of its length and reads as a single gesture. One with a fast spread wheels through the spectrum and reads as a rainbow pulled into a curve. The Squiggle's variety is the variety of one gesture made under different conditions.

Derek Edwards, writing for Art Blocks in 2025 under the byline Derek Edws, argues that the Squiggle showed that verifiable randomness, which he calls the defining design principle of generative art, could reach collecting as well as making: the buyer's transaction supplies the hash, and no one, artist included, chooses the output. He calls it the definitive instructional work for the world's creative coders.[^10] Its code is short enough to read in one sitting, and the link between a hash and a line can be followed by hand.

The line also moves. The script's own notes say that a click animates it and the space bar changes the background.[^7] A click sets the hue at every point advancing, so the bands of colour travel along the line while its shape holds still; the up and down arrow keys change the speed; the space bar steps the background through eleven greys, from white to black and back.[^11] Calderon has called the click "the little Easter egg that people discover on their own."[^12] He has said that every background grey is an official state of the work, and that his ideal display would be a button on the wall that a visitor presses to set the Squiggle moving.[^13] The still image most people know is one frame of a work that waits to be touched.

## Two phases: the public mint and the reserved Squiggles

The public mint ran for seven weeks. Anyone could call the contract's purchase function for project 0 and pay its price, and the contract recorded a hash that no one chose. Every public mint paid the same price, 0.035 ETH, the price set when the project was entered; #6529 was one of them, minted on 15 January 2021.[^14] The mint ended in a rush. On 16 January, its busiest day, 1,954 Squiggles were minted, numbers 7083 to 9036, and at 21:13 UTC, forty-seven seconds after the last of them, the project's artist address paused public minting. By then 9,037 Squiggles existed, numbers 0 to 9036.[^14] The [mints and traits room](/museum/network/series/chromie-squiggle/numbers) charts those weeks day by day.

The project's description, as the contract and Art Blocks still serve it, says that public minting is permanently paused and that the remaining Squiggles are reserved for manual distribution to collectors and community members.[^15] The contract did not make the pause permanent; it recorded only a pause that the artist could lift. The Museum has found no public statement of his reason. He has said that, after it, he was concerned that someone might break in and mint Squiggles, and that multisignature security followed.[^13] The chain shows the project's artist address passing to a multisignature Safe in August 2021. The remaining 963 Squiggles, numbers 9037 to 9999, were minted in 203 transactions over three and a half years, every one through the address that held the project's artist role at the time: first a wallet, then a multisignature Safe, then a contract.[^16]

Those Squiggles were not offered for sale. Calderon has said that the last mints went to people who had supported Art Blocks, and that there are fewer Squiggles than people who deserve one; in August 2023 he wrote that Squiggle mints were not for sale.[^17] Recipients included artists, collectors, institutions and members of his family.[^18] The last of the ten thousand, #9999, was minted on 21 August 2024 for the Los Angeles County Museum of Art, which catalogues it as *Chromie Squiggle 9,999*, a gift of Erick Calderon.[^19] He has said that #9999 will always be the token minted for LACMA.[^12]

"All 10,000 exist" is true, and it covers two histories. The first 9,037 Squiggles were minted by whoever called the contract and paid the project's price, with hashes no one chose. The other 963 were minted through the artist's address, 153 of them singly in 2021 and most of the rest in batches, for people and institutions he chose. Both carry hashes recorded at their mint, and the script draws both the same way, but they entered the world on different terms: one through a market open to anyone, the other through the artist's own distribution.

## Two vocabularies of traits

Art Blocks publishes nine features for every Squiggle: Type, Height, Segments, Spectrum, Start Color, End Color, Color Spread, Steps Between and Color Direction.[^20] The project script does not output them. Art Blocks computes them off-chain from the values the script reads from each hash. The Museum has reproduced all nine for every one of the ten thousand tokens, ninety thousand values without a mismatch, from the script's own values with fractions rounded down.[^21] The rules show what the names mean. Spectrum is HyperRainbow when the colour spread is 0.5; otherwise a line of two hundred steps is Perfect if its hue count is within one of 255, and Full if it is within five. End Color is a figure calculated from the other values and does not match the last hue the script draws.[^21] Of the ten thousand, 6,331 are Normal, 1,158 Slinky, 1,086 Fuzzy, 785 Ribbed, 455 Bold and 185 Pipe. Of these, 128 are HyperRainbow, whose colour turns ten to a hundred times faster than in other Squiggles.[^22]

Collectors built a second vocabulary on top of the first. A collector known as Von Mises worked out how many distinct hues a Squiggle shows, from its segments, its steps and its colour spread, and found two rare cases: lines whose colour runs once through the script's whole wheel, showing what collectors count as 256 hues, and lines that come close to it. SquiggleDAO, a collectors' group, credits him with the finding and says Snowfro then added them to the metadata. Art Blocks' metadata now names them Perfect Spectrum and Full Spectrum; 23 Squiggles are Perfect and 43 Full.[^23] SquiggleDAO went further. Its Trait Explorer defines dozens of community traits. Day Zero marks the tokens minted on launch day. Harmonic marks a Ribbed line whose grey matches one of the background greys. Ghost marks a pale Ribbed line. Collectors name shapes too: Worm, Loch Ness Monster, M.[^24] Since 2024 the Explorer has shown the artist's traits and the community's in separate modes.[^25] Thirty-seven of SquiggleDAO's names can be stated as rules on the hash, and for all thirty-seven the Museum's count over the ten thousand equals the Explorer's.[^21] The [types room](/museum/network/series/chromie-squiggle/types) shows each type and spectrum, with SquiggleDAO's [names](/museum/network/series/chromie-squiggle/types#names) beside the official ones.

The two vocabularies do different work. The platform's features report what the script was given. The community's names report what collectors learned to see: that a hue count can be exact, that a rib can echo the background, that a line can look like a letter. None of the community terms cites the script's code. The Museum records them as a shared language for looking that grew up around ten thousand versions of one line, and it reports no rarity ranks.

## The Squiggle as emblem

Art Blocks has released hundreds of projects, many far more complex than the Squiggle. A Squiggle is its logo: Calderon chose the most clearly identifiable one, and he has said that he does not own it.[^13] SquiggleDAO started a Squiggle email signature, the SquigSig, and Calderon has given Squiggles to organisations that may keep them as mascots.[^26] He has said that he grew more attached to the work than he felt he should, and that he hopes the Squiggle can become a sign of kindness.[^27] The [Snowfro room](/museum/network/series/chromie-squiggle/snowfro) gathers his published words about it.

Writers have looked for its lineage in modern art. Writing for Sotheby's in 2023, Brian Boucher compared the Squiggle to Roy Lichtenstein's brushstroke paintings, works that turned the most personal mark of Abstract Expressionism into a printed sign; the same comparison comes up in Adam Lindemann's conversation with Derek Schloss.[^28] Like Lichtenstein's brushstroke, the Squiggle is a gesture made impersonal and repeatable. Unlike it, the Squiggle holds the gesture's rule, run again for each collector, so that the impersonal mark is also, each time, a mark no one has seen.

SquiggleDAO says its members gave about 230 Squiggles to its treasury, and that Snowfro minted a Hyper Bold Squiggle, #9139, directly into it; the chain records that mint on 23 April 2021.[^29] The DAO has published a newsletter, *The SquiggleDAO Times*, ran a podcast from 2023 to 2025, and is listed by Art Blocks as a partner.[^30] In July 2024 Squiggle #3650 left the DAO's treasury; the Institute of Contemporary Art, Miami, which accessioned it that year, catalogues it as a gift of the Squiggle Foundation. SquiggleDAO describes itself as the first DAO to give a work of art to a museum.[^31]

Museums have followed. LACMA accessioned #9999 in 2024. The Toledo Museum of Art acquired nine Squiggles in 2025 under one accession number, and in October 2025 the Museum of Modern Art acquired eight, among them one given by SquiggleDAO and one by Mara and Erick Calderon.[^32] A project that began as a test of a mechanism is now in at least four museum collections. The [lore room](/museum/network/series/chromie-squiggle/lore) follows the pause, the DAO and the museums.

## #6529

*Chromie Squiggle #6529* is a Ribbed Squiggle, the type Calderon has called the most symbolic of the six for him.[^13] Its hash gives the line nearly the widest height range the script allows and nineteen segments. It starts the colour at 75 on the script's wheel, a green, and advances it forward by one step for roughly every thirty-four discs.[^33] At every third step the script lays a grey disc, value 85, over the coloured one, so the colour survives only as thin crescents along each grey disc's leading edge. The grey holds most of the line. Colour shows where the grey thins: green in the deep troughs left of centre, cyan and blue in the two tall loops at the right, violet in the last disc at the upper right.[^34]

The ribbing changes the work's temperament. A Normal Squiggle gives its colour freely. A Ribbed one rations it, and the eye reads the colour as something seen through an interruption, like light through slats. In #6529 the grey is a middle value, dark enough to bind the line into one figure and light enough for the arcs to read against it. It is not one of the background greys, so the line never merges with its ground.[^21] When a visitor clicks, the crescents travel along the line while the grey body holds still. The ribbing then works like a shutter, and the colour runs through it.

The token belongs to the first phase. #6529 was minted on 15 January 2021 for 0.035 ETH, by a collector who called the contract thirty-five hours before the public mint closed. The collector then held it for five years and nine months.[^14] It came to the Museum by a route the Squiggle's community made possible. Meme Card #550, proposed by RegularDad and chosen by 81 voters in a Main Stage vote, raised 2.51 ETH from 77 paid editions; MadaCollects added 0.5 ETH.[^35] SquiggleDAO offered to help find a Squiggle and recommended a colourful one, as the type that best stands for the whole collection. On 15 October 2026 it proposed #6529, whose holder it knew: "Imagine the 6529 Museum gets the 6529 Squiggle." Before asking the holder, it asked whether the Museum would ever sell the work and was told it never would.[^36] The holder accepted 3.01 ETH and sent the token directly to the Museum on 19 October 2026, before payment.[^35] The [acquisition room](/museum/network/series/chromie-squiggle/acquisition) follows each step, and the token's own page in the [explorer](/museum/network/series/chromie-squiggle/squiggles/6529) runs the live work.

The number brought the token to the Museum; the script ignores it. What the Museum holds is a public-mint Squiggle from the mint's last days, kept by its minter until it came here, in the type its artist calls the most symbolic.

## One line, held in common

The Squiggle began as a demonstration, and it still demonstrates. Each token shows the whole Art Blocks procedure in the plainest form it has taken: a hash, a script, a line. Around that line grew a market, a gift economy, a community vocabulary and a run of museum holdings. None of them changes what the script draws. They change what the drawing means to the people who keep it. #6529 joins the Collection as one of the ten thousand, chosen by a network for its number and kept for its line.

## Notes

[^1]: Art Blocks, ["A Home for Generative Art"](https://web.archive.org/web/20220326174302/https://medium.com/the-link-art-blocks/a-home-for-generative-art), *The Link*, 10 October 2021; Erick Calderon, interviewed on the [SquiggleDAO Podcast, season 2, episode 8](https://www.buzzsprout.com/2244679/15791550), 23 September 2024, at 10:40; ["An Interview with Snowfro"](https://www.rightclicksave.com/article/an-interview-with-snowfro), *Right Click Save*, 18 July 2022; Art Blocks, ["Art Blocks 3-Year Anniversary Q&A with Snowfro"](https://web.archive.org/web/20240301194124/https://www.artblocks.io/info/spectrum/art-blocks-3-year-anniversary-q-and-a-with-snowfro), 2023.
[^2]: Art Blocks, ["Art Blocks Timeline: From Code to Community"](https://www.artblocks.io/timeline), read 6 December 2026.
[^3]: Art Blocks, "A Home for Generative Art" (note 1).
[^4]: ["Snowfro Speaks: The Art Blocks Founder on His Journey as a Web3 Artist"](https://nftevening.com/snowfro-speaks-the-art-blocks-founder-on-his-journey-as-a-web3-artist/), *NFT Evening*, 5 March 2022.
[^5]: Snowfro, interviewed by Malte Rauch, ["100 Untitled Spaces by Snowfro"](https://www.brightmoments.io/quarterly/snowfro), *Bright Moments Quarterly*, November 2022. Calderon, SquiggleDAO Podcast (note 1), at 03:07, on his work in tile.
[^6]: The Museum's reading of the original Art Blocks contract, `eip155:1:0x059edd72cd353df5106d2b9cc5ab83a52287ac3a`: the `addProject` transactions for projects 0, 1 and 2 and the first mints of each, at blocks 11,341,469 (*Construction Token* #0), 11,341,528 (*Genesis* #0) and 11,341,538 (*Chromie Squiggle* #0); the launch-day mints, read 6 December 2026. Times are UTC.
[^7]: The *Chromie Squiggle* project script and its `scriptJSON` as stored on the Art Blocks contract, which the Museum's technical record of #6529 and its [viewer](ipfs://bafybeiffnn46qaminwytrocqgec653jcousbnqbab6fspolm6ctqjfx57a) hold byte for byte, with p5.js 1.0.0 as Art Blocks stores it on Ethereum.
[^8]: Processing Foundation, ["History"](https://processingfoundation.org/about/history), read 7 December 2026.
[^9]: The project script (note 7). Type is set by bytes 22 to 24 and 31 of the hash, the starting hue by byte 29, the direction by byte 30 and the spread by byte 28.
[^10]: Derek Edwards, ["On Chromie Squiggle"](https://www.artblocks.io/articles/on-chromie-squiggle), Art Blocks, 8 August 2025, published under the byline Derek Edws.
[^11]: The project script (note 7): the space bar moves the background through twenty positions, which give eleven distinct greys from 255 to 0 and back. Toledo Museum of Art, [*Infinite Images: The Art of Algorithms*, label for *Chromie Squiggle #1458*](https://infiniteimages.toledomuseum.org/artwork/chromie-squiggle-1458), for the arrow keys.
[^12]: Erick Calderon, interviewed by Dhyandra Lawson, ["Erick Calderon's Chromie Squiggle 9,999"](https://unframed.lacma.org/2024/08/21/erick-calderon%E2%80%99s-chromie-squiggle-9999), LACMA *Unframed*, 21 August 2024.
[^13]: Calderon, SquiggleDAO Podcast (note 1): the background greys and the controls at 32:38; the contract and the multisignature wallet at 00:55; the logo at 57:33; the Ribbed type at 38:52. LACMA *Unframed* (note 12) for the wall button. The podcast's published transcript is machine-made; the recording is the source.
[^14]: The Museum's reading of the original Art Blocks contract: the mint of token 6529 in transaction `0x321dd57f…`, block 11,658,972, 15 January 2021, 09:50:07 UTC, a call to `purchase(0)` paying 0.035 ETH; the project's paused flag, off at block 11,668,634 and on at block 11,668,635, 16 January 2021, 21:13:03 UTC, with 9,037 tokens minted. The Museum's project facts, read at block 26,574,371. The contract emits no event for a pause; the block is found by reading the flag. The Museum's token set, read from the contract's mint logs, gives the price of every public mint, the mints of 16 January and the forty-seven seconds between the last public mint and the pause.
[^15]: The project description as stored on the Art Blocks contract (`projectDetails(0)`) and served by Art Blocks' [token API for #6529](https://token.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529), read 6 December 2026.
[^16]: The Museum's reading of the 963 mints after the pause, 6 December 2026: 153 single mints in 2021, then batches from a multisignature Safe, and #9999 alone on 21 August 2024.
[^17]: ["Who Are the 81 Recipients of Snowfro's Latest Squiggle Mint?"](https://ca.finance.yahoo.com/news/81-recipients-snowfro-latest-squiggle-205712502.html), *CoinDesk*, 13 July 2023; Erick Calderon (@ArtOnBlockchain), post on X, 29 August 2023, read through X's public embed service.
[^18]: ["Erick Calderon (Snowfro) mints last Chromie Squiggles"](https://themetaversalist.beehiiv.com/p/erick-calderon-snowfro-mints-last-chromie-squiggles), *The Metaversalist*, 1 September 2023.
[^19]: Los Angeles County Museum of Art, [collection record for *Chromie Squiggle 9,999*](https://collections.lacma.org/object/278760), M.2024.109, read 6 December 2026; the mint of token 9999 on 21 August 2024 (note 16). The chain records the mint and a later transfer; LACMA's record is the source for the gift.
[^20]: Art Blocks, [token API for #6529](https://token.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529) and [for #9999](https://token.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/9999); Art Blocks, ["Legacy: Features Script"](https://docs.artblocks.io/legacy/features-script.md), on features computed by its servers.
[^21]: The Museum's cross-check of its token set against Art Blocks' token metadata for all 10,000 tokens and against SquiggleDAO's published counts, 7 December 2026, and its earlier check of nineteen tokens against the project script. End Color equals the start hue plus whole segments times steps divided by the whole spread, modulo 255, rounded down; the last hue drawn on #6529 is about 183, against an End Color of 190. Five Fuzzy lines near 255 hues are Normal in Art Blocks' metadata; SquiggleDAO calls them Full Fuzzy. SquiggleDAO's Twins (342) and Triplets (6) match when the shared "DNA" is every official feature except Type.
[^22]: The Museum's token set: every token's hash and mint read from the contract, with Art Blocks' features. HyperRainbow has a colour spread of 0.5; other Squiggles range from 5 to 50.
[^23]: SquiggleDAO, ["SquiggleDAO Curated Traits"](https://arweave.net/qaiE_UPXnVNyoq10Jf3GArarUclJYrw6WQGhxxT2O94), 18 January 2023 (community source); NiftyFifty, ["Inside the Algorithm: A Journey Through Squiggle Metadata"](https://www.artblocks.io/articles/chromie-squiggle-algorithm-guide), Art Blocks, 18 August 2025 (community writer); counts from the token set (note 22).
[^24]: SquiggleDAO, [Trait Explorer](https://www.squiggledao.com/en/traits-list) and its trait definitions, read 6 December 2026 (community source).
[^25]: SquiggleDAO, ["The SquiggleDAO Times – 015"](https://squiggledao1.substack.com/p/the-squiggledao-times-015), February 2024 (community source).
[^26]: CoinDesk, 13 July 2023 (note 17), on the SquigSig and on Squiggles given to organisations; *NFT Evening* (note 4) calls the Squiggle the platform's de facto logo.
[^27]: LACMA *Unframed* (note 12); *Bright Moments Quarterly* (note 5).
[^28]: Brian Boucher, ["What Is Generative Art? A Quintessentially Modern Art Form"](https://www.sothebys.com/en/articles/generative-art-a-quintessentially-modern-art-form), Sotheby's, 1 June 2023; Adam Lindemann and Derek Schloss, ["Collecting Digital: Derek Schloss on Snowfro"](https://venusovermanhattan.com/digital-items/collecting-digital-derek-schloss-on-snowfro1), Venus Over Manhattan.
[^29]: The mint of token 9139 to the SquiggleDAO treasury (squiggledao.eth), 23 April 2021, block 12,293,692; SquiggleDAO, ["Announcing the SquiggleDAO Treasury Diversification Plan"](https://web.archive.org/web/20230329095812/https://squiggledao.mirror.xyz/s5qbSYLsAfgfzn4xA2nNfiAXhsliYt7PNZ), November 2021 (community source).
[^30]: SquiggleDAO, [*The SquiggleDAO Times*](https://squiggledao1.substack.com/p/the-squiggledao-times-001) and [podcast feed](https://feeds.buzzsprout.com/2244679.rss) (community sources); Art Blocks, ["SquiggleDAO"](https://www.artblocks.io/partners/squiggledao), partner page.
[^31]: Institute of Contemporary Art, Miami, [record for *Chromie Squiggle #3650*](https://web.archive.org/web/20260410124938/https://icamiami.org/artwork/erick-calderon-snowfro-chromie-squiggle-3650/), archived 10 April 2026; the transfer of token 3650 from the SquiggleDAO treasury (squiggledao.eth) on 15 July 2024, block 20,313,727 (read by the Museum); SquiggleDAO, ["About"](https://www.squiggledao.com/en/about) (community source).
[^32]: LACMA (note 19); Toledo Museum of Art, [*Infinite Images*, Chromie Squiggle](https://infiniteimages.toledomuseum.org/collection/chromie-squiggle), 2025.18; Museum of Modern Art, [*Chromie Squiggle #9681*](https://www.moma.org/collection/works/503617), 412–419.2025, acquired 29 October 2025, read from MoMA's published collection data.
[^33]: Art Blocks, token API for #6529 (note 20): Height 3, Segments 19, Start Color 75, Color Spread 33, Color Direction Forward.
[^34]: The Museum's [object entry for #6529](../6529NM.2026.006.01.md), with the project script read with this token's hash: byte 24 is 5, which sets a grey disc every third step, and byte 25, 85, sets the grey.
[^35]: The Museum's [purchase record](../community-funded-acquisition.md) and [sources and chronology](../source-and-chronology.md); punk6529, ["On Squiggle #6529"](https://x.com/punk6529/status/2113955384381583678), thread on X, 24 October 2026.
[^36]: SquiggleDAO, messages in the purchase discussion on 6529.io, 20 September 2026 (drop serial 1453631) and 15 October 2026, the second recorded in [sources and chronology](../source-and-chronology.md); the Museum's [purchase record](../community-funded-acquisition.md) on the replies about selling, which state intent and bind no one.

## Selected bibliography

### Primary and official sources

- Art Blocks. Original contract, `0x059edd72cd353df5106d2b9cc5ab83a52287ac3a`, Ethereum: project 0's script, description, settings and mints.
- Art Blocks. "Chromie Squiggle by Snowfro." https://www.artblocks.io/collection/chromie-squiggle-by-snowfro.
- Art Blocks. "A Home for Generative Art." *The Link*, 10 October 2021.
- Art Blocks. "Art Blocks Timeline: From Code to Community." https://www.artblocks.io/timeline.
- Art Blocks. "Introducing Art Blocks 500." https://www.artblocks.io/articles/art-blocks-500-complete-collection.
- Art Blocks. Token API and "Legacy: Features Script." https://docs.artblocks.io.
- Calderon, Erick. Interview by Dhyandra Lawson. "Erick Calderon's Chromie Squiggle 9,999." LACMA *Unframed*, 21 August 2024.
- Calderon, Erick. Interview. SquiggleDAO Podcast, season 2, episode 8, 23 September 2024.
- Snowfro. Interview by Malte Rauch. "100 Untitled Spaces by Snowfro." *Bright Moments Quarterly*, November 2022.
- "An Interview with Snowfro." *Right Click Save*, 18 July 2022.
- Los Angeles County Museum of Art. *Chromie Squiggle 9,999*, M.2024.109.
- Museum of Modern Art. *Chromie Squiggle*, 412–419.2025.
- Toledo Museum of Art. *Chromie Squiggle*, 2025.18.
- Institute of Contemporary Art, Miami. *Chromie Squiggle #3650*.

### Community sources

- NiftyFifty. "Inside the Algorithm: A Journey Through Squiggle Metadata." Art Blocks, 18 August 2025.
- SquiggleDAO. "SquiggleDAO Curated Traits." 18 January 2023.
- SquiggleDAO. Trait Explorer. https://www.squiggledao.com/en/traits-list.
- SquiggleDAO. *The SquiggleDAO Times*, 2023–2025.
- SquiggleDAO. SquiggleDAO Podcast, 2023–2025.

### Scholarship and criticism

- Boucher, Brian. "What Is Generative Art? A Quintessentially Modern Art Form." Sotheby's, 1 June 2023.
- Edwards, Derek (as Derek Edws). "On Chromie Squiggle." Art Blocks, 8 August 2025.
- Lindemann, Adam, and Derek Schloss. "Collecting Digital: Derek Schloss on Snowfro." Venus Over Manhattan.

### Historical context

- Catmull, Edwin, and Raphael Rom. "A Class of Local Interpolating Splines." In *Computer Aided Geometric Design*, edited by Robert E. Barnhill and Richard F. Riesenfeld, 317–326. New York: Academic Press, 1974.
- Processing Foundation. "History." https://processingfoundation.org/about/history.
- Lichtenstein, Roy. *Brushstrokes*, 1965–1966.

## Revision note

- **1.0.0, 7 December 2026:** Initial series essay. It adds project-level context to the [study of the script](../chromie-squiggle-project.md) and the [object entry](../6529NM.2026.006.01.md), and does not supersede them or the accession records.

---

Published by the 6529 Network Museum, version 1, 7 December 2026. Research to 7 December 2026.
