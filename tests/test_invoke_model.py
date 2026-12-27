import unittest
from unittest.mock import patch

import zhipuai
from zhipuai.model_api.api import ModelAPI


class InvokeModelTests(unittest.TestCase):
    def test_invalid_model_fails_before_token_generation(self):
        with patch.object(ModelAPI, "_generate_token", side_effect=AssertionError) as token:
            for invoke in (ModelAPI.invoke, ModelAPI.async_invoke, ModelAPI.sse_invoke):
                for params in ({}, {"prompt": "hello"}, {"model": None}, {"model": "  "}, {"model": 1}):
                    with self.subTest(invoke=invoke.__name__, params=params):
                        with self.assertRaisesRegex(ValueError, "model"):
                            invoke(**params)
            token.assert_not_called()

    def test_model_in_path_only(self):
        with patch.object(ModelAPI, "_generate_token", return_value="test"), \
                patch("zhipuai.model_api.api.post") as post:
            ModelAPI.invoke(model="chatglm", prompt="hello")
            post.assert_called_once_with(
                zhipuai.model_api_url.rstrip("/") + "/chatglm/invoke",
                "test", {"prompt": "hello"}, zhipuai.api_timeout_seconds,
            )

    def test_result_lookup_keeps_placeholder(self):
        with patch.object(ModelAPI, "_generate_token", return_value="test"), \
                patch("zhipuai.model_api.api.get") as get:
            ModelAPI.query_async_invoke_result("task-1")
            get.assert_called_once_with(
                zhipuai.model_api_url.rstrip("/") + "/-/async-invoke/task-1",
                "test", zhipuai.api_timeout_seconds,
            )
