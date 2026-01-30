import logging
from database.db import get_connection

logger = logging.getLogger(__name__)

_vader = None


def _get_vader():
    global _vader
    if _vader is None:
        import nltk
        try:
            nltk.data.find("sentiment/vader_lexicon.zip")
        except LookupError:
            nltk.download("vader_lexicon", quiet=True)
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        _vader = SentimentIntensityAnalyzer()
    return _vader


def score_text(text: str) -> dict:
    """Return {'score': float, 'label': str} for the given text."""
    sia = _get_vader()
    scores = sia.polarity_scores(text)
    compound = scores["compound"]
    if compound >= 0.05:
        label = "positive"
    elif compound <= -0.05:
        label = "negative"
    else:
        label = "neutral"
    return {"score": round(compound, 4), "label": label}


async def analyze_unscored_mentions() -> int:
    """Score all mentions that don't have a sentiment score yet. Returns count scored."""
    conn = await get_connection()
    count = 0
    try:
        cursor = await conn.execute("""
            SELECT m.id, COALESCE(m.snippet, m.page_title, '') AS text
            FROM mentions m
            LEFT JOIN sentiment_scores s ON m.id = s.mention_id
            WHERE s.id IS NULL AND COALESCE(m.snippet, m.page_title, '') != ''
        """)
        rows = await cursor.fetchall()
        for row in rows:
            text = row["text"]
            result = score_text(text)
            await conn.execute(
                "INSERT OR IGNORE INTO sentiment_scores (mention_id, score, label) VALUES (?, ?, ?)",
                (row["id"], result["score"], result["label"]),
            )
            count += 1
        await conn.commit()
    except Exception as e:
        logger.error(f"Sentiment analysis failed: {e}")
    finally:
        await conn.close()
    logger.info(f"Scored {count} mentions")
    return count
