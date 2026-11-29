# Display and preservation

**Scope:** Six photographs as JPEG files, with their tokens, metadata,
ownership history, title and catalogue.\
**Checked:** 13 September 2026; both archive copies restored. Texts written later are archived separately.

The source JPEGs stay unchanged. For each file the Museum records a checksum,
the size, the dimensions, the orientation and the embedded colour profile. The
six metadata files, with the edition's captions and date codes, are kept
separately, together with the records of each token's metadata address,
custody and ownership history.

The Museum shows the photographs with credit in exhibitions, the catalogue
and teaching, and keeps faithful copies for their care. The
[title record](title-rights-and-display.md) names the copyright holder and
the gift credit.

## Presentation instructions

- Show the complete frame at its original aspect ratio. Five photographs are
  horizontal; token 2216 is vertical. Use contain/fit presentation and permit
  enlargement. A square card must not replace the complete work view.
- Convert the embedded Adobe RGB (1998) profile through the Museum's fixed
  sRGB profile using the established perceptual colour transform. Resize with
  Lanczos and encode WebP at quality 82, method 6. Record output hashes and
  dimensions. Do not add contrast, sharpening, colourization or invented detail.
- Strip EXIF and XMP from public copies; embed the fixed sRGB profile. This
  removes precise location fields from presentation copies while retaining
  original metadata in the private source package.
- Present artist, descriptive/source caption, photographic year, edition
  token number and “Gift of punk6529, 2026. © Sebastião Salgado”. Keep
  the Museum's descriptive titles distinct from the edition's titles.
- Provide concise visual alternative text. Identify communities through the
  source captions; do not infer the names of photographed individuals.

## Recovery

Recovery means extracting and verifying the six source JPEGs and metadata
responses, then rebuilding the display copies without using the edition's
gateway. It also requires the source manifest, technical profile, rights
determination and chain evidence. Camera originals and unheld physical prints
are outside this package's scope.

Two copies count as independent only when they are separate stored objects,
each with its own version and checksum record and a tested restoration; two
folders on one machine do not qualify. The public record names the copies by
alias. Their locations and access details stay private.

The package can rebuild these six photographs whatever happens to Ethereum,
the edition's metadata service or the wider *Amazônia* edition. The Museum
keeps both the recorded metadata address and the exact files, so a changed
address can be traced back to what was first recorded.

## Restoration test, 13 September 2026

On 13 September 2026, two private, encrypted, versioned regional archive
objects were downloaded by their exact version identifiers. Each 43,150,603-byte
archive matched SHA-256
`cc8f174cab25232ea8469862183e7f47ab3dc3239e30be5ed9998fb32728fecc`.
All 341 internal files passed the manifest's length and checksum checks.

From each restored package, the six JPEGs decoded and all 18 display copies
were rebuilt without the edition's gateway. Every rebuilt copy matched the
earlier display files byte for byte. The Museum's restoration record gives
the method and results under the storage aliases; storage locations and
version receipts stay private.

Both regional copies sit in one AWS account under one administration. They
restore the source package as captured on 13 September 2026. Texts written
after that date go into a later archive edition.

## Display copies

The [presentation manifest](presentation-manifest.json) lists each
photograph's 640-, 1,280- and 2,400-pixel copies, its source and the
[display rule](web-presentation-authority.md). The files are the same, byte
for byte, as the copies checked on 13 September.
