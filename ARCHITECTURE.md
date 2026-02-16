# Architecture Documentation

## System Design

This voice bot testing system uses a **bidirectional real-time conversation architecture** that enables truly dynamic interactions with the AI agent being tested.

### Core Architecture

The system operates across three layers:

1. **Call Orchestration Layer** (`voice_bot.py`)
   - Generates diverse patient scenarios using GPT-4 to create realistic, unpredictable test cases
   - Initiates calls through Twilio's telephony API
   - Manages test suite execution with proper rate limiting
   - Performs post-call analysis and bug detection

2. **Real-Time Interaction Layer** (`webhook_server.py`)
   - Receives Twilio webhook callbacks during active calls
   - Generates contextual patient responses in real-time based on what the AI agent actually says
   - Maintains conversation state across multiple turns
   - Determines natural conversation endpoints

3. **Analysis Layer**
   - Transcribes complete conversations using OpenAI Whisper
   - Applies GPT-4-powered quality analysis to detect bugs
   - Categorizes issues by severity and type
   - Generates structured reports

### Key Design Decisions

**Decision 1: Dynamic vs. Scripted Conversations**

I chose to build a **dynamic conversation system** where the patient bot generates responses in real-time based on the AI agent's actual speech, rather than following a predetermined script.

*Why?* Scripted conversations would only test the AI's ability to handle predictable inputs. Real patients don't follow scripts - they respond to what's said to them. This approach finds bugs that would never surface in scripted testing, like:
- How the AI handles unexpected follow-up questions
- Whether it adapts when patients provide information in different orders
- If it can recover when it misunderstands something

**Decision 2: GPT-4 for Scenario Generation**

Patient scenarios are generated fresh for each call rather than using a fixed database.

*Why?* This creates natural variety - different names, dates, details, phrasing. The AI agent being tested can't "memorize" test cases. It also makes it trivial to scale from 10 to 1000 tests without manually writing scenarios.

**Decision 3: Separate Bug Detection Pass**

Bug analysis happens after the call completes, using the full conversation transcript, rather than trying to detect issues in real-time.

*Why?* Real-time bug detection would need to be very fast (sub-second) to avoid awkward pauses, limiting analysis depth. Post-call analysis can take 3-5 seconds and use GPT-4's full reasoning to catch subtle issues like: inconsistent information across turns, missed confirmation of critical details, or awkward conversation flow.

**Decision 4: Twilio + OpenAI Stack**

I chose Twilio for telephony and OpenAI for intelligence rather than alternatives like Vocode, ElevenLabs, or custom WebRTC.

*Why?* 
- **Twilio**: Production-grade reliability, excellent documentation, phone number provisioning in minutes, webhook-based architecture is simple and debuggable
- **OpenAI**: Best-in-class models for this use case - GPT-4 for nuanced scenario/bug analysis, Whisper for medical terminology accuracy, proven reliability
- **Alternative considered**: Vocode would combine these but adds abstraction that makes debugging harder when things go wrong

### Data Flow

```
[Voice Bot] → Generate Scenario → [GPT-4]
     ↓
[Voice Bot] → Initiate Call → [Twilio]
     ↓
[Twilio] → Call Connects → [Pretty Good AI Agent]
     ↓
[Agent Speaks] → [Twilio Webhook] → [Flask Server]
     ↓
[Flask] → Generate Response → [GPT-4o-mini]
     ↓
[GPT Response] → [TwiML] → [Patient Speaks]
     ↓
(Repeat conversation loop)
     ↓
[Call Ends] → Record → [Transcription]
     ↓
[Full Transcript] → Bug Analysis → [GPT-4]
     ↓
[Structured Output] → JSON Files
```

## Scalability Considerations

**Current Limitations:**
- In-memory conversation storage (lost on restart)
- Sequential call execution (no parallelization)
- Manual webhook URL configuration

**Production Path:**
- Replace in-memory dict with Redis for conversation state
- Queue-based architecture for parallel call execution
- Automated webhook deployment (serverless functions)
- Real-time monitoring dashboard
- Cost tracking and budget alerts

## Error Handling Philosophy

The system is designed to **fail gracefully and continue testing** rather than stopping on first error:
- API failures are logged but don't halt the test suite
- Individual call failures are recorded and reported
- Webhook errors trigger polite call termination
- Missing transcriptions are marked but don't block bug analysis

This ensures that even if 2-3 calls fail, we still get useful data from the remaining 7-8 calls.

## Why This Approach Works

Traditional testing approaches for voice AI often use:
1. Pre-recorded audio clips (rigid, unrealistic)
2. Scripted conversation flows (predictable, limited coverage)
3. Manual testing by humans (expensive, not scalable)

This system combines the **realism of human testing** with the **scale and consistency of automation**. Each test call is unique yet realistic, exercises the AI in natural conversation, and captures issues that would surface in production.

The result: In ~10 calls, this bot can expose bugs that might take 100+ manual calls to discover, because it deliberately tests edge cases and unusual patterns that human testers might not think to try.
