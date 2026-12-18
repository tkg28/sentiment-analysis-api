from transformers import AutoModelForSequenceClassification, AutoTokenizer
import torch
import os
from config import MAX_LENGTH
from preprocessing import is_blank_or_number

LABEL_NAMES = ["ネガティブ", "ニュートラル", "ポジティブ"]


def load_model():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "model")

    model = AutoModelForSequenceClassification.from_pretrained(model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.eval()

    return model, tokenizer, device


def predict_sentiment(text, model, tokenizer, device):

    if is_blank_or_number(text):
        # モデルに通していないので、確信度はない
        return {
            "sentiment": "ニュートラル",
            "confidence": None
        }

    # 学習のときと同じ長さ（MAX_LENGTH トークン）で切る
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=MAX_LENGTH)
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        logits = model(**inputs).logits

    probs = torch.softmax(logits, dim=-1)
    pred = torch.argmax(probs).item()

    return {
        "sentiment": LABEL_NAMES[pred],
        "confidence": round(torch.max(probs).item(), 4)
    }
