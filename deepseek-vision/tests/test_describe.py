import importlib.util
import json
import os
import unittest
from unittest import mock


SCRIPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "scripts", "describe.py"
)
SPEC = importlib.util.spec_from_file_location("deepseek_vision_describe", SCRIPT_PATH)
describe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(describe)


class FakeResponse:
    def __init__(self, body):
        self.body = json.dumps(body).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self):
        return self.body


class DescribeTests(unittest.TestCase):
    ENV_NAMES = (
        "VISION_API_KEY",
        "DASHSCOPE_API_KEY",
        "VISION_API_URL",
        "VISION_MODEL",
        "VISION_THINKING",
        "VISION_THINKING_PARAM",
        "VISION_THINKING_ON_VALUE",
        "VISION_THINKING_OFF_VALUE",
    )

    def setUp(self):
        self.original_env = {name: os.environ.get(name) for name in self.ENV_NAMES}
        for name in self.ENV_NAMES:
            os.environ.pop(name, None)

    def tearDown(self):
        for name, value in self.original_env.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value

    def test_default_config_and_payload(self):
        os.environ["DASHSCOPE_API_KEY"] = "legacy-key"
        config = describe.get_runtime_config()
        self.assertEqual(config["api_url"], describe.DEFAULT_API_URL)
        self.assertEqual(config["model"], "qwen3.7-flash")
        self.assertEqual(config["thinking"], "on")
        self.assertIs(config["thinking_value"], True)

        with mock.patch.object(
            describe.urllib.request,
            "urlopen",
            return_value=FakeResponse({"choices": [{"message": {"content": "note"}}]}),
        ) as urlopen:
            note = describe.call_vision_model("image/png", b"image", None, False, config)

        self.assertEqual(note, "note")
        payload = json.loads(urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(payload["enable_thinking"], True)
        self.assertEqual(urlopen.call_args.args[0].full_url, describe.DEFAULT_API_URL)
        self.assertEqual(urlopen.call_args.args[0].headers["Authorization"], "Bearer legacy-key")

    def test_custom_provider_and_thinking_off(self):
        os.environ.update(
            {
                "VISION_API_KEY": "provider-key",
                "DASHSCOPE_API_KEY": "legacy-key",
                "VISION_API_URL": "https://example.test/v1/chat/completions",
                "VISION_MODEL": "vision-model",
                "VISION_THINKING": "off",
                "VISION_THINKING_PARAM": "reasoning_effort",
                "VISION_THINKING_ON_VALUE": "high",
                "VISION_THINKING_OFF_VALUE": "none",
            }
        )
        config = describe.get_runtime_config()
        with mock.patch.object(
            describe.urllib.request,
            "urlopen",
            return_value=FakeResponse({"choices": [{"message": {"content": "answer"}}]}),
        ) as urlopen:
            describe.call_vision_model("image/jpeg", b"image", "question", True, config)

        payload = json.loads(urlopen.call_args.args[0].data.decode("utf-8"))
        self.assertEqual(payload["model"], "vision-model")
        self.assertEqual(payload["reasoning_effort"], "none")
        self.assertNotIn("enable_thinking", payload)
        self.assertEqual(urlopen.call_args.args[0].headers["Authorization"], "Bearer provider-key")

    def test_invalid_thinking_mode_fails(self):
        os.environ["VISION_THINKING"] = "maybe"
        with self.assertRaises(SystemExit):
            describe.get_runtime_config()

    def test_missing_api_key_fails_before_network_call(self):
        config = describe.get_runtime_config()
        with mock.patch.object(describe.urllib.request, "urlopen") as urlopen:
            with self.assertRaises(SystemExit):
                describe.call_vision_model("image/png", b"image", None, False, config)
        urlopen.assert_not_called()

    def test_cache_key_changes_with_provider_and_thinking(self):
        first = describe.get_runtime_config()
        first_key = describe.cache_key("hash", "question", False, first)

        os.environ["VISION_MODEL"] = "another-model"
        os.environ["VISION_THINKING"] = "off"
        second = describe.get_runtime_config()
        second_key = describe.cache_key("hash", "question", False, second)

        self.assertNotEqual(first_key, second_key)

    def test_extracts_string_and_text_parts_but_not_reasoning(self):
        self.assertEqual(
            describe.extract_message_content(
                {"choices": [{"message": {"content": "final", "reasoning_content": "secret"}}]}
            ),
            "final",
        )
        self.assertEqual(
            describe.extract_message_content(
                {
                    "choices": [
                        {
                            "message": {
                                "content": [
                                    {"type": "text", "text": "first"},
                                    {"type": "text", "text": " second"},
                                ],
                                "reasoning_content": "secret",
                            }
                        }
                    ]
                }
            ),
            "first second",
        )

    def test_missing_content_fails(self):
        config = {**describe.get_runtime_config(), "api_key": "key"}
        with mock.patch.object(
            describe.urllib.request,
            "urlopen",
            return_value=FakeResponse({"choices": [{"message": {"reasoning_content": "only"}}]}),
        ):
            with self.assertRaises(SystemExit):
                describe.call_vision_model("image/png", b"image", None, False, config)

    def test_invalid_json_response_fails_cleanly(self):
        config = {**describe.get_runtime_config(), "api_key": "key"}
        response = FakeResponse({"unused": True})
        response.body = b"<html>upstream error</html>"
        with mock.patch.object(describe.urllib.request, "urlopen", return_value=response):
            with self.assertRaises(SystemExit):
                describe.call_vision_model("image/png", b"image", None, False, config)


if __name__ == "__main__":
    unittest.main()
