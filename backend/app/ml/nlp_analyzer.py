import re
import logging
from typing import Dict, Any, List

logger = logging.getLogger("cinema_taxi.nlp_analyzer")

# Lexical trigger patterns and markers indicative of spoilers
SPOILER_TRIGGERS = [
    r"spoiler(\s+alert)?",
    r"dies(\s+in\s+the\s+end|\s+at\s+the\s+end)",
    r"turns\s+out\s+(that|he|she|they)",
    r"the\s+killer\s+is",
    r"the\s+ending\s+(reveals|was|shows)",
    r"plot\s+twist",
    r"killed\s+by",
    r"sacrifices?\s+(himself|herself|themselves)",
    r"(he|she|they)\s+was\s+dead\s+all\s+along",
    r"the\s+traitor\s+is",
    r"secretly\s+the\s+villain",
    r"post[- ]credits?\s+scene",
    r"kills\s+off",
    r"main\s+character\s+dies",
    r"ending\s+explained",
    r"climax\s+reveals",
    r"was\s+a\s+dream\s+all\s+along"
]

SPOILER_KEYWORDS = [
    "spoiler", "spoilers", "dies", "died", "murdered", "betrayal",
    "betrays", "identity", "twist", "revealed", "villain", "killer",
    "ending", "finale", "post-credits", "death", "sacrifice"
]

# Aspect keyword dictionaries for window extraction
ASPECT_KEYWORDS = {
    "story": [
        "story", "plot", "writing", "screenplay", "narrative", "lore",
        "premise", "character arc", "ending", "script", "twist", "themes",
        "world-building", "dialogue", "concept"
    ],
    "acting": [
        "acting", "actor", "actress", "cast", "performance", "voice",
        "voice acting", "seiyuu", "delivery", "portrayal", "chemistry",
        "emotions", "lead role", "character"
    ],
    "cinematography": [
        "cinematography", "visuals", "animation", "art", "art style", "camera",
        "shots", "lighting", "cgi", "effects", "aesthetic", "soundtrack",
        "score", "audio", "music", "visual", "direction"
    ],
    "pacing": [
        "pacing", "pace", "tempo", "slow burn", "rushed", "dragged",
        "filler", "runtime", "flow", "length", "boring", "fast-paced",
        "hooked", "engaging", "filler episodes", "build-up"
    ]
}

# Positive and negative polarity lexicons
POSITIVE_WORDS = {
    "masterpiece", "brilliant", "exceptional", "stunning", "fantastic", "amazing",
    "incredible", "phenomenal", "flawless", "breathtaking", "gorgeous", "superb",
    "captivating", "gripping", "compelling", "great", "excellent", "love", "loved",
    "peak", "top-tier", "cohesive", "perfection", "tight", "satisfying", "stellar",
    "rich", "impactful", "emotional", "sharp", "beautiful", "dynamic", "fun"
}

NEGATIVE_WORDS = {
    "terrible", "awful", "horrible", "trash", "boring", "flat", "disappointing",
    "mess", "clunky", "cringe", "weak", "poor", "dull", "predictable", "generic",
    "rushed", "dragged", "filler", "bad", "worst", "unconvincing", "wooden",
    "shallow", "incoherent", "cheap", "stiff", "tedious", "waste", "underwhelming"
}


def detect_spoiler(text: str) -> Dict[str, Any]:
    """
    Fast CPU spoiler detection combining regex pattern matching
    and lexical density scoring.
    """
    if not text or not text.strip():
        return {"is_spoiler": False, "confidence": 0.0, "flagged_keywords": []}

    text_lower = text.lower()
    flagged = []
    score = 0.0

    # 1. Check strong trigger regex patterns (high confidence)
    for pattern in SPOILER_TRIGGERS:
        match = re.search(pattern, text_lower)
        if match:
            matched_phrase = match.group(0)
            flagged.append(matched_phrase)
            score += 0.50

    # 2. Check keyword density
    words = set(re.findall(r"\b[a-z]{3,}\b", text_lower))
    found_keywords = [w for w in SPOILER_KEYWORDS if w in words]
    if found_keywords:
        for kw in found_keywords:
            if kw not in flagged:
                flagged.append(kw)
        score += len(found_keywords) * 0.15

    # 3. Explicit tags like [spoiler], (spoiler), ||spoiler||
    if re.search(r"(\[spoiler\]|\|\|.+?\|\||\(spoiler\))", text_lower):
        flagged.append("[spoiler tag]")
        score += 0.8

    confidence = min(1.0, max(0.0, score))
    is_spoiler = confidence >= 0.50

    return {
        "is_spoiler": is_spoiler,
        "confidence": round(confidence, 2),
        "flagged_keywords": flagged[:5]
    }


def _calculate_sentence_sentiment(sentence: str) -> float:
    """Calculate sentiment polarity of a sentence segment (-1.0 to 1.0)."""
    words = re.findall(r"\b[a-z]{3,}\b", sentence.lower())
    pos_count = sum(1 for w in words if w in POSITIVE_WORDS)
    neg_count = sum(1 for w in words if w in NEGATIVE_WORDS)
    
    total = pos_count + neg_count
    if total == 0:
        return 0.0
    return (pos_count - neg_count) / total


def analyze_aspects(text: str) -> Dict[str, float]:
    """
    Analyze sentiment across four core entertainment aspects:
    Story, Acting/Voice, Cinematography/Animation, and Pacing.
    Returns normalized scores from 0.0 (negative) to 1.0 (positive).
    """
    if not text or not text.strip():
        return {
            "story": 0.70,
            "acting": 0.70,
            "cinematography": 0.75,
            "pacing": 0.65
        }

    sentences = re.split(r"[.!?\n]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]

    # Global sentiment baseline
    global_sentiments = [_calculate_sentence_sentiment(s) for s in sentences]
    avg_global = sum(global_sentiments) / len(global_sentiments) if global_sentiments else 0.0
    # Map from [-1, 1] to [0.2, 0.8] baseline
    default_base = 0.50 + (avg_global * 0.30)

    aspect_scores: Dict[str, float] = {}

    for aspect, keywords in ASPECT_KEYWORDS.items():
        matched_sentiments = []
        for s in sentences:
            s_lower = s.lower()
            if any(kw in s_lower for kw in keywords):
                sent_score = _calculate_sentence_sentiment(s)
                matched_sentiments.append(sent_score)

        if matched_sentiments:
            raw_avg = sum(matched_sentiments) / len(matched_sentiments)
            # Map [-1, 1] to [0.05, 0.95]
            normalized = 0.50 + (raw_avg * 0.45)
        else:
            # Aspect not explicitly referenced, blend with default base
            normalized = default_base

        aspect_scores[aspect] = round(max(0.05, min(0.98, normalized)), 2)

    return aspect_scores
