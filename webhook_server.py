"""
Flask webhook server for handling Twilio voice callbacks
This receives real-time call events and manages the conversation flow
"""
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from twilio.twiml.voice_response import VoiceResponse, Gather
import json
import os
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# In-memory conversation storage (use Redis/DB in production)
conversations = {}

@app.route('/voice', methods=['POST'])
def voice_webhook():
    """Initial webhook when call connects"""
    response = VoiceResponse()
    call_sid = request.form.get('CallSid')
    
    print(f"Call connected: {call_sid}")
    
    # Load scenario for this call
    try:
        with open(f'/tmp/call_{call_sid}.json', 'r') as f:
            call_data = json.load(f)
        
        scenario = call_data['scenario']
        initial_message = scenario['initial_greeting']
        
        # Initialize conversation
        conversations[call_sid] = {
            'scenario': scenario,
            'turns': [],
            'state': 'started'
        }
        
        # Patient speaks first
        response.say(initial_message, voice='Polly.Joanna')
        
        # Listen for AI agent's response
        gather = Gather(
            input='speech',
            action='/handle_speech',
            method='POST',
            speech_timeout='auto',
            speech_model='phone_call',
            enhanced=True
        )
        response.append(gather)
        
        # Record the call
        response.record(
            max_length=300,
            transcribe=True,
            transcribe_callback='/transcription'
        )
        
    except Exception as e:
        print(f"Error in voice webhook: {e}")
        response.say("I'm having trouble connecting. Goodbye.")
        response.hangup()
    
    return str(response), 200, {'Content-Type': 'text/xml'}


@app.route('/handle_speech', methods=['POST'])
def handle_speech():
    """Process AI agent's speech and generate patient response"""
    response = VoiceResponse()
    call_sid = request.form.get('CallSid')
    agent_speech = request.form.get('SpeechResult', '')
    
    print(f"Agent said: {agent_speech}")
    
    if call_sid not in conversations:
        response.say("I'm sorry, I lost track of our conversation. Goodbye.")
        response.hangup()
        return str(response), 200, {'Content-Type': 'text/xml'}
    
    conv = conversations[call_sid]
    
    # Record agent's turn
    conv['turns'].append({
        'speaker': 'Agent',
        'text': agent_speech,
        'timestamp': request.form.get('Timestamp')
    })
    
    # Generate patient's response
    try:
        patient_response = generate_patient_response(
            conv['scenario'],
            conv['turns'],
            agent_speech
        )
        
        # Record patient's turn
        conv['turns'].append({
            'speaker': 'Patient',
            'text': patient_response,
            'timestamp': request.form.get('Timestamp')
        })
        
        print(f"Patient responds: {patient_response}")
        
        # Check if conversation should end
        should_end = check_conversation_end(patient_response, conv['turns'])
        
        if should_end or len(conv['turns']) > 20:  # Max 20 turns
            response.say(patient_response, voice='Polly.Joanna')
            response.say("Thanks for your help. Goodbye!", voice='Polly.Joanna')
            response.hangup()
            conv['state'] = 'completed'
        else:
            # Continue conversation
            response.say(patient_response, voice='Polly.Joanna')
            
            gather = Gather(
                input='speech',
                action='/handle_speech',
                method='POST',
                speech_timeout='auto',
                speech_model='phone_call',
                enhanced=True
            )
            response.append(gather)
    
    except Exception as e:
        print(f"Error generating response: {e}")
        response.say("I need to go now. Goodbye.")
        response.hangup()
        conv['state'] = 'error'
    
    return str(response), 200, {'Content-Type': 'text/xml'}


@app.route('/status', methods=['POST'])
def status_callback():
    """Handle call status updates"""
    call_sid = request.form.get('CallSid')
    call_status = request.form.get('CallStatus')
    
    print(f"Call {call_sid} status: {call_status}")
    
    if call_status == 'completed' and call_sid in conversations:
        # Save final transcript
        save_final_transcript(call_sid)
    
    return '', 200


@app.route('/transcription', methods=['POST'])
def transcription_callback():
    """Handle Twilio transcription callbacks"""
    call_sid = request.form.get('CallSid')
    transcription = request.form.get('TranscriptionText')
    
    print(f"Received transcription for {call_sid}")
    
    if call_sid in conversations:
        conversations[call_sid]['full_transcription'] = transcription
    
    return '', 200


def generate_patient_response(scenario, conversation_history, agent_last_said):
    """Generate contextual patient response using GPT"""
    
    history_text = '\n'.join([
        f"{turn['speaker']}: {turn['text']}" 
        for turn in conversation_history[-6:]  # Last 6 turns for context
    ])
    
    prompt = f"""You are role-playing as a patient calling a medical office.

SCENARIO: {scenario['patient_name']} - {scenario['scenario_type']}
Request: {scenario['initial_greeting']}
Key info to provide: {', '.join(scenario.get('key_information', []))}

CONVERSATION:
{history_text}

The receptionist just said: "{agent_last_said}"

Respond naturally as the patient would. Be conversational, answer questions directly, and stay in character. 
If your needs are fully met and confirmed, politely end the call by saying "goodbye". Keep responses under 30 words.

Patient's response:"""

    response = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a patient simulator. Respond naturally and concisely."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=100
    )
    
    return response.choices[0].message.content.strip()


def check_conversation_end(patient_response, conversation_history):
    """Determine if conversation should end"""

    # Removed common pleasantries ('thanks', 'great', 'perfect')
    # so the bot doesn't hang up just for being polite.
    end_phrases = [
        'goodbye', 'bye', "that's all", "that is all",
        'have a good day', 'no further questions'
    ]

    response_lower = patient_response.lower()

    # Check if patient used a hard end phrase
    if any(phrase in response_lower for phrase in end_phrases):
        # Increased minimum turns from 4 to 12 to ensure a full conversation
        if len(conversation_history) >= 12:
            return True

    return False


def save_final_transcript(call_sid):
    """Save conversation to file and run bug detection"""
    from voice_bot import VoiceBot
    
    if call_sid not in conversations:
        return
    
    conv = conversations[call_sid]
    bot = VoiceBot()
    
    # Detect bugs
    bugs = bot.detect_bugs(conv['turns'], conv['scenario'])
    
    # Save transcript
    bot.save_transcript(
        call_sid=call_sid,
        scenario=conv['scenario'],
        conversation=conv['turns'],
        bugs=bugs
    )
    
    print(f"Final transcript saved for {call_sid}")
    print(f"Bugs found: {len(bugs)}")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
