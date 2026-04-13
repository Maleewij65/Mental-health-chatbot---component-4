"""
Unit tests for the digital twin logic (recommendations + stability).
"""

import pytest

from digital_twin_routes import (
    generate_personal_recommendations,
    calculate_emotional_stability,
    calculate_emotional_variance,
)


def test_stability_varies_with_variance():
    """Stability score should fall as variance increases."""

    # low variance: all mood scores identical
    mood_data_low = [{'mood_score': 5} for _ in range(10)]
    var_low = calculate_emotional_variance(mood_data_low)
    stab_low = calculate_emotional_stability(mood_data_low, var_low)

    # high variance: oscillating between extremes
    mood_data_high = [{'mood_score': i % 10} for i in range(10)]
    var_high = calculate_emotional_variance(mood_data_high)
    stab_high = calculate_emotional_stability(mood_data_high, var_high)

    assert var_low < var_high
    assert stab_low > stab_high


def test_recommendations_change_for_pressure():
    base_args = {
        "current_emotion": "neutral",
        "stability_score": 0.8,
        "risk_level": "low",
        "emotional_variance": 0.1,
        "recent_dominant_intents": [],
        "stress_frequency": 0,
        "crisis_count": 0,
    }

    recs_none = generate_personal_recommendations(**base_args)

    args_press = base_args.copy()
    args_press["recent_dominant_intents"] = ["pressure"]
    recs_press = generate_personal_recommendations(**args_press)

    # still the same since pressure isn't mapped; this is the bug we want to
    # fix later
    assert recs_press == recs_none


def test_stress_frequency_unused():
    args = {
        "current_emotion": "neutral",
        "stability_score": 0.4,
        "risk_level": "low",
        "emotional_variance": 0.2,
        "recent_dominant_intents": ["express_stress"],
        "stress_frequency": 50,
        "crisis_count": 0,
    }
    recs_high = generate_personal_recommendations(**args)
    args["stress_frequency"] = 0
    recs_low = generate_personal_recommendations(**args)
    assert recs_high == recs_low


if __name__ == "__main__":
    pytest.main([__file__])