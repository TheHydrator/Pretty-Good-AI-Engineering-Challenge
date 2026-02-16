from twilio.rest import Client
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import requests
from datetime import datetime

load_dotenv()

twilio_client = Client(
    os.getenv('TWILIO_ACCOUNT_SID'),
    os.getenv('TWILIO_AUTH_TOKEN')
)

openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

# Get recent calls
calls = twilio_client.calls.list(limit=10)

os.makedirs('transcripts', exist_ok=True)

for i, call in enumerate(calls, 1):
    print(f"\n{'='*60}")
    print(f"Processing call {i}/10: {call.sid}")
    print(f"Duration: {call.duration} seconds")

    # Get recording
    recordings = twilio_client.recordings.list(call_sid=call.sid)

    if not recordings:
        print("No recording found")
        continue

    recording = recordings[0]

    # Download audio
    audio_url = f"https://api.twilio.com{recording.uri.replace('.json', '.mp3')}"

    print(f"Downloading recording...")
    auth = (os.getenv('TWILIO_ACCOUNT_SID'), os.getenv('TWILIO_AUTH_TOKEN'))
    response = requests.get(audio_url, auth=auth)

    audio_file = f"/tmp/call_{call.sid}.mp3"
    with open(audio_file, 'wb') as f:
        f.write(response.content)

    # Transcribe with Whisper
    print(f"Transcribing...")
    with open(audio_file, 'rb') as f:
        transcript = openai_client.audio.transcriptions.create(
            model="whisper-1",
            file=f
        )

    print(f"Transcript: {transcript.text}")

    # Save
    transcript_data = {
        'call_sid': call.sid,
        'duration': call.duration,
        'timestamp': datetime.now().isoformat(),
        'transcript': transcript.text,
        'recording_url': audio_url
    }

    filename = f"transcripts/call_{i:02d}_{call.sid[-8:]}.json"
    with open(filename, 'w') as f:
        json.dump(transcript_data, f, indent=2)

    print(f"Saved to: {filename}")

    # Cleanup
    os.remove(audio_file)

print(f"\n{'='*60}")
print("All transcripts processed!")
print("Check the transcripts/ folder")