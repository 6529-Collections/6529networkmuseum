# Technical and condition review

**Examined:** 13 September 2026

The six objects are ERC-721 tokens, each tied to a still JPEG photograph that
needs nothing but an image viewer to show. The source files all decode. Five measure
3543 × 2362 pixels; token 2216 measures 3543 × 5315 pixels. Each has RGB
encoding, EXIF orientation 1 and the same embedded Adobe RGB (1998) profile.

The image and metadata hashes agree with the retained August proposal files.
A new download of the metadata on 13 September matched for all six. A new
download of the images stopped at the download tool's size limit, so the
JPEG checks used the files retained in August.

## Identity and custody

The six tokens arrived on 13 September 2026 at 20:15 UTC in one transaction,
[`0xd1c9986c…fc3808`](https://etherscan.io/tx/0xd1c9986c1e885a5c29b03eb15ef5194ae890678ebf6d0ab84d607af8affc3808),
in block 25,970,845. Its transfer records send tokens 226, 1117, 2059, 2216,
2768 and 4697 from the donor's address to the Museum. At finalized block
25,971,024 the contract reported the Museum as owner of all six, with no
approvals on any of them, and the Museum's ENS name pointed to the same
address. The block was checked again after these reads.

The ownership history rests on 25 successful transactions, each checked
against its receipt. For every token the transfers run without a gap from mint
to the Museum. The history comes from an indexer read to its last page; legal
title at earlier steps lies outside it.

## Contract and metadata authority

The contract passes every call to one implementation contract, fixed when the
contract was created. Its verified source and interface offer no way to
replace that implementation.

The metadata can change. The contract's owner and its registered admins can
set the address from which token metadata is served. Tokens 1117, 2059, 2768
and 4697 take their metadata from that address. Tokens 226 and 2216 take
theirs through a registered extension contract, and the contract's admins can
change an extension's metadata or block it. The extension's source code is not
published, so its own permissions are unknown. The metadata and image files
the Museum recorded match their checksums all the same.

The contract does not report a total supply. The publisher announced the
edition as 5,000 photographs.

## Photographic metadata and condition

Where the camera data gives other dimensions, the decoded size counts. The
camera's original dates carry no time zone, and the 2022 editing dates record
later processing of the files. The years in the catalogue are those on which
the edition's metadata and the camera data agree.

Every file decodes in full and shows a legible, continuous image. Token 226
was examined at full size; the other five through 1,600-pixel copies of the
whole frame, because the viewing tool would not open the larger files. All
six 1,280-pixel display copies, colour-managed and uncropped, were also
examined, and an AI reviewer checked each image against its description. No
check compared the files with camera originals, prints or every pixel.

The six files are fit for display. Both archive copies were restored and all
18 display copies rebuilt byte for byte
([preservation record](display-and-preservation.md)). The Museum continues to
watch who can change the metadata and where the files are served from.
