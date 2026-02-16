"""
Voice Bot for Pretty Good AI Engineering Challenge
Automated patient simulator that calls and tests the AI agent
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, List, Optional
from openai import OpenAI
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
from dotenv import load_dotenv
import requests

# Load environment variables
load_dotenv()

class VoiceBot:
    """Main voice bot class for making calls and managing conversations"""
    
    def __init__(self):
        # Initialize API clients
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.twilio_client = Client(
            os.getenv('TWILIO_ACCOUNT_SID'),
            os.getenv('TWILIO_AUTH_TOKEN')
        )
        self.twilio_number = os.getenv('TWILIO_PHONE_NUMBER')
        self.test_number = '+18054398008'  # Pretty Good AI test line
        self.webhook_url = os.getenv('WEBHOOK_URL')  # Your ngrok/server URL
        
        # Storage
        self.transcripts_dir = 'transcripts'
        self.bugs_found = []
        os.makedirs(self.transcripts_dir, exist_ok=True)
        
    def generate_scenario(self, scenario_type: str) -> Dict:
        """Generate a realistic patient scenario using GPT-4"""
        
        scenarios_prompts = {
            'scheduling': """Generate a realistic patient requesting to schedule an appointment.
            Include: patient name, preferred date/time, reason for visit, insurance info.
            Make it conversational and natural.""",
            
            'rescheduling': """Generate a realistic patient wanting to reschedule an existing appointment.
            Include: patient name, current appointment details, new preferred time, reason for rescheduling.""",
            
            'cancellation': """Generate a realistic patient canceling an appointment.
            Include: patient name, appointment details, reason for cancellation.""",
            
            'refill': """Generate a realistic patient requesting a medication refill.
            Include: patient name, medication name, pharmacy, urgency level.""",
            
            'office_hours': """Generate a realistic patient asking about office hours, location, or directions.
            Make it conversational.""",
            
            'insurance': """Generate a realistic patient with insurance questions.
            Include: insurance provider, coverage questions, billing concerns.""",
            
            'edge_case_confusing': """Generate a confused patient who speaks unclearly, changes their mind,
            or has multiple overlapping requests. Test the AI's handling of ambiguity.""",
            
            'edge_case_urgent': """Generate an urgent patient scenario with time pressure.
            Test how the AI handles urgency and prioritization.""",
            
            'edge_case_complex': """Generate a complex scenario with multiple interrelated requests
            (scheduling + refill + insurance question). Test multi-task handling.""",
            
            'edge_case_technical': """Generate a patient who is having trouble hearing, has connection issues,
            or asks the AI to repeat things multiple times."""
        }
        
        prompt = f"""{scenarios_prompts.get(scenario_type, scenarios_prompts['scheduling'])}

Return ONLY a JSON object with these fields:
{{
    "patient_name": "full name",
    "scenario_type": "{scenario_type}",
    "initial_greeting": "what patient says first",
    "key_information": ["list", "of", "key", "details"],
    "expected_questions": ["questions the AI should ask"],
    "success_criteria": "what constitutes successful handling"
}}"""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are generating realistic patient scenarios for testing medical office AI. Be natural and conversational."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.8
        )
        
        return json.loads(response.choices[0].message.content)
    
    def generate_patient_response(self, scenario: Dict, conversation_history: List[Dict], agent_last_said: str) -> str:
        """Generate patient's next response based on conversation context"""
        
        prompt = f"""You are role-playing as a patient in a medical office call.

SCENARIO: {json.dumps(scenario, indent=2)}

CONVERSATION SO FAR:
{self._format_conversation(conversation_history)}

THE AI AGENT JUST SAID: "{agent_last_said}"

Generate the patient's natural response. Consider:
- Answer questions directly and naturally
- Provide information from the scenario when asked
- Act like a real person (um, uh, pauses are okay)
- If the agent misunderstood, clarify politely
- If the agent is doing well, cooperate
- End the call naturally when your needs are met

Return ONLY the patient's next words (no quotes, no labels, just what they'd say)."""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a realistic patient simulator. Respond naturally."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    
    def detect_bugs(self, conversation: List[Dict], scenario: Dict) -> List[Dict]:
        """Analyze conversation for bugs and quality issues"""
        
        conversation_text = self._format_conversation(conversation)
        
        prompt = f"""Analyze this medical office AI conversation for bugs and quality issues.

EXPECTED SCENARIO: {json.dumps(scenario, indent=2)}

ACTUAL CONVERSATION:
{conversation_text}

Identify:
1. INCORRECT RESPONSES: Wrong information, hallucinations, incorrect scheduling
2. COMPREHENSION FAILURES: Misunderstanding patient requests
3. AWKWARD PHRASING: Unnatural, robotic, or confusing language
4. MISSING CONFIRMATIONS: Not confirming critical details
5. POLICY VIOLATIONS: Medical/HIPAA concerns, inappropriate responses
6. USER EXPERIENCE: Poor conversation flow, excessive repetition
7. EDGE CASE HANDLING: How it handled complexity, urgency, ambiguity

Return JSON array of bugs found:
[
    {{
        "severity": "critical|high|medium|low",
        "category": "category from above",
        "description": "clear description",
        "evidence": "exact quote from conversation",
        "turn_number": number
    }}
]

If no bugs found, return empty array []."""

        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a QA analyst for medical AI systems. Be thorough but fair."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        result = json.loads(response.choices[0].message.content)
        return result.get('bugs', []) if isinstance(result, dict) else result
    
    def _format_conversation(self, conversation: List[Dict]) -> str:
        """Format conversation history for prompts"""
        formatted = []
        for i, turn in enumerate(conversation, 1):
            speaker = turn.get('speaker', 'Unknown')
            text = turn.get('text', '')
            formatted.append(f"Turn {i} - {speaker}: {text}")
        return '\n'.join(formatted)
    
    def transcribe_audio(self, audio_url: str) -> str:
        """Transcribe audio using OpenAI Whisper"""
        try:
            # Download audio file
            response = requests.get(audio_url)
            audio_path = f"/tmp/audio_{int(time.time())}.wav"
            with open(audio_path, 'wb') as f:
                f.write(response.content)
            
            # Transcribe
            with open(audio_path, 'rb') as audio_file:
                transcription = self.openai_client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file
                )
            
            os.remove(audio_path)
            return transcription.text
        except Exception as e:
            print(f"Transcription error: {e}")
            return "[Transcription failed]"
    
    def save_transcript(self, call_sid: str, scenario: Dict, conversation: List[Dict], bugs: List[Dict]):
        """Save call transcript and analysis"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{self.transcripts_dir}/call_{timestamp}_{call_sid[-8:]}.json"
        
        data = {
            'call_sid': call_sid,
            'timestamp': timestamp,
            'scenario': scenario,
            'conversation': conversation,
            'bugs_found': bugs,
            'metadata': {
                'total_turns': len(conversation),
                'duration_estimate': len(conversation) * 10,  # rough estimate
                'bug_count': len(bugs)
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Transcript saved: {filename}")
        return filename
    
    def make_call(self, scenario_type: str) -> Dict:
        """Execute a single test call"""
        
        print(f"\n{'='*60}")
        print(f"Starting call - Scenario: {scenario_type}")
        print(f"{'='*60}")
        
        # Generate scenario
        scenario = self.generate_scenario(scenario_type)
        print(f"\nScenario generated: {scenario.get('patient_name')}")
        print(f"Initial request: {scenario.get('initial_greeting')}")
        
        # Make call using Twilio
        try:
            call = self.twilio_client.calls.create(
                to=self.test_number,
                from_=self.twilio_number,
                url=f"{self.webhook_url}/voice",
                status_callback=f"{self.webhook_url}/status",
                status_callback_event=['completed'],
                record=True,
                method='POST'
            )
            
            print(f"Call initiated: {call.sid}")
            
            # Store call data for webhook processing
            call_data = {
                'call_sid': call.sid,
                'scenario': scenario,
                'conversation': [],
                'start_time': datetime.now().isoformat()
            }
            
            # Save to temp storage (in production, use database)
            with open(f'/tmp/call_{call.sid}.json', 'w') as f:
                json.dump(call_data, f)
            
            return {
                'success': True,
                'call_sid': call.sid,
                'scenario': scenario
            }
            
        except Exception as e:
            print(f"Call failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def run_test_suite(self, num_calls: int = 10):
        """Run a full test suite with multiple scenarios"""
        
        scenario_types = [
            'scheduling',
            'rescheduling', 
            'cancellation',
            'refill',
            'office_hours',
            'insurance',
            'edge_case_confusing',
            'edge_case_urgent',
            'edge_case_complex',
            'edge_case_technical'
        ]
        
        results = []
        for i in range(num_calls):
            scenario_type = scenario_types[i % len(scenario_types)]
            result = self.make_call(scenario_type)
            results.append(result)
            
            # Rate limiting - wait between calls
            if i < num_calls - 1:
                print("\nWaiting 30 seconds before next call...")
                time.sleep(30)
        
        return results


if __name__ == "__main__":
    bot = VoiceBot()
    
    # Run test suite
    print("Voice Bot Test Suite Starting...")
    print(f"Target: {bot.test_number}")
    print(f"From: {bot.twilio_number}")
    
    results = bot.run_test_suite(num_calls=10)
    
    print("\n" + "="*60)
    print("Test Suite Complete!")
    print(f"Successful calls: {sum(1 for r in results if r.get('success'))}/{len(results)}")
    print("="*60)
