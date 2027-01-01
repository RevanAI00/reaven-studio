import io, json, os, unittest
from unittest.mock import patch
from produce import here, script, themes

class GenerationTest(unittest.TestCase):
    @patch.dict(os.environ, GEMINI_API_KEY="unit-test")
    @patch("urllib.request.urlopen")
    def test_topics(self, request):
        narration = (here / "demo.txt").read_text(encoding="utf8")
        for topic in themes:
            for status, body in [("STOP", narration), ("MAX_TOKENS", narration), ("STOP", "ناقص")]:
                response = {"candidates":[{"finishReason":status,"content":{"parts":[{"text":body}]}}]}
                request.return_value = io.BytesIO(json.dumps(response).encode())
                if body == narration and status == "STOP":
                    self.assertEqual(script(topic), (body.strip(), themes[topic][0]))
                else:
                    with self.assertRaises(ValueError):
                        script(topic)

if __name__ == "__main__":
    unittest.main()
