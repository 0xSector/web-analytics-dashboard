import pytest
from collectors.base import CollectedMention
from collectors.google_search import GoogleSearchCollector
from collectors.reddit import RedditCollector
from collectors.twitter import TwitterCollector


def test_collected_mention_to_dict():
    m = CollectedMention(
        source_type="test",
        url="https://example.com",
        page_title="Test",
        snippet="A snippet",
        metadata={"key": "val"},
    )
    d = m.to_dict()
    assert d["source_type"] == "test"
    assert d["url"] == "https://example.com"
    assert d["metadata"]["key"] == "val"


def test_google_parse_html():
    collector = GoogleSearchCollector()
    html = """
    <div class="g">
      <a href="https://example.com/page"><h3>Example Title</h3></a>
      <div class="VwiC3b">This is a snippet about visaonchainanalytics.com</div>
    </div>
    <div class="g">
      <a href="https://other.com/link"><h3>Other Page</h3></a>
      <div class="VwiC3b">Another result</div>
    </div>
    """
    results = collector._parse_google_html(html)
    assert len(results) == 2
    assert results[0].url == "https://example.com/page"
    assert results[0].page_title == "Example Title"
    assert results[0].source_type == "google"


def test_google_parse_ddg_html():
    collector = GoogleSearchCollector()
    html = """
    <div class="result">
      <a class="result__a" href="https://ddg-example.com/page">DDG Title</a>
      <a class="result__snippet">DDG snippet content</a>
    </div>
    """
    results = collector._parse_ddg_html(html)
    assert len(results) == 1
    assert results[0].source_type == "duckduckgo"
    assert results[0].url == "https://ddg-example.com/page"


def test_reddit_parse_post():
    collector = RedditCollector()
    post = {
        "permalink": "/r/crypto/comments/abc123/test/",
        "title": "Check out this analytics tool",
        "selftext": "I found visaonchainanalytics.com very useful.",
        "author": "testuser",
        "created_utc": 1700000000,
        "subreddit": "crypto",
        "score": 42,
        "num_comments": 5,
        "upvote_ratio": 0.95,
    }
    mention = collector._parse_post(post)
    assert mention is not None
    assert mention.source_type == "reddit"
    assert mention.author == "testuser"
    assert mention.metadata["subreddit"] == "crypto"
    assert mention.metadata["score"] == "42"


def test_reddit_parse_post_no_permalink():
    collector = RedditCollector()
    post = {"title": "No permalink"}
    mention = collector._parse_post(post)
    assert mention is None


def test_twitter_parse_nitter():
    collector = TwitterCollector()
    html = """
    <div class="timeline-item">
      <a class="username">@testuser</a>
      <div class="tweet-content">Check out visaonchainanalytics.com for analytics</div>
      <a class="tweet-link" href="/testuser/status/123456"></a>
      <a class="tweet-date"><a title="2024-01-15"></a></a>
    </div>
    """
    results = collector._parse_nitter_html(html, "https://nitter.test.com")
    assert len(results) == 1
    assert results[0].source_type == "twitter"
    assert "visaonchainanalytics" in results[0].snippet
