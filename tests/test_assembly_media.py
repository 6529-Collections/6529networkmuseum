"""Display media for The Assembly Collection, lot 6529NM.2026.007."""

from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import unittest

from PIL import Image, ImageCms

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
sys.path.append(str(REPO_ROOT / "scripts"))

import generate_assembly_media as media  # noqa: E402


class AllocationTests(unittest.TestCase):
    def test_every_work_has_one_display_media_reference_in_its_batch_block(self) -> None:
        rows = media.allocation()
        self.assertEqual(sorted(rows), list(range(1, 161)))
        display = [row["display_media_entity_id"] for row in rows.values()]
        self.assertEqual(len(display), len(set(display)))
        for number, row in rows.items():
            start = media.MED_BLOCK_START[row["batch"]]
            value = int(row["display_media_entity_id"].rsplit("-", 1)[1])
            self.assertTrue(start + 100 <= value < start + 160, number)
            self.assertEqual(row["work_entity_id"], f"6529NM-W-{99 + number:04d}")
            self.assertEqual(row["object_id"], f"6529NM.2026.007.{number:03d}")

    def test_identifiers_stay_inside_the_assembly_blocks(self) -> None:
        rows = media.allocation()
        media_ids = [row["display_media_entity_id"] for row in rows.values()] + [
            row["token_media_entity_id"] for row in rows.values() if row["token_media_entity_id"]
        ]
        relation_ids = [row["display_relation_id"] for row in rows.values()] + [
            row["token_media_relation_id"] for row in rows.values() if row["token_media_relation_id"]
        ]
        self.assertEqual(len(media_ids), 166)
        self.assertEqual(len(set(media_ids)), 166)
        self.assertEqual(len(set(relation_ids)), 166)
        for media_id in media_ids:
            self.assertTrue(400 <= int(media_id[-4:]) <= 1199, media_id)
        for relation_id in relation_ids:
            self.assertTrue(1500 <= int(relation_id[-4:]) <= 2499, relation_id)

    def test_video_works_and_the_endings_have_token_media(self) -> None:
        rows = media.allocation()
        kinds = {number: row["token_media_kind"] for number, row in rows.items() if row["token_media_kind"]}
        self.assertEqual(
            kinds,
            {
                19: "playable_video",
                23: "playable_video",
                24: "playable_video",
                80: "playable_video",
                104: "html_book",
                106: "playable_video",
            },
        )


class TransformTests(unittest.TestCase):
    def test_widths_never_enlarge_and_keep_every_source_pixel(self) -> None:
        self.assertEqual(media.public_widths(4000), [640, 1280, 2400])
        self.assertEqual(media.public_widths(2400), [640, 1280, 2400])
        self.assertEqual(media.public_widths(2183), [640, 1280, 2183])
        self.assertEqual(media.public_widths(1280), [640, 1280])
        self.assertEqual(media.public_widths(1000), [640, 1000])

    def test_alt_text_is_read_as_plain_text(self) -> None:
        self.assertEqual(
            media.plain_text("A print of *The Afronauts*, a [series](https://example.org) by `de Middel`"),
            "A print of The Afronauts, a series by de Middel",
        )
        self.assertEqual(media.plain_text("file_name_kept and 3*4*5"), "file_name_kept and 3*4*5")

    def test_colour_and_alpha_are_normalized_to_srgb(self) -> None:
        transform = media.load_transform_module()
        with self.subTest("untagged grayscale"):
            path = Path(self._tmp()) / "gray.png"
            Image.new("L", (700, 500), 128).save(path)
            image, icc, facts = media.normalized_image(path, transform)
            self.assertEqual(image.mode, "RGB")
            self.assertEqual(facts["colour_profile_status"], "untagged_assumed_srgb")
            self.assertTrue(icc)
        with self.subTest("opaque alpha is dropped"):
            path = Path(self._tmp()) / "opaque.png"
            Image.new("RGBA", (700, 500), (10, 20, 30, 255)).save(path)
            image, _icc, facts = media.normalized_image(path, transform)
            self.assertEqual(image.mode, "RGB")
            self.assertFalse(facts["alpha_retained"])
        with self.subTest("transparent pixels keep alpha"):
            path = Path(self._tmp()) / "alpha.png"
            source = Image.new("RGBA", (700, 500), (10, 20, 30, 255))
            source.putpixel((0, 0), (0, 0, 0, 0))
            source.save(path)
            image, _icc, facts = media.normalized_image(path, transform)
            self.assertEqual(image.mode, "RGBA")
            self.assertTrue(facts["alpha_retained"])
        with self.subTest("srgb-tagged rgb"):
            path = Path(self._tmp()) / "tagged.jpg"
            profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
            buffer = io.BytesIO()
            Image.new("RGB", (700, 500), (200, 100, 50)).save(buffer, format="JPEG", icc_profile=profile.tobytes())
            path.write_bytes(buffer.getvalue())
            _image, _icc, facts = media.normalized_image(path, transform)
            self.assertEqual(facts["colour_profile_status"], "embedded_profile_converted_to_srgb")

    def _tmp(self) -> str:
        import tempfile

        directory = tempfile.TemporaryDirectory(prefix="museum-assembly-media-")
        self.addCleanup(directory.cleanup)
        return directory.name


class EvidenceTests(unittest.TestCase):
    def test_source_inventory_covers_all_160_works(self) -> None:
        sources = media.load_sources()
        self.assertEqual(len(sources), 160)
        roles = {row["schedule_number"]: row["display_source"]["role"] for row in sources}
        self.assertEqual([n for n, role in roles.items() if role == "video_first_frame"], [19, 23, 24, 106])
        self.assertEqual([n for n, role in roles.items() if role == "secondary_source_copy"], [107])
        self.assertEqual([n for n, role in roles.items() if role == "token_raw_media_file"], [55, 56, 57, 58, 59])
        for row in sources:
            source = row["display_source"]
            self.assertRegex(source["sha256"], media.SHA256)
            self.assertGreaterEqual(source["pixel_width"], 640)

    def test_the_complete_96_file_replaces_the_cut_harvest_copy(self) -> None:
        row = media.load_sources()[95]
        self.assertEqual(row["display_source"]["byte_size"], 18_120_825)
        self.assertEqual(
            row["display_source"]["sha256"],
            "sha256:9eb08cd8cd039cca1169edb274c72824f2588563353d837818a5cecbcdbf3e98",
        )

    def test_the_endings_dependency_inventory_is_complete(self) -> None:
        inventory = json.loads(media.DEPENDENCIES_PATH.read_text(encoding="utf-8"))
        self.assertEqual(inventory["dependency_count"], 635)
        self.assertEqual(len(inventory["dependencies"]), 635)
        self.assertEqual(inventory["total_bytes"], sum(item["byte_size"] for item in inventory["dependencies"]))
        media.verify_evidence()


@unittest.skipUnless(media.MANIFEST_PATH.is_file(), "presentation manifest not written yet")
class ManifestTests(unittest.TestCase):
    def test_manifest_is_current_and_closed(self) -> None:
        works, files, total = media.verify()
        self.assertEqual(works, 160)
        self.assertGreaterEqual(files, 160 * 2)
        self.assertGreater(total, 0)

    def test_every_item_cites_the_collection_display_rule_and_its_ids(self) -> None:
        manifest = json.loads(media.MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["delivery"]["status"], "approved_for_contextual_museum_display")
        self.assertEqual(manifest["delivery"]["authority_record_id"], "6529NM-COLLECTION-DISPLAY-01")
        self.assertEqual(manifest["delivery"]["authority_path"], "RIGHTS.md")
        ids = media.allocation()
        for number, item in enumerate(manifest["items"], start=1):
            self.assertEqual(item["work_entity_id"], ids[number]["work_entity_id"])
            self.assertEqual(item["media_reference_entity_id"], ids[number]["display_media_entity_id"])
            self.assertTrue(item["presentation"]["derivatives"])

    def test_no_display_gate_language(self) -> None:
        text = media.MANIFEST_PATH.read_text(encoding="utf-8").casefold()
        for phrase in ("pending permission", "display permission", "withheld", "display authority"):
            self.assertNotIn(phrase, text)

    def test_videos_are_cited_at_ipfs_addresses(self) -> None:
        # W-0179's animation_url is on Nifty Gateway's CDN; the token metadata's own
        # image_hash names the same bytes on IPFS, and that CID is the one cited.
        manifest = json.loads(media.MANIFEST_PATH.read_text(encoding="utf-8"))
        videos = [entry for item in manifest["items"] for entry in item["token_media"] if entry["role"] == "playable_video"]
        self.assertEqual(5, len(videos))
        for entry in videos:
            self.assertTrue(entry["url"].startswith("ipfs://"), entry["url"])
        sadeos = next(entry for entry in videos if entry["media_reference_entity_id"] == "6529NM-MED-1160")
        self.assertEqual("ipfs://QmS51RB8myoXbPjUfhLyXBqmitWphs3Ne6bPfQ7kNQR2No", sadeos["url"])
        self.assertEqual(["image_hash"], sadeos["token_metadata_fields"])
        self.assertEqual(99140018, sadeos["byte_size"])
        self.assertEqual("sha256:51d5be1537339bfb4216365e2caeef373c6e78172308d503ec43490b777bfd63", sadeos["sha256"])
        self.assertEqual(1, len(sadeos["same_bytes_at"]))
        self.assertTrue(sadeos["same_bytes_at"][0].startswith("https://media.niftygateway.com/"))
        entity = json.loads((REPO_ROOT / "records/entities/6529NM-MED-1160.json").read_text(encoding="utf-8"))["payload"]
        record = entity["profile"]["media"]
        self.assertEqual(sadeos["url"], record["source_locator"]["uri"])
        self.assertEqual("retrieved", record["source_observation"]["status"])
        self.assertIn("This CID is the token metadata's own image_hash.", record["fixity"]["basis"])
        self.assertEqual(sadeos["byte_size"], record["source_byte_size"])
        self.assertEqual(sadeos["sha256"], record["fixity"]["digest"])


if __name__ == "__main__":
    unittest.main()
