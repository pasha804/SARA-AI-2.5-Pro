# -*- coding: utf-8 -*-
"""Unit tests for OpenRouter Multi-Key Provider in SARA AI 3.0 Pro."""

import pytest
from unittest.mock import patch, MagicMock
from sara_openrouter_provider import OpenRouterProvider, BUILTIN_OPENROUTER_KEYS, OPENROUTER_VERIFIED_FREE_MODELS


def test_openrouter_provider_initialization():
    provider = OpenRouterProvider()
    assert provider.is_configured() is True
    assert provider.get_key_count() >= 6


def test_openrouter_key_rotation():
    keys = ["key1_test_string_12345", "key2_test_string_12345", "key3_test_string_12345"]
    provider = OpenRouterProvider(keys=keys)
    k1 = provider._get_next_key()
    k2 = provider._get_next_key()
    k3 = provider._get_next_key()
    k4 = provider._get_next_key()
    assert k1 == keys[0]
    assert k2 == keys[1]
    assert k3 == keys[2]
    assert k4 == keys[0]


def test_openrouter_key_cooloff_on_rate_limit():
    keys = ["key1_test_string_12345", "key2_test_string_12345"]
    provider = OpenRouterProvider(keys=keys)
    provider._mark_key_rate_limited("key1_test_string_12345", duration_sec=60.0)
    # Next call should skip key1 and return key2
    selected = provider._get_next_key()
    assert selected == "key2_test_string_12345"


def test_openrouter_system_prompt_female_lock():
    provider = OpenRouterProvider()
    prompt = provider.build_system_prompt()
    assert "STRICT 100% FEMALE GRAMMAR" in prompt
    assert "main karti hoon" in prompt
    assert "Pasha Dev" in prompt
    assert "NEXORA" in prompt


def test_openrouter_clean_output_text():
    provider = OpenRouterProvider()
    raw = "<think>internal thinking scratchpad</think>Assalam-o-Alaikum Pasha Dev!"
    cleaned = provider._clean_output_text(raw)
    assert cleaned == "Assalam-o-Alaikum Pasha Dev!"


def test_openrouter_clean_output_text_thinking_process():
    provider = OpenRouterProvider()
    raw = "Here's a thinking process:\n\n1. Analyze input\n\nPasha Jan, main aapki SARA hoon!"
    cleaned = provider._clean_output_text(raw)
    assert "Pasha Jan, main aapki SARA hoon!" in cleaned
    assert "Here's a thinking process:" not in cleaned


def test_openrouter_generate_chat_mock():
    provider = OpenRouterProvider(keys=["mock_key_test_1234567890"])
    mock_resp_data = {
        "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "Pasha Jan, main aapke liye ready hoon!"
            }
        }],
        "usage": {"total_tokens": 42}
    }
    
    mock_response = MagicMock()
    mock_response.read.return_value = json_bytes(mock_resp_data)
    mock_response.__enter__.return_value = mock_response

    with patch("urllib.request.urlopen", return_value=mock_response):
        res = provider.generate_chat("Hello SARA")
        assert res["success"] is True
        assert res["provider"] == "openrouter"
        assert res["text"] == "Pasha Jan, main aapke liye ready hoon!"


def json_bytes(data):
    import json
    return json.dumps(data).encode("utf-8")
