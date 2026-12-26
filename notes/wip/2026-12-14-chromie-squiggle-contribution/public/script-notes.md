# Reading the Squiggle script: six notes

The *Chromie Squiggle* script is 5,519 bytes of JavaScript for p5.js, stored on the original Art Blocks contract, `0x059edd72cd353df5106d2b9cc5ab83a52287ac3a`, as project 0. Its SHA-256 is `d6e475f342854bcc8424867a97965e1bca31b79971c71a21456d8c1a9b230390`. Two copies made separately give that hash: the one in the Museum's evidence, `evidence/chromie-squiggle-token-set/derived/project-0-script.js.txt`, and the one ab5d.xyz took from Art Blocks' index on 20 September 2026.

The Museum's study already gives the rules for each type and the bytes behind them. The six notes below add what the code does that the study and the essay leave out. Each quotes the line it rests on. Counts come from Art Blocks' features for all 10,000 tokens, in `evidence/chromie-squiggle-trait-crosscheck/derived/artblocks-features.json`, set against the hashes in the Museum's token set.

## 1. The switch named `pipe` mostly makes Fuzzies

```js
let pipe = decPairs[22] < 32;
let fuzzy = pipe && !slinky;
```

The Pipe outline is drawn only under `if (slinky && pipe)`. So byte 22 below 32 gives a Fuzzy on any line that is not Slinky, and a Pipe only when it is. The variable's name and its usual effect differ: 1,086 tokens are Fuzzy and 185 are Pipe. The study states the rule correctly. This note adds only that the code's own name for the switch points the other way, which matters to anyone reading the script beside the study.

## 2. A Slinky or a Pipe cannot reach Full or Perfect Spectrum

```js
let steps = slinky ? 50 : fuzzy ? 1000 : 200;
for (let i = 0; i <= steps; i++) {
```

The loop runs to `steps` inclusive, so a span gets 51 loop samples on a Slinky or a Pipe, 201 on most lines and 1,001 on a Fuzzy. The hue counter moves by one step divided by the colour spread at every loop sample, and outside the 128 HyperRainbow tokens the spread is at least 5. Across every Slinky and Pipe that is not HyperRainbow, the most hue steps any line travels is 156.8, well short of the 255-step wheel. In Art Blocks' features all 23 Perfect Spectrum and all 43 Full Spectrum tokens are Normal, Ribbed or Bold: 19, 3 and 1 Perfect, and 35, 4 and 4 Full. The one Perfect Spectrum Bold is #9657.

## 3. Height 4 is the smallest control-point scale, and it needs byte 27 to be 255

```js
ht = map(decPairs[27], 0, 255, 3, 4);
let y = curvePoint(map(decPairs[j], 0, 255, -height / ht, height / ht) * amp, ...
```

`ht` is a fraction between 3 and 4, and it scales each control point vertically into plus or minus the canvas height divided by `ht`, before the Catmull-Rom spline is drawn through those points. A larger value gives a smaller control-point range. Art Blocks publishes Height as a whole number. It reads 4 for 47 tokens, and those are exactly the tokens whose byte 27 is 255; every other token reads 3. That holds for all 10,000. So the rare published value marks the smallest control-point scale, plus or minus a quarter of the canvas height. It does not guarantee that the drawn line stays within plus or minus a quarter of the height, or that a Height 4 line is visually flatter than every Height 3 token. The spline can overshoot its control points, and the other hash bytes set the shape. Sampled at the script's own loop positions, the centerline of Normal #4137, a Height 4 token, runs from -0.291 to +0.278 of the canvas height, while Ribbed #3259, a Height 3 token, stays between -0.122 and +0.073. A token with byte 27 at 254 has almost the same control-point scale and reads 3. The widest control-point range, a third of the height each way, comes with byte 27 at 0.

## 4. Segments is rounded down, and a line has 10 to 18 spans

```js
segments = map(decPairs[26], 0, 255, 12, 20);
for (let j = 0; j < segments - 2; j++) {
```

`segments` is not rounded. The loop draws one curve span for each whole number below `segments - 2`, so a line has between 10 and 18 spans, and the fraction changes the spacing between points. Art Blocks' Segments value is the script's value rounded down, for all 10,000 tokens. The spans fall evenly from 11 to 18, with about 1,200 to 1,300 tokens each, and only 39 lines have 10.

## 5. The centerline spans a little under half the canvas width

```js
let wt = 2;
translate((width / 2) - (width / wt / 2), height / 2);
```

The `translate` moves the origin a quarter of the way across, but that quarter-width point is the translation origin, not the first plotted center. `curvePoint` starts at the second control point, one span in from the origin, and each span covers the width divided by twice `segments`. The centerline, not the painted extent, spans `ceil(s - 2) / (2 * s)` of the canvas width, where `s` is `segments`, 12 to 20 from byte 26. Whatever the hash, the centerline spans between 41.67 and 47.30 per cent of the canvas width (41.6667 to 47.3001 per cent). The paint reaches beyond the centerline by the radius of the discs and, on a Fuzzy, by the dot offsets, so this range is not the width of the painted line. On Normal #9, with byte 26 at 224 and 18 spans, the centerline starts at 27.63 per cent of the width and ends at 74.93 per cent. On #1739, with 14.95 segments and 13 spans, it starts at about 28.3 per cent and ends at about 71.8 per cent, a span of about 43.5 per cent, which matches Art Blocks' still of that token. The rest of the canvas is the background the space bar changes.

## 6. Fuzzy dots fall below and to the right, in a fixed pattern

```js
let fuzzX = x + map(rnd(), 0, 1, 0, height / 10);
let fuzzY = y + map(rnd(), 0, 1, 0, height / 10);
if (dist(x, y, fuzzX, fuzzY) < height / 11.5) {
```

Both offsets are zero or more, and on a p5.js canvas y grows downwards. So each dot lands below and to the right of its point on the curve, inside a quarter circle. `rnd()` is a small xorshift generator seeded from the first characters of the hash. The script resets that seed at the end of every span and starts each frame from the same value:

```js
seed = parseInt(tokenData.hashes[0].slice(0, 16), 16);
```

So every span repeats the same sequence of offsets, and so does every frame. That is why a Fuzzy holds its dots still when a click sets its colour moving. This is a reading of the code. The offset has not been measured on a render.

## Smaller leftovers

The script loops over `tokenData.hashes`, the list format of the original contract, though a token has one hash. It declares `direction` and, in `setup()`, `portrait`, and uses neither. `amp` stays 1 and `wt` stays 2. It uses a global named `color` as its disc counter, which hides p5.js's own `color()` function, and it sets `spread` without declaring it. None of these changes the drawing. They fit Calderon's account of the Squiggle as a proof of concept, given in the essay's first section.

## Suggested use

If the Museum wants any of these, notes 2, 3 and 6 could each be one sentence in the study's note 3, citing the script and the features file as above. Note 5 could sit in the alt text or the display authority, since it says how far the centerline runs across the frame.
