import unittest
from unittest.mock import patch
from src.api import generate_image


class CredentialsRoutingTests(unittest.TestCase):
    def test_provider_key_routing(self):
        for provider, function in [("huggingface", "generate_image_huggingface"), ("openai", "generate_image_openai")]:
            with self.subTest(provider=provider), patch("src.api." + function, return_value="image") as generate:
                image, _ = generate_image("cat", "None (Raw Prompt)", provider=provider, api_key="test-key")
                self.assertEqual(image, "image")
                self.assertEqual(generate.call_args.kwargs["api_key"], "test-key")

    def test_existing_calls_allow_omitted_key(self):
        with patch("src.api.generate_image_huggingface", return_value="image") as generate:
            generate_image("cat", "None (Raw Prompt)", provider="huggingface")
            self.assertIsNone(generate.call_args.kwargs["api_key"])
