# *Themes and Variations*

*Themes and Variations* is a 2023 generative project by Vera Molnár in collaboration with Martin Grasser. Its 500 unique outputs begin with the letters N, F, and T. Each token selects a pre-stored row from a 500-entry table inside the project’s fixed script by token number (token ID modulo 500) to produce one arrangement of letters, blocks, lines, colour, and texture.

## From drawing to system

Molnár drew variations on the three capital letters within a square. The letters are both the project’s subject and its material. A stem can become a bar; a crosspiece can establish an interval; a repeated glyph can turn into rhythm or pattern.

The project credits Martin Grasser as collaborating artist and coder. Available accounts describe Molnár and Grasser working together on a system that governs position, scale, weight, distribution, colour, and arrangement. The collaboration joins Molnár’s drawn studies and long practice of rule-based variation to Grasser’s work with typography, letterform abstraction, and generative code.

The six-by-six grid provides a visible measure. Some outputs hold their letters close to familiar typographic forms. Others enlarge, repeat, rotate, or compress them until language gives way to blocks, bars, edges, and fields of marks. The grid, alignments, and repetitions let each departure carry formal weight.

## An edition in sequence

The project’s colour logic also links one output to the next. Sotheby’s describes a rule in which one image’s background colour becomes the following image’s foreground, paired with a complementary colour. The edition can therefore be encountered as a sequence as well as a group of independent works.

Art Blocks records a fixed edition of 500. The project script is stored in eleven on-chain segments. Although the contract stores an on-chain token hash for each mint, the script never reads `tokenData.hash`; instead, a browser renderer indexes into a 500-entry lookup table stored in the script by token number (`parseInt(tokenData.tokenId) % 500`) and seeds its pseudorandom generator from that row’s 64-character hex string. Script, on-chain token record, renderer, and image occupy different parts of the work’s technical life and are recorded separately in the Museum’s accession package. The 27 December 2026 [script notes for *Themes and Variations* #210](../../../../notes/wip/2026-12-27-themes-and-variations-script-notes/public/script-notes.md) document this correction and include a harness for reproducing the runtime check.

The project was released through Sotheby’s Gen Art, powered by Art Blocks, on 26 July 2023. Sotheby’s showed generative test mints in New York before the release. Glitch Marfa presented the project in its *Every 30 Days* programme in 2024. The Toledo Museum of Art included four privately held outputs in *Infinite Images: The Art of Algorithms* in 2025. These exhibitions concern the project and other outputs; the Museum has found no verified earlier exhibition of #210.

## The Museum’s work

The 6529 Network Museum holds *Themes and Variations* #210, accessioned as `6529NM.2026.003.01`. Its official PNG is a dated rendering. The live generator presents the browser-based work separately.

#210 carries all three source letters within a cobalt-blue and warm-white field. Five T forms descend through the lower-left area; a small F sits near the left edge; lines and a dense rectangular panel occupy the lower right. Large blue masses give these smaller elements their scale. The output moves from glyph to diagram to texture while remaining one balanced composition.

Token #210 is one unique output in the fixed edition of 500. Through it, visitors can study the project’s procedure, visual language, release history, and material dependencies.

## Sources

### Artist and project sources

[Art Blocks project record](https://www.artblocks.io/collection/themes-and-variations-by-vera-molnar-in-collaboration-with-martin-grasser); [Sotheby’s project essay](https://www.sothebys.com/en/articles/vera-molnar-the-grande-dame-of-generative-art); [Martin Grasser artist profile](https://portraits.martingrasser.com/about/); [Bright Moments interview with Martin Grasser](https://www.brightmoments.io/quarterly/martin-grasser).

### Exhibition sources

[Glitch Marfa, *Every 30 Days*](https://www.glitchmarfa.com/e30dgallery/themes-and-variations/); [Toledo Museum of Art, *Infinite Images*](https://infiniteimages.toledomuseum.org/).

### Technical record

The exact script, contract calls, runtime observations, and retained files are recorded in `evidence/vera-molnar-210-technical` and the object record for `6529NM.2026.003.01`. See also the [27 December 2026 script notes](../../../../notes/wip/2026-12-27-themes-and-variations-script-notes/public/script-notes.md) for the analysis of how the script selects each output.

### Publication details

Published by the 6529 Network Museum, version 1, 23 August 2026. Research cutoff: 23 August 2026.

Suggested citation: 6529 Network Museum, “Themes and Variations,” version 1, 23 August 2026.
