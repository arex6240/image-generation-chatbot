import unittest
from unittest.mock import Mock, patch
from urllib.parse import urlsplit, unquote

from src.api import generate_image_pollinations


class PollinationsEncodingTests(unittest.TestCase):
    def test_prompt_is_one_path_segment(self):
        prompt = "guitar/bass? #1"
        response = Mock(status_code=200, content=b"image")
        with patch("src.api.requests.get", return_value=response) as get, patch("src.api.Image.open"):
            generate_image_pollinations(prompt)
        url = get.call_args.args[0]
        path = urlsplit(url).path
        segment = path.removeprefix("/prompt/")
        self.assertNotIn("/", segment)
        self.assertEqual(unquote(segment), prompt)


if __name__ == "__main__":
    unittest.main()
