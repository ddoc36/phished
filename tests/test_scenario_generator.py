"""Stress test del generatore: ogni combinazione produce scenari validi e riproducibili."""
import pytest

from phishlib.scenario_generator_it import CHANNEL_CODE, generate, generate_from_id

DIFFS = ["Rookie", "Analyst", "Expert"]


@pytest.mark.parametrize("channel", list(CHANNEL_CODE))
@pytest.mark.parametrize("difficulty", DIFFS)
@pytest.mark.parametrize("phishing", [True, False])
def test_generate_many(channel, difficulty, phishing):
    for seed in range(300):
        s = generate(seed, difficulty, phishing, channel)
        assert s["channel"] == channel
        assert s["difficulty"] == difficulty
        assert s["is_phishing"] is phishing
        assert s["body"] and s["why"] and s["tip"]
        for block in s["body"]:
            if block["type"] in ("cta", "link", "qr"):
                assert any(l["id"] == block["link"] for l in s["links"]), block


@pytest.mark.parametrize("channel", list(CHANNEL_CODE))
def test_id_round_trip(channel):
    for seed in range(50):
        s = generate(seed, "Analyst", seed % 2 == 0, channel)
        assert generate_from_id(s["id"]) == s


def test_same_seed_same_scenario():
    assert generate(42, "Expert", True, "email") == generate(42, "Expert", True, "email")
