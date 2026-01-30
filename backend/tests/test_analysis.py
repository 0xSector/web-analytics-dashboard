import pytest
from analysis.sentiment import score_text
from analysis.domain_quality import score_domain


def test_sentiment_positive():
    result = score_text("This is an amazing and wonderful tool!")
    assert result["label"] == "positive"
    assert result["score"] > 0


def test_sentiment_negative():
    result = score_text("This is terrible, awful, and horrible.")
    assert result["label"] == "negative"
    assert result["score"] < 0


def test_sentiment_neutral():
    result = score_text("The tool is available at the website.")
    assert result["label"] == "neutral"


def test_domain_high_quality():
    result = score_domain("github.com")
    assert result["quality_score"] == 80
    assert result["category"] == "code"


def test_domain_medium_quality():
    result = score_domain("mit.edu")
    assert result["quality_score"] == 60
    assert result["category"] == "institutional"


def test_domain_unknown():
    result = score_domain("randomsite123.xyz")
    assert result["quality_score"] == 30
    assert result["category"] == "other"


def test_domain_subdomain_of_known():
    result = score_domain("blog.github.com")
    assert result["quality_score"] == 70


def test_domain_social():
    result = score_domain("reddit.com")
    assert result["category"] == "social"
    result2 = score_domain("twitter.com")
    assert result2["category"] == "social"
