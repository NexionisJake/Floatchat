# How to Get Your Google Gemini API Key

## Steps to Get Your Free Gemini API Key:

### 1. Visit Google AI Studio
Go to: https://aistudio.google.com/

### 2. Sign In
- Sign in with your Google account
- If you don't have one, create a free Google account

### 3. Get Your API Key
- Click on "Get API Key" in the left sidebar
- Click "Create API Key in new project" (or select an existing project)
- Copy the generated API key

### 4. Add to Your Project
Replace `PASTE_YOUR_API_KEY_HERE` in your `.env` file with the actual key:

```bash
GOOGLE_API_KEY="AIzaSy...your_actual_key_here"
```

## Important Security Notes:
- ⚠️ **Never commit your API key to Git**
- ⚠️ **Keep your .env file private**
- ⚠️ **Don't share your API key publicly**

## Rate Limits (Free Tier):
- 60 requests per minute
- 1,500 requests per day
- Perfect for development and testing!

## Cost:
- **Gemini 1.0 Pro is FREE** up to the rate limits
- No credit card required for the free tier

Once you have your API key, update the .env file and restart the server!
