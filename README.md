# Voice Bot Testing System - Pretty Good AI Challenge

An automated voice bot that calls Pretty Good AI's test line (805-439-8008) to simulate patient scenarios, identify bugs, and evaluate conversation quality.

## Quick Start

### 1. Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd voice-bot-challenge

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Required API Keys

- **OpenAI API Key**: For GPT-4 (scenario generation, patient responses) and Whisper (transcription)
- **Twilio Account**: For telephony (Account SID, Auth Token, Phone Number)
- **Webhook URL**: Public URL for Twilio callbacks (use ngrok for local testing)

### 3. Run the System

**Terminal 1 - Start webhook server:**
```bash
python src/webhook_server.py
```

**Terminal 2 - Expose webhook (if running locally):**
```bash
ngrok http 5000
# Copy the https URL to WEBHOOK_URL in .env
```

**Terminal 3 - Run test calls:**
```bash
python src/voice_bot.py
```

That's it! The bot will make 10 test calls with various scenarios.

## How It Works

The system consists of three main components:

### 1. Voice Bot (`voice_bot.py`)
- Generates realistic patient scenarios using GPT-4
- Initiates calls via Twilio API
- Manages test suite execution
- Performs bug detection and analysis

### 2. Webhook Server (`webhook_server.py`)
- Handles Twilio voice callbacks in real-time
- Generates contextual patient responses during calls
- Records conversation turns
- Manages call flow and termination

### 3. Analysis Pipeline
- Transcribes conversations using Whisper
- Detects bugs using GPT-4 analysis
- Saves structured transcripts with metadata
- Generates bug reports

## Test Scenarios

The bot tests 10 different scenarios:

1. **Simple appointment scheduling** - Basic booking flow
2. **Rescheduling** - Changing existing appointments
3. **Cancellation** - Canceling appointments with reasons
4. **Medication refill** - Prescription refill requests
5. **Office hours inquiry** - Questions about hours/location
6. **Insurance questions** - Coverage and billing queries
7. **Edge case: Confusing patient** - Tests ambiguity handling
8. **Edge case: Urgent request** - Tests priority handling
9. **Edge case: Complex multi-request** - Tests multi-tasking
10. **Edge case: Technical issues** - Tests error recovery

## Output Files

### Transcripts (`/transcripts/`)
Each call generates a JSON file containing:
- Full conversation with timestamps
- Original scenario details
- Detected bugs with severity levels
- Metadata (duration, turn count)

Example: `call_20250215_143022_a1b2c3d4.json`

### Bug Categories Detected

- **Incorrect Responses**: Wrong information, hallucinations
- **Comprehension Failures**: Misunderstanding requests
- **Awkward Phrasing**: Unnatural or confusing language
- **Missing Confirmations**: Not confirming critical details
- **Policy Violations**: HIPAA concerns, inappropriate responses
- **User Experience Issues**: Poor flow, excessive repetition
- **Edge Case Handling**: Response to complexity/urgency

## Architecture Decisions

### Why This Tech Stack?

**Twilio for Telephony**: Industry-standard, reliable phone API with excellent voice quality and webhook support for real-time interaction.

**OpenAI GPT-4 for Intelligence**: 
- Scenario generation creates realistic, varied patient interactions
- Real-time response generation maintains natural conversation flow
- Bug detection provides thorough, context-aware quality analysis

**Whisper for Transcription**: Superior accuracy for medical terminology and natural speech patterns.

**Flask for Webhooks**: Lightweight, easy to deploy, perfect for handling Twilio callbacks with minimal latency.

### Key Design Choices

1. **Dynamic Scenario Generation**: Rather than hardcoded scripts, scenarios are generated fresh each time, ensuring variety and realistic unpredictability.

2. **Real-Time Conversation**: The patient bot responds contextually based on what the AI agent actually says, not following a script. This tests the agent's ability to handle natural conversation.

3. **Structured Bug Detection**: Automated analysis categorizes issues by severity and type, making it actionable for developers.

4. **Modular Architecture**: Separate concerns (call initiation, webhook handling, analysis) for maintainability and testing.

## Cost Breakdown

Estimated costs for 10 calls:
- Twilio calls: ~$0.10/min × 3 min avg × 10 = $3.00
- OpenAI GPT-4o-mini: ~$0.15/call × 10 = $1.50
- OpenAI Whisper: ~$0.006/min × 30 min total = $0.18
- **Total: ~$5-7** (well under $25 budget)

## Troubleshooting

**Issue**: Calls not connecting
- Check Twilio phone number is verified
- Verify webhook URL is publicly accessible
- Check Twilio account has sufficient credits

**Issue**: Patient responses seem off
- Review scenario generation in logs
- Adjust GPT temperature in `generate_patient_response()`
- Check conversation history is being passed correctly

**Issue**: Transcriptions missing
- Enable call recording in Twilio console
- Verify transcription callback URL
- Check for Whisper API errors in logs

## Development Notes

- Uses GPT-4o-mini for speed and cost efficiency during calls
- GPT-4o for thorough bug analysis
- Implements 30-second delays between calls to avoid rate limits
- Maximum 20 turns per conversation to prevent infinite loops
- Automatic conversation termination when patient needs are met

## Next Steps for Production

- Replace in-memory storage with Redis/PostgreSQL
- Add retry logic for failed API calls
- Implement comprehensive logging with structured format
- Add real-time dashboard for monitoring calls
- Create automated bug report aggregation
- Add conversation quality metrics (CSAT simulation)
