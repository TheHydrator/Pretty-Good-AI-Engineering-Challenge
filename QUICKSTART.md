# Quick Start Guide - Get Running in 10 Minutes

## Prerequisites (2 minutes)

1. **Python 3.8+** - Check: `python3 --version`
2. **OpenAI API account** - Get key from: https://platform.openai.com/api-keys
3. **Twilio account** - Sign up at: https://www.twilio.com/try-twilio
4. **ngrok** (for local dev) - Download: https://ngrok.com/download

## Setup (5 minutes)

### Step 1: Clone and Install
```bash
git clone <your-repo-url>
cd voice-bot-challenge
chmod +x setup.sh
./setup.sh
```

### Step 2: Get API Keys

**OpenAI:**
1. Go to https://platform.openai.com/api-keys
2. Create new secret key
3. Copy it (starts with `sk-proj-...`)

**Twilio:**
1. Go to https://console.twilio.com
2. Copy Account SID from dashboard
3. Copy Auth Token (click "View" to reveal)
4. Go to Phone Numbers → Buy a number (or use trial number)
5. Copy phone number in format: `+1234567890`

### Step 3: Configure Environment
```bash
# Edit .env file
nano .env

# Add your keys:
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+1234567890
WEBHOOK_URL=https://your-ngrok-url.ngrok.io
```

## Run (3 minutes)

### Terminal 1: Start Webhook Server
```bash
source venv/bin/activate
python src/webhook_server.py
```

You should see:
```
* Running on http://0.0.0.0:5000
```

### Terminal 2: Start ngrok
```bash
ngrok http 5000
```

Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)

**Update .env:**
```bash
WEBHOOK_URL=https://abc123.ngrok.io
```

### Terminal 3: Run Tests
```bash
source venv/bin/activate
python src/voice_bot.py
```

## What Happens Next

1. Bot generates 10 different patient scenarios
2. Makes calls to `+18054398008` (Pretty Good AI test line)
3. Has realistic conversations with the AI agent
4. Records and transcribes each conversation
5. Analyzes for bugs automatically
6. Saves transcripts to `/transcripts/` folder

Each call takes ~1-3 minutes. Total runtime: ~30-45 minutes.

## Check Results

After calls complete:

```bash
# Generate bug report
python src/generate_bug_report.py

# View transcripts
ls -la transcripts/

# Read bug report
cat docs/BUG_REPORT.md
```

## Troubleshooting

**"Calls aren't connecting"**
- Check Twilio account has credit ($5+ recommended)
- Verify webhook URL is accessible: `curl $WEBHOOK_URL/voice`
- Check phone number format: must include country code

**"Webhook errors in logs"**
- Verify ngrok is running
- Check .env WEBHOOK_URL matches ngrok URL
- Restart webhook server after changing .env

**"No transcripts generated"**
- Check `/tmp/call_*.json` files exist
- Look for errors in webhook server logs
- Verify OpenAI API key is valid

**"API costs too high"**
- Default config uses cost-efficient models
- Expected cost: ~$0.70/call
- 10 calls ≈ $7 total

## Cost Breakdown

Per call (3 min average):
- Twilio: $0.04
- OpenAI GPT-4o-mini: $0.15
- OpenAI GPT-4: $0.50
- OpenAI Whisper: $0.02
- **Total: ~$0.70/call**

10 calls: **~$7.00** (well under $25 budget)

## Support

If stuck, check:
- `docs/TESTING_CHECKLIST.md` - Comprehensive troubleshooting
- `docs/ARCHITECTURE.md` - System design details
- `README.md` - Full documentation

Or email: kevin@prettygoodai.co with specific error messages.
