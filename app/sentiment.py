from transformers import pipeline

analyzer = pipeline(
    "sentiment-analysis",
    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
)

def analyze_mood(commit_message: str) -> dict:
    result = analyzer(commit_message[:512])[0]
    label = result["label"].lower()
    score = round(result["score"], 3)

    if label == "positive" and score > 0.8:
        mood = "confident"
    elif label == "negative" and score > 0.75:
        mood = "stressed"
    elif label == "negative":
        mood = "frustrated"
    else:
        mood = "neutral"

    return {"mood": mood, "raw_label": label, "score": score}