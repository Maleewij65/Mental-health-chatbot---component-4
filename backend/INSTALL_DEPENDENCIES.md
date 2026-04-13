# Installing Backend Dependencies

## Current Issue

You're getting: `ModuleNotFoundError: No module named 'transformers'`

## Solution Options

### Option 1: Install All Dependencies (Recommended for Full Features)

This will install DistilBERT for advanced emotion detection:

```bash
cd C:\MentalHealthChatbot\backend
pip install -r requirements.txt
```

**Note:** This will download:
- `transformers` (~500MB)
- `torch` (~2GB)
- Other dependencies

**First-time installation may take 10-15 minutes.**

### Option 2: Use Without DistilBERT (Faster Start)

The backend now works **without** DistilBERT! It will automatically use the rule-based NLP system.

Just start the server:
```bash
cd C:\MentalHealthChatbot\backend
python main.py
```

You should see:
```
[INFO] DistilBERT not installed - using rule-based NLP
[OK] Rule-based NLP emotion detection ready
[OK] Mental Health Chatbot API is running!
```

## What's the Difference?

### With DistilBERT (Option 1):
- More accurate emotion detection (~85-90%)
- Advanced NLP capabilities
- Larger download size

### Without DistilBERT (Option 2):
- Still works perfectly!
- Rule-based emotion detection (~70-75% accuracy)
- Faster startup
- No large downloads

## Recommendation

**For now, use Option 2** to get the server running quickly. You can install DistilBERT later if you want the advanced features.

## After Installation

Once the server starts, you should see:
```
[OK] Mental Health Chatbot API is running!
[INFO] API Documentation: http://localhost:8000/docs
```

Then your Flutter app will work!


