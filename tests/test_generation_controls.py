import base64
import io
import unittest
from unittest.mock import Mock, patch

from PIL import Image
from src.api import (PROVIDER_CAPABILITIES, generate_image, generate_image_huggingface,
                     generate_image_openai, generate_image_pollinations, image_dimensions,
                     validate_options)


def png(width=19, height=11):
    data = io.BytesIO()
    Image.new('RGB', (width, height)).save(data, format='PNG')
    return data.getvalue()


class GenerationControlTests(unittest.TestCase):
    def test_huggingface_dimensions_are_posted(self):
        response = Mock(status_code=200, content=png())
        with patch('src.api.requests.post', return_value=response) as post:
            image = generate_image_huggingface('cat', size='1280x720', api_key='fake')
        self.assertEqual(post.call_args.kwargs['json']['parameters'], {
            'num_inference_steps': 4, 'width': 1280, 'height': 720})
        self.assertEqual(image_dimensions(image), '19x11')

    def test_openai_allowed_sizes_and_actual_dimensions(self):
        for size in PROVIDER_CAPABILITIES['openai']['sizes']:
            response = Mock(status_code=200)
            response.json.return_value = {'data': [{'b64_json': base64.b64encode(png()).decode()}]}
            with self.subTest(size=size), patch('src.api.requests.post', return_value=response) as post:
                image = generate_image_openai('cat', size=size, api_key='fake')
                self.assertEqual(post.call_args.kwargs['json']['size'], size)
                self.assertNotIn('seed', post.call_args.kwargs['json'])
                self.assertNotIn('negative_prompt', post.call_args.kwargs['json'])
                self.assertEqual(image_dimensions(image), '19x11')

    def test_invalid_options_fail_before_request(self):
        with patch('src.api.requests.post') as post, patch('src.api.requests.get') as get:
            for provider, size, negative, seed in [
                ('openai', '1280x720', None, None), ('huggingface', 'bad', None, None),
                ('pollinations', '1x1', None, None), ('openai', '1024x1024', None, 5),
                ('huggingface', '1024x1024', 'bad', None), ('unknown', '1024x1024', None, None),
            ]:
                with self.subTest(provider=provider, size=size), self.assertRaises(ValueError):
                    generate_image('cat', 'None (Raw Prompt)', provider, size, negative, seed)
            post.assert_not_called()
            get.assert_not_called()

    def test_pollinations_seed_forwarding(self):
        with patch('src.api.requests.get', return_value=Mock(status_code=200, content=png())) as get:
            image = generate_image_pollinations('cat', seed=42)
        self.assertIn('seed=42', get.call_args.args[0])
        self.assertEqual(image_dimensions(image), '19x11')

    def test_all_presets_validate(self):
        for provider, capabilities in PROVIDER_CAPABILITIES.items():
            for size in capabilities['sizes']:
                with self.subTest(provider=provider, size=size):
                    self.assertEqual(validate_options(provider, size), tuple(map(int, size.split('x'))))

    def test_provider_failure_does_not_look_like_success(self):
        with patch('src.api.requests.post', return_value=Mock(status_code=503, text='unavailable')):
            with self.assertRaisesRegex(Exception, 'loading'):
                generate_image_huggingface('cat', api_key='fake')

if __name__ == '__main__':
    unittest.main()
