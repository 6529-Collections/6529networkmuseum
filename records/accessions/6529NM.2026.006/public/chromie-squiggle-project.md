# *Chromie Squiggle*: Art Blocks project 0

*Chromie Squiggle* is a single p5.js script of 5,519 characters, stored on the original Art Blocks contract, that draws a thick line through a row of points and colours it along its length. Every one of its 10,000 outputs is that script run with a different 32-byte hash. The hash supplies the heights of the points, the line's type, its starting colour, how fast the colour spreads and in which direction, and, for some types, a second colour. Art Blocks released the project on 27 November 2020 as the first on its platform; its minting is now paused, the script is locked on the contract, and all 10,000 tokens exist.[^1]

## What the script does

The script reads the hash as thirty-two numbers from 0 to 255. The first twenty or so become the vertical positions of control points spaced evenly across the canvas, and p5.js joins them with Catmull-Rom curves, smooth curves that pass through every point. Along each span the script draws discs of colour, two hundred for most line types, and the hue advances with every disc. Calderon has described the design in those terms: points that can sit anywhere in a vertical range, joined by soft curves, then a starting colour and a density that sets how fast the colour spreads.[^2]

The remaining bytes choose among line types. Most Squiggles are a plain coloured line. A low byte 24 makes a Ribbed Squiggle, in which grey discs at intervals turn the colour into thin arcs; a low byte 23 makes a Bold line much thicker than usual; a low byte 31 makes a Slinky, drawn as open rings, and a low byte 22 as well makes it a Slinky Pipe outlined in black; a low byte 22 without the Slinky value makes a Fuzzy line of scattered translucent dots. Byte 29 sets the starting hue, byte 30 the direction, byte 28 the spread. The platform's feature names, such as Ribbed, Height, Spectrum and Color Spread, describe these values.[^3]

The script is also interactive. A click sets the colour moving along the line, the arrow keys set the speed, and the space bar steps the background through twenty greys. The canvas keeps a 3:2 proportion at any window size, and the line's thickness and the distances between points scale with the canvas, so the same token draws the same figure on any screen.[^3]

## A demonstration that became the platform's sign

Calderon has said that he wrote the Squiggle as a proof of concept, a way to show how much variation one generative algorithm could draw, and only later decided to call it art.[^2] As project 0, it showed collectors and artists the Art Blocks procedure in its plainest form: a buyer called the contract, the contract recorded a hash, and the artist's script drew a work no one had seen before. Derek Edwards calls the result "networked art, with few external dependencies": the script and every hash are on Ethereum, and Art Blocks documents an on-chain copy of the p5.js library the script needs.[^4]

Museums have collected the project. LACMA acquired *Chromie Squiggle #9999*, minted for it on 21 August 2024 as a gift of the artist.[^2] SquiggleDAO, a collector group devoted to the project, counts the 6529 Network Museum as the thirteenth institution to hold a Squiggle; the Museum has not checked that count.[^5]

## The Museum's token

The Museum holds #6529, a Ribbed Squiggle whose grey arcs carry the colour from green to violet, minted on 15 January 2021 and held by its minter until it came to the Museum on 19 October 2026. See the [object entry](6529NM.2026.006.01.md).

## Notes

[^1]: Project and script state read from the contract at block 26,521,123, 29 November 2026, `evidence/chromie-squiggle-6529-technical/summary.json` (class A); [Art Blocks project page](https://www.artblocks.io/collection/chromie-squiggle-by-snowfro) for the release date (class B).
[^2]: Erick Calderon, interviewed by Dhyandra Lawson, ["Erick Calderon's Chromie Squiggle 9,999"](https://unframed.lacma.org/2024/08/21/erick-calderon%E2%80%99s-chromie-squiggle-9999), LACMA *Unframed*, 21 August 2024 (class D for the artist's account; class B for LACMA's acquisition).
[^3]: The project script, `evidence/chromie-squiggle-6529-technical/derived/scripts/project-0-script-00.js.txt` (class A); Museum reading of the script (class C).
[^4]: Derek Edwards, ["On Chromie Squiggle"](https://www.artblocks.io/articles/on-chromie-squiggle), Art Blocks, 8 August 2025, byline Derek Edws (class D); Art Blocks, ["NFT Metadata Storage at Art Blocks"](https://docs.artblocks.io/protocol/on-chain-storage/) (class B).
[^5]: SquiggleDAO in the purchase Wave, 19 and 21 October 2026, serials 1548625 and 1561887, `evidence/waves/chromie-squiggle-6529-procurement/raw/api/drops/` (class D).

## Publication details

Published by the 6529 Network Museum, version 1, 29 November 2026. Research cutoff: 29 November 2026.
