#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Deterministic unit tests for fangji_harvester.py (print exclusion, IIIF v2/v3 parsing, scroll windowing, orientation fix)."""

import tempfile
import unittest
from pathlib import Path
from PIL import Image

from han_forensics import fangji_harvester as FH


class TestFangjiHarvester(unittest.TestCase):
    def test_print_vs_manuscript_metadata_gate(self) -> None:
        self.assertTrue(FH.is_pure_manuscript_metadata("李殿元: 中醫秘方", "Paper spills; 66 pp. brush writing"))
        self.assertTrue(FH.is_pure_manuscript_metadata("Pelliot chinois 3803", "manuscrit"))
        self.assertFalse(FH.is_pure_manuscript_metadata("Chinese manuscript", "宏盛堂藏板 woodblock print"))
        self.assertFalse(FH.is_pure_manuscript_metadata("醫宗金鑑", "上海掃葉山房 lithograph"))

    def test_iiif_v2_berlin_sbb_uses_static_full_url(self) -> None:
        manifest = {
            "label": "Slg. Unschuld 8255 [醫方卷子之一]",
            "metadata": [{"label": "Kategorie", "value": "Ostasiatische Handschriften"}],
            "sequences": [{
                "canvases": [{
                    "label": "1",
                    "width": 3200,
                    "height": 1800,
                    "images": [{"resource": {"service": {"@id": "https://content.staatsbibliothek-berlin.de/dc/3346230961-0001"}}}]
                }]
            }],
        }
        parsed = FH.parse_iiif_manifest(manifest, width_px=1200)
        self.assertEqual(parsed["page_count"], 1)
        self.assertTrue(parsed["is_pure_manuscript"])
        self.assertEqual(
            parsed["canvases"][0]["image_url"],
            "https://content.staatsbibliothek-berlin.de/dc/3346230961-0001/full/full/0/default.jpg",
        )

    def test_iiif_v2_horizontal_scroll_crops_opening_right_window(self) -> None:
        manifest = {
            "label": "Bodleian Library MS.Chin.d.27",
            "metadata": [{"label": "Collection", "value": "Chinese Manuscripts"}],
            "sequences": [{
                "canvases": [{
                    "label": "Scroll recto",
                    "width": 20000,
                    "height": 2000,
                    "images": [{"resource": {"service": {"@id": "https://iiif.bodleian.ox.ac.uk/iiif/image/test-uuid"}}}]
                }]
            }],
        }
        parsed = FH.parse_iiif_manifest(manifest, width_px=1200)
        self.assertEqual(
            parsed["canvases"][0]["image_url"],
            "https://iiif.bodleian.ox.ac.uk/iiif/image/test-uuid/16000,0,4000,2000/1200,/0/default.jpg",
        )

    def test_iiif_v3_idp_manifest_parsing(self) -> None:
        manifest = {
            "label": {"en": ["Pelliot Chinese Dunhuang manuscript"]},
            "metadata": [{"label": {"en": ["Pressmark"]}, "value": {"en": ["Pelliot chinois 6040"]}}],
            "items": [{
                "label": {"en": ["0"]},
                "items": [{
                    "items": [{
                        "body": {
                            "id": "https://data.idp.bl.uk/image/iiif/3/ABC/full/max/0/default.jpg",
                            "service": [{"id": "https://data.idp.bl.uk/image/iiif/3/ABC"}],
                        }
                    }]
                }],
            }],
        }
        parsed = FH.parse_iiif_manifest(manifest, width_px=1000)
        self.assertEqual(parsed["page_count"], 1)
        self.assertTrue(parsed["is_pure_manuscript"])
        self.assertEqual(parsed["canvases"][0]["image_url"], "https://data.idp.bl.uk/image/iiif/3/ABC/full/1000,/0/default.jpg")

    def test_orientation_180_fix(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "inv.jpg"
            im = Image.new("RGB", (80, 120), (240, 230, 210))
            im.putpixel((5, 5), (10, 20, 30))
            im.save(p)
            info = FH.audit_and_fix_orientation(p, force_rotate_cw_deg=180)
            self.assertEqual(info["rotated_cw_deg"], 180)
            self.assertEqual((info["width"], info["height"]), (80, 120))


if __name__ == "__main__":
    unittest.main()
