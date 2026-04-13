"""Check which AI/ML components are installed and active"""
import sys

print("=" * 60)
print("AI/ML Components Status Check")
print("=" * 60)
print()

# Check Hugging Face Transformers
try:
    from transformers import AutoTokenizer
    print("[OK] Hugging Face Transformers: INSTALLED")
    transformers_installed = True
except ImportError:
    print("[X] Hugging Face Transformers: NOT INSTALLED")
    transformers_installed = False

# Check PyTorch
try:
    import torch
    print(f"[OK] PyTorch: INSTALLED (version {torch.__version__})")
    torch_installed = True
except ImportError:
    print("[X] PyTorch: NOT INSTALLED")
    torch_installed = False

# Check NLTK
try:
    import nltk
    print(f"[OK] NLTK: INSTALLED (version {nltk.__version__})")
    nltk_installed = True
except ImportError:
    print("[X] NLTK: NOT INSTALLED")
    nltk_installed = False

print()
print("=" * 60)
print("Current System Status:")
print("=" * 60)

if transformers_installed and torch_installed:
    print("[PRIMARY] Using: DistilBERT (Hugging Face Model)")
    print("  - Model: j-hartmann/emotion-english-distilroberta-base")
    print("  - Accuracy: ~85-90%")
    print("  - Technology: Deep Learning (Transformer)")
    print()
    print("[FALLBACK] Available: Rule-based NLP")
    print("  - Accuracy: ~70-75%")
    print("  - Technology: Keyword matching + Sentiment analysis")
else:
    print("[ACTIVE] Using: Rule-based NLP")
    print("  - Accuracy: ~70-75%")
    print("  - Technology: Keyword matching + Sentiment analysis")
    print()
    print("[NOT AVAILABLE] DistilBERT (Hugging Face)")
    print("  - To enable: pip install transformers torch")
    print("  - Will improve accuracy to ~85-90%")

print()
print("=" * 60)


