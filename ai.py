# ai.py
# -------------------------------------------------------------------
# This is the NLP (Natural Language Processing) engine for the chatbot.
# It uses ONLY built-in Python tools - no spaCy, no NLTK.
#
# Matching pipeline (in order):
#   1. Exact match (after normalization)
#   2. Greeting match
#   3. Keyword match
#   4. Similarity match (difflib)
#   5. Fallback message
# -------------------------------------------------------------------

import re
import difflib
from typing import Optional
from responses import GREETINGS, QA_RESPONSES, KEYWORDS, FALLBACK_RESPONSE


def normalize_arabic(text: str) -> str:
    """
    Normalize Arabic text to improve matching accuracy.

    Steps:
    - Convert to lowercase (for English parts)
    - Strip leading/trailing whitespace
    - Remove punctuation marks
    - Normalize common Arabic letter variants:
        أ إ آ  →  ا
        ة      →  ه
        ى      →  ي
    - Remove Arabic tatweel (elongation character: ـ)
    """
    if not text:
        return ""

    # Lowercase any English characters mixed in
    text = text.lower().strip()

    # Remove punctuation (Arabic and Latin)
    text = re.sub(r'[،؟!؟.,?!;:\'"()\[\]{}\-–—/\\]', '', text)

    # Normalize alef variants: أ إ آ أ → ا
    text = re.sub(r'[أإآأ]', 'ا', text)

    # Normalize taa marbuta: ة → ه
    text = text.replace('ة', 'ه')

    # Normalize alef maqsura: ى → ي
    text = text.replace('ى', 'ي')

    # Remove Arabic tatweel (elongation line: ـ)
    text = text.replace('ـ', '')

    # Collapse multiple spaces into one
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def _build_normalized_map(source_dict: dict) -> dict:
    """
    Build a mapping from normalized keys to original keys.
    This lets us look up keys even when the user's phrasing differs slightly.
    """
    return {normalize_arabic(k): k for k in source_dict}


def exact_match(message: str) -> Optional[str]:
    """
    Check if the normalized message exactly matches any Q&A or greeting key.
    Returns the reply string, or None if no match found.
    """
    norm_msg = normalize_arabic(message)

    # Build normalized lookup maps
    norm_qa       = _build_normalized_map(QA_RESPONSES)
    norm_greetings = _build_normalized_map(GREETINGS)

    if norm_msg in norm_qa:
        return QA_RESPONSES[norm_qa[norm_msg]]

    if norm_msg in norm_greetings:
        return GREETINGS[norm_greetings[norm_msg]]

    return None


def greeting_match(message: str) -> Optional[str]:
    """
    Check if the message contains any greeting keyword.
    Returns the greeting reply, or None.
    """
    norm_msg = normalize_arabic(message)

    for key, reply in GREETINGS.items():
        if normalize_arabic(key) in norm_msg:
            return reply

    return None


def keyword_match(message: str) -> Optional[str]:
    """
    Check if any keyword from KEYWORDS appears in the message.
    If found, return the associated Q&A response.

    Keywords are sorted by length (longest first) so that multi-word
    phrases like "كام يوم" are checked before shorter ambiguous ones.

    Example: "بكام المنتج" contains "بكام" → price keyword → return price answer
    Example: "الشحن بياخد كام يوم" contains "بياخد" → delivery keyword → return delivery answer
    """
    norm_msg = normalize_arabic(message)

    for question, keywords in KEYWORDS.items():
        # Sort keywords by length descending: check longer phrases first
        # This prevents "كام" (price) from matching before "كام يوم" (delivery)
        sorted_keywords = sorted(keywords, key=lambda k: len(k), reverse=True)
        for kw in sorted_keywords:
            norm_kw = normalize_arabic(kw)
            if norm_kw and norm_kw in norm_msg:
                return QA_RESPONSES.get(question, FALLBACK_RESPONSE)

    return None


def similarity_match(message: str) -> Optional[str]:
    """
    Use difflib.get_close_matches to find the closest question key.
    This handles typos and paraphrasing that exact/keyword matching can miss.

    cutoff=0.55 means at least 55% similarity is required for a match.
    """
    norm_msg = normalize_arabic(message)

    # Combine all keys from both dictionaries
    all_keys = list(GREETINGS.keys()) + list(QA_RESPONSES.keys())
    norm_keys = [normalize_arabic(k) for k in all_keys]

    # Find the closest match from all known questions
    matches = difflib.get_close_matches(norm_msg, norm_keys, n=1, cutoff=0.55)

    if matches:
        matched_norm = matches[0]
        # Find the original key that normalized to this match
        for original_key in all_keys:
            if normalize_arabic(original_key) == matched_norm:
                # Return from the correct dictionary
                if original_key in GREETINGS:
                    return GREETINGS[original_key]
                if original_key in QA_RESPONSES:
                    return QA_RESPONSES[original_key]

    return None


def get_bot_reply(message: str) -> str:
    """
    Main function to get the bot's reply for a given user message.

    Matching order:
      1. Exact match (fastest and most precise)
      2. Greeting match (checks if greeting keyword is contained)
      3. Keyword match (topic-based keyword detection)
      4. Similarity match (fuzzy string matching using difflib)
      5. Fallback (if nothing else matched)

    This uses simple NLP-based smart replies using keyword and similarity matching.
    """
    if not message or not message.strip():
        return FALLBACK_RESPONSE

    # Step 1: Exact match
    reply = exact_match(message)
    if reply:
        return reply

    # Step 2: Greeting match
    reply = greeting_match(message)
    if reply:
        return reply

    # Step 3: Keyword match
    reply = keyword_match(message)
    if reply:
        return reply

    # Step 4: Similarity match
    reply = similarity_match(message)
    if reply:
        return reply

    # Step 5: Fallback
    return FALLBACK_RESPONSE
