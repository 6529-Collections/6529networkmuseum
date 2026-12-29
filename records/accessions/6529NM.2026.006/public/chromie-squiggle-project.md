# *Chromie Squiggle*

*Chromie Squiggle* is a single p5.js script of 5,519 characters, stored on the original Art Blocks contract, that draws a thick line through a row of points and colours it along its length. Every one of its 10,000 outputs is that script run with a different 32-byte hash. The hash supplies the heights of the points, the line's type, its starting colour, how fast the colour spreads and in which direction, and, for some types, a second colour. Art Blocks entered the project on 27 November 2020 as project 0 on its first contract, with *Genesis* by DCA and *Construction Token* by Jeff Davis. Public minting ran until 16 January 2021; the remaining Squiggles were minted through the project's artist address and given out by hand until 2024. The script is locked on the contract, and all 10,000 tokens exist.[^1] The [series essay](projects/chromie-squiggle.md) tells the project's history.

## What the script does

The script reads the hash as thirty-two numbers from 0 to 255. The first twenty or so become the vertical positions of control points spaced evenly across the canvas, and p5.js joins them with Catmull-Rom curves, smooth curves that pass through every point. Along each span the script draws discs of colour, two hundred for most line types, and the hue advances with every disc. Calderon has described the design in those terms: points that can sit anywhere in a vertical range, joined by soft curves, then a starting colour and a density that sets how fast the colour spreads.[^2]

The remaining bytes choose the line's type. Most Squiggles are a plain coloured line. A Ribbed line carries grey discs at intervals that turn the colour into thin arcs; a Bold line is much thicker than usual; a Slinky is drawn as open rings, and a Pipe is a Slinky with a black outline; a Fuzzy line is a spray of translucent dots. Other bytes set the starting hue, the direction in which the colour runs and how fast it spreads. The platform's feature names, such as Ribbed, Height, Spectrum and Color Spread, describe these values.[^3]

The script is also interactive. A click sets the colour moving along the line, the arrow keys set the speed, and the space bar steps the background through eleven greys, from white to black and back. The canvas keeps a 3:2 proportion at any window size, and the line's thickness and the distances between points scale with the canvas, so the same token draws the same figure on any screen.[^3]

## Project 0

Calderon has said that he wrote the Squiggle as a proof of concept, a way to show how much variation one generative algorithm could draw, and only later decided to call it art.[^2] As project 0, it showed collectors and artists the Art Blocks procedure in its plainest form: a buyer called the contract, the contract recorded a hash, and the artist's script drew a work no one had seen before. Derek Edwards calls the result "networked art, with few external dependencies": the script and every hash are on Ethereum, and Art Blocks documents a copy of the p5.js library the script needs, also stored on Ethereum.[^4]

LACMA holds *Chromie Squiggle 9,999*, a gift of the artist, minted for the museum on 21 August 2024.[^2] SquiggleDAO, a collector group devoted to the project, counts the 6529 Network Museum as the thirteenth institution to hold a Squiggle; the count is unverified.[^5]

On 29 December 2026, the Art Blocks contract recorded 2,961 distinct Ethereum addresses holding the 10,000 Squiggles.[^6] One collector can use several addresses, and one address can hold works for several collectors.

## The Museum's token

The Museum holds [#6529](6529NM.2026.006.01.md), a Ribbed Squiggle whose grey arcs carry the colour from green to violet, minted on 15 January 2021 and held by its minter until it came to the Museum on 19 October 2026.

## Notes

[^1]: The project's details, script settings and state as recorded on the Art Blocks contract, read 29 November 2026, and its paused flag and later mints, read 6 December 2026; Art Blocks, [Chromie Squiggle by Snowfro](https://www.artblocks.io/collection/chromie-squiggle-by-snowfro), for the release date.
[^2]: Erick Calderon, interviewed by Dhyandra Lawson, ["Erick Calderon's Chromie Squiggle 9,999"](https://unframed.lacma.org/2024/08/21/erick-calderon%E2%80%99s-chromie-squiggle-9999), LACMA *Unframed*, 21 August 2024. The article states that *Chromie Squiggle 9,999* was minted at 11:30 a.m. that day.
[^3]: The *Chromie Squiggle* project script as stored on the Art Blocks contract. Slinky: byte 31 below 35; Pipe: a Slinky with byte 22 below 32. Fuzzy: byte 22 below 32 on a line that is not Slinky. Bold: byte 23 below 15 on a line that is neither Slinky nor Fuzzy. Ribbed: byte 24 below 30 on a line that is not Slinky, Fuzzy or Bold. Starting hue: byte 29; direction: byte 30; spread: byte 28.
[^4]: Derek Edwards, ["On Chromie Squiggle"](https://www.artblocks.io/articles/on-chromie-squiggle), Art Blocks, 8 August 2025, published under the byline Derek Edws; Art Blocks, ["NFT Metadata Storage at Art Blocks"](https://docs.artblocks.io/protocol/on-chain-storage/).
[^5]: SquiggleDAO, messages in the purchase discussion on 6529.io, 19 and 21 October 2026.
[^6]: At [Ethereum block 26,735,134](https://etherscan.io/block/26735134) (09:39:35 UTC), the Museum read `ownerOf` for token IDs 0 through 9,999 on the [original Art Blocks contract](https://etherscan.io/address/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a) and counted each address once. PublicNode and dRPC returned the same address for each token.

## Publication details

Published by the 6529 Network Museum, version 1, 29 November 2026; version 2, 7 December 2026, separates the public mint from the artist's later mints, names the three launch projects, gives the official type name Pipe and corrects the number of background greys. Research to 7 December 2026.

Version 3, 29 December 2026, adds the count of addresses holding Squiggles at the suggestion of [maxand98](https://github.com/6529-Collections/6529networkmuseum/issues/142).
