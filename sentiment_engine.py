import torch
from transformers import pipeline

print("Loading AI model... please wait.")
sentiment_pipeline = pipeline(
    "sentiment-analysis",
    model="ElKulako/cryptobert",
    return_all_scores=False
)

def analyze_vibe(text_list, return_signed=False):
    """
    Takes a list of strings and returns:
        - vibe_score (0–100 scale)
        - optionally signed_score (-1 to +1 scale)
    """

    if not text_list:
        return (50.0, 0.0) if return_signed else 50.0

    results = sentiment_pipeline(text_list)

    signed_scores = []

    for res in results:
        label = res['label']
        confidence = float(res['score'])

        if label.lower() == 'bullish':
            signed = confidence
        elif label.lower() == 'bearish':
            signed = -confidence
        else:
            signed = 0.0

        signed_scores.append(signed)

    avg_signed = sum(signed_scores) / len(signed_scores)
    vibe_score = (avg_signed + 1) * 50

    vibe_score = round(vibe_score, 2)
    avg_signed = round(avg_signed, 4)

    if return_signed:
        return vibe_score, avg_signed
    else:
        return vibe_score


def analyze_single_text(text):
    result = sentiment_pipeline([text])[0]

    label = result['label']
    confidence = float(result['score'])

    if label.lower() == 'bullish':
        signed = confidence
    elif label.lower() == 'bearish':
        signed = -confidence
    else:
        signed = 0.0

    vibe_score = (signed + 1) * 50

    return {
        "text": text,
        "label": label,
        "confidence": round(confidence, 4),
        "signed_score": round(signed, 4),
        "vibe_score": round(vibe_score, 2)
    }
