# Free API Setup Guide 🆓

ContentForge now supports **free AI APIs**! You can use Google Gemini (completely free) or other providers.

## 🎯 Quick Start with Google Gemini (FREE)

### Step 1: Get Your Free Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy your API key

### Step 2: Configure the Backend

Edit `backend/.env` and set:

```bash
# Use Gemini as the AI provider
AI_PROVIDER=gemini

# Add your free Gemini API key
GEMINI_API_KEY=your_actual_api_key_here
```

### Step 3: Start the Application

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Frontend (in another terminal)
cd frontend
npm run dev
```

That's it! You're ready to generate content for free! 🎉

## 📋 Supported AI Providers

### 1. Google Gemini (Recommended - FREE) ⭐
- **Cost**: Completely free
- **Get API Key**: https://makersuite.google.com/app/apikey
- **Rate Limits**: Generous free tier
- **Quality**: Excellent for content generation

### 2. Anthropic Claude
- **Cost**: Paid (pay-as-you-go)
- **Get API Key**: https://console.anthropic.com/
- **Quality**: Premium quality

### 3. OpenAI GPT
- **Cost**: Paid (has free credits for new users)
- **Get API Key**: https://platform.openai.com/api-keys
- **Quality**: Very good

## 🔧 Switching Between Providers

Edit `backend/.env`:

```bash
# Use Gemini (free)
AI_PROVIDER=gemini
GEMINI_API_KEY=your_key

# Or use Anthropic Claude
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_key

# Or use OpenAI
AI_PROVIDER=openai
OPENAI_API_KEY=your_key

# Auto-detect (uses first available API key)
AI_PROVIDER=auto
```

## 💡 Why Gemini?

- ✅ **100% Free** - No credit card required
- ✅ **Generous Rate Limits** - Perfect for development and testing
- ✅ **High Quality** - Excellent content generation
- ✅ **Easy Setup** - Just get an API key and you're done
- ✅ **No Expiration** - Free tier doesn't expire

## 🚀 Example .env Configuration

```bash
# AI Provider Configuration
AI_PROVIDER=gemini

# Google Gemini API (FREE)
GEMINI_API_KEY=AIzaSy...your_key_here

# Optional: Other providers (leave empty if not using)
ANTHROPIC_API_KEY=
OPENAI_API_KEY=

MAX_TOKENS=4096
```

## 📝 Notes

- The project defaults to Gemini if no provider is specified
- You only need to set the API key for the provider you want to use
- All providers use the same interface, so switching is seamless
- Gemini is recommended for getting started quickly and for free usage

## 🆘 Troubleshooting

**Error: "GEMINI_API_KEY environment variable not set"**
- Make sure you've added your API key to `backend/.env`
- Restart the backend server after adding the key

**Error: "Invalid API key"**
- Verify your API key is correct
- Make sure there are no extra spaces in the `.env` file
- Get a new API key from https://makersuite.google.com/app/apikey

**Want to use a different provider?**
- Just change `AI_PROVIDER` in `.env` to `anthropic` or `openai`
- Add the corresponding API key
- Restart the server

---

**Enjoy free AI-powered content generation!** 🎨✨

