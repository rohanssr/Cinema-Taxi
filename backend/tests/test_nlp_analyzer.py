import pytest
from app.ml.nlp_analyzer import detect_spoiler, analyze_aspects


def test_detect_spoiler_positive():
    spoiler_text = (
        "Major spoiler alert! It turns out that Walter White poisoned Brock and "
        "the ending reveals he died in the lab."
    )
    result = detect_spoiler(spoiler_text)
    assert isinstance(result, dict)
    assert result["is_spoiler"] is True
    assert result["confidence"] >= 0.50
    assert len(result["flagged_keywords"]) > 0


def test_detect_spoiler_negative():
    clean_text = (
        "This film is a breathtaking visual masterpiece. The direction and score "
        "elevate every scene, making it a must-watch experience for cinema fans."
    )
    result = detect_spoiler(clean_text)
    assert isinstance(result, dict)
    assert result["is_spoiler"] is False
    assert result["confidence"] < 0.50


def test_detect_spoiler_empty():
    result = detect_spoiler("")
    assert result["is_spoiler"] is False
    assert result["confidence"] == 0.0
    assert result["flagged_keywords"] == []


def test_analyze_aspects_structure():
    review = (
        "The story was brilliant and cohesive with amazing plot twists. "
        "The acting was phenomenal, especially the lead actor. "
        "Stunning animation and gorgeous visuals throughout. "
        "However, the pacing felt a bit rushed in the third act."
    )
    scores = analyze_aspects(review)
    assert isinstance(scores, dict)
    assert "story" in scores
    assert "acting" in scores
    assert "cinematography" in scores
    assert "pacing" in scores

    # Validate score range
    for aspect, score in scores.items():
        assert 0.0 <= score <= 1.0

    # Story, acting and visuals were explicitly praised, pacing had negative note
    assert scores["story"] > scores["pacing"]
    assert scores["acting"] > 0.50
    assert scores["cinematography"] > 0.50


def test_analyze_aspects_empty():
    scores = analyze_aspects("")
    assert set(scores.keys()) == {"story", "acting", "cinematography", "pacing"}
    assert all(0.0 <= v <= 1.0 for v in scores.values())
