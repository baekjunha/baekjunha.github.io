import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = REPO_ROOT / "portfolio" / "index.html"


class PortfolioFeedbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX_PATH.read_text(encoding="utf-8")

    def test_rokoko_fbx_interaction_is_removed(self):
        card = re.search(
            r'<section class="diagram-card" data-diagram="rokoko">.*?</section>',
            self.html,
            re.DOTALL,
        ).group(0)
        data = re.search(r'"rokoko":\[(.*?)\],"vp-shoot"', self.html, re.DOTALL).group(1)
        order = re.search(r"rokoko:\s*\[(.*?)\]", self.html, re.DOTALL).group(1)

        self.assertNotIn('data-node="FBX"', card)
        self.assertNotIn('data-evidence-id="FBX"', card)
        self.assertNotIn('"id":"FBX"', data)
        self.assertNotIn("'FBX'", order)
        self.assertEqual(3, card.count('<path class="edge"'))
        self.assertIn('<path class="edge" d="M150 146.00 V204.00"', card)

    def test_profile_preview_uses_pc_ipad_remote_control_media(self):
        preview = re.search(
            r'<figure class="evidence profile-preview" id="profile-preview-demo-timeline">.*?</figure>',
            self.html,
            re.DOTALL,
        ).group(0)

        self.assertIn(
            'aria-label="PC의 VPSync 화면과 iPad Remote Control Web App 비교"',
            preview,
        )
        self.assertIn('poster="media/VPSync_PC_iPad_full_web.png"', preview)
        self.assertIn('src="media/VPSync_PC_iPad_full_web.webm"', preview)
        self.assertEqual(3, preview.count('media/VPSync_PC_iPad_full_web.mp4'))
        self.assertIn('width="1400" height="459"', preview)

    def test_control_evidence_media_is_reordered(self):
        data = re.search(r'"control":\[(.*?)\],"rokoko"', self.html, re.DOTALL).group(1)

        self.assertIn(
            '"id":"OUT","label":"콘텐츠","image":null,'
            '"description":"Focal Length·Aperture·Focus·조명값을 Remote Control에서 조절합니다.",'
            '"media":[{"video":"demo-pc-ipad"}]',
            data,
        )
        self.assertIn(
            '"id":"REVIEW","label":"Review 기록","image":null,'
            '"description":"샷·상대 프레임·필기 데이터 저장 및 복원.",',
            data,
        )
        self.assertIn(
            '"media":[{"video":"demo-camera-controls"},{"video":"demo-reviewpad"}]',
            data,
        )

    def test_final_rokoko_node_uses_plain_copy_and_supplied_video(self):
        card = re.search(
            r'<section class="diagram-card" data-diagram="rokoko">.*?</section>',
            self.html,
            re.DOTALL,
        ).group(0)
        data = re.search(r'"rokoko":\[(.*?)\],"vp-shoot"', self.html, re.DOTALL).group(1)

        self.assertIn('data-node="SHOT" type="button">샷에 캐릭터 동작 배치</button>', card)
        self.assertIn('aria-label="샷에 캐릭터 동작 배치"', card)
        self.assertIn('>샷에 캐릭터 동작 배치</text>', card)
        self.assertIn(
            '"id":"SHOT","label":"샷에 캐릭터 동작 배치","image":null,'
            '"description":"변환한 캐릭터 동작을 SH020 촬영 장면의 타임라인에 배치합니다.",'
            '"media":[{"video":"demo-shot-animation"}]',
            data,
        )
        self.assertIn('id="single-media-demo-shot-animation"', self.html)
        self.assertIn('poster="media/master-sequence.png"', self.html)
        self.assertEqual(3, self.html.count('media/rokoko-shot-animation.mp4'))
        self.assertTrue(
            (REPO_ROOT / "portfolio" / "media" / "rokoko-shot-animation.mp4").is_file()
        )

    def test_balanced_vertical_spacing_contract(self):
        style = re.search(
            r'<style id="portfolio-readability-spacing">(.*?)</style>',
            self.html,
            re.DOTALL,
        )
        self.assertIsNotNone(style)
        css = re.sub(r"\s+", "", style.group(1))

        self.assertIn("body{line-height:1.75}", css)
        self.assertRegex(
            css, r"\.hero>p,main>\.section>p\{[^}]*margin-bottom:16px"
        )
        self.assertRegex(
            css, r"\.sectionh3\{[^}]*margin:48px016px!important"
        )
        self.assertRegex(
            css, r"\.contribution\+h3\{[^}]*margin-top:56px!important"
        )
        self.assertRegex(css, r"\.contribution\{[^}]*margin:28px0")
        self.assertRegex(css, r"\.diagram-card\{[^}]*padding:24px")

        mobile = re.search(r"@media\(max-width:760px\)\{(.*)\}$", css)
        self.assertIsNotNone(mobile)
        self.assertIn("body{line-height:1.7}", mobile.group(1))
        self.assertRegex(mobile.group(1), r"\.sectionh3\{[^}]*margin:36px012px")
        self.assertRegex(
            mobile.group(1), r"\.contribution\+h3\{[^}]*margin-top:44px!important"
        )
        self.assertRegex(mobile.group(1), r"\.diagram-card\{[^}]*padding:18px")

        self.assertNotIn("font-size", css)
        self.assertNotIn("color:", css)
        self.assertNotIn("grid-template", css)


if __name__ == "__main__":
    unittest.main()
