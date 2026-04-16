"""
Test suite for the SoundBloom MusicGen API
Space: https://huggingface.co/spaces/Saemaa/soundbloom-musicgen-api

Run:
    pip install gradio_client requests
    python test_soundbloom_api.py
"""

import time
import os
import sys

SPACE_URL = "https://saemaa-soundbloom-musicgen-api.hf.space"
API_NAME = "/generate"  # adjust if the Gradio fn_index differs

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_client():
    try:
        from gradio_client import Client
    except ImportError:
        print("[SKIP] gradio_client not installed. Run: pip install gradio_client")
        sys.exit(0)
    print(f"Connecting to {SPACE_URL} ...")
    client = Client(SPACE_URL)
    print("Connected.\n")
    return client


def run_test(label, fn, *, expect_error=False):
    print(f"  [{label}] ", end="", flush=True)
    t0 = time.time()
    try:
        result = fn()
        elapsed = time.time() - t0
        if expect_error:
            print(f"FAIL  (expected error but got result in {elapsed:.1f}s)")
            return False
        # Basic validation: result should be a non-empty file path or dict
        if result is None:
            print(f"FAIL  (result is None, {elapsed:.1f}s)")
            return False
        print(f"PASS  ({elapsed:.1f}s) -> {_summarise(result)}")
        return True
    except Exception as exc:
        elapsed = time.time() - t0
        if expect_error:
            print(f"PASS  (expected error: {exc}, {elapsed:.1f}s)")
            return True
        print(f"FAIL  ({elapsed:.1f}s) -> {exc}")
        return False


def _summarise(result):
    if isinstance(result, str):
        return result[:80]
    if isinstance(result, dict):
        return str({k: str(v)[:40] for k, v in list(result.items())[:4]})
    return str(result)[:80]


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

def test_api_info(client):
    """Space is reachable and exposes at least one endpoint."""
    print("  [api_info] ", end="", flush=True)
    try:
        endpoints = client.view_api(print_info=False)
        print(f"PASS  -> endpoints: {endpoints}")
        return True
    except Exception as exc:
        print(f"FAIL  -> {exc}")
        return False


def test_basic_prompt(client):
    return run_test(
        "basic_prompt",
        lambda: client.predict(
            "upbeat electronic dance music with synth arpeggios",
            api_name=API_NAME,
        ),
    )


def test_jazz_prompt(client):
    return run_test(
        "jazz_prompt",
        lambda: client.predict(
            "smooth jazz piano trio, slow tempo, late night bar atmosphere",
            api_name=API_NAME,
        ),
    )


def test_cinematic_prompt(client):
    return run_test(
        "cinematic_prompt",
        lambda: client.predict(
            "epic cinematic orchestral score, full strings, dramatic buildup",
            api_name=API_NAME,
        ),
    )


def test_ambient_prompt(client):
    return run_test(
        "ambient_prompt",
        lambda: client.predict(
            "ambient meditation music, soft pads, rain sounds, peaceful",
            api_name=API_NAME,
        ),
    )


def test_short_prompt(client):
    """Single word prompt — edge case."""
    return run_test(
        "short_prompt",
        lambda: client.predict("rock", api_name=API_NAME),
    )


def test_empty_prompt(client):
    """Empty prompt should either error gracefully or return something."""
    return run_test(
        "empty_prompt",
        lambda: client.predict("", api_name=API_NAME),
        expect_error=False,   # API may return default or raise — both acceptable
    )


def test_long_prompt(client):
    """Very long prompt to check truncation handling."""
    long_prompt = (
        "A complex orchestral piece featuring violin, cello, piano, flute, oboe, "
        "clarinet, bassoon, trumpet, trombone, tuba, and a full percussion section "
        "playing together in a grand symphonic hall with amazing acoustics, "
        "in the style of Beethoven's 9th symphony, very dramatic and powerful"
    )
    return run_test(
        "long_prompt",
        lambda: client.predict(long_prompt, api_name=API_NAME),
    )


def test_unicode_prompt(client):
    """Non-ASCII characters in prompt."""
    return run_test(
        "unicode_prompt",
        lambda: client.predict(
            "música latina con guitarra española y percusión tropical 🎵",
            api_name=API_NAME,
        ),
    )


def test_response_is_audio(client):
    """Verify the returned file is a valid audio file."""
    print("  [response_is_audio] ", end="", flush=True)
    try:
        result = client.predict("lo-fi hip hop beats", api_name=API_NAME)
        if isinstance(result, str) and os.path.isfile(result):
            size = os.path.getsize(result)
            if size > 0:
                print(f"PASS  ({size} bytes, {result[-40:]})")
                return True
            print(f"FAIL  (file is empty: {result})")
            return False
        # Could also be a tuple (file_path, sample_rate) from some versions
        if isinstance(result, tuple):
            path = result[0]
            if os.path.isfile(path) and os.path.getsize(path) > 0:
                print(f"PASS  ({os.path.getsize(path)} bytes)")
                return True
        print(f"FAIL  unexpected result type: {type(result)} -> {_summarise(result)}")
        return False
    except Exception as exc:
        print(f"FAIL  -> {exc}")
        return False


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

TESTS = [
    test_api_info,
    test_basic_prompt,
    test_jazz_prompt,
    test_cinematic_prompt,
    test_ambient_prompt,
    test_short_prompt,
    test_empty_prompt,
    test_long_prompt,
    test_unicode_prompt,
    test_response_is_audio,
]


def main():
    print("=" * 60)
    print("  SoundBloom MusicGen API — Test Suite")
    print(f"  Space: {SPACE_URL}")
    print("=" * 60 + "\n")

    client = get_client()

    passed = 0
    failed = 0
    for test_fn in TESTS:
        print(f">> {test_fn.__name__}")
        ok = test_fn(client)
        if ok:
            passed += 1
        else:
            failed += 1
        print()

    print("=" * 60)
    print(f"  Results: {passed} passed, {failed} failed out of {len(TESTS)} tests")
    print("=" * 60)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
