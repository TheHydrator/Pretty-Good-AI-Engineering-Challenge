from twilio.rest import Client
import os
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()

client = Client(
    os.getenv('TWILIO_ACCOUNT_SID'),
    os.getenv('TWILIO_AUTH_TOKEN')
)

# Get recent calls
calls = client.calls.list(limit=10)

print(f"Found {len(calls)} recent calls\n")

for call in calls:
    print(f"Call SID: {call.sid}")
    print(f"From: {call._from}")  # Changed to _from
    print(f"To: {call.to}")
    print(f"Status: {call.status}")
    print(f"Duration: {call.duration} seconds")

    # Get recordings for this call
    recordings = client.recordings.list(call_sid=call.sid)

    if recordings:
        print(f"Recordings found: {len(recordings)}")
        for recording in recordings:
            print(f"  Recording URL: https://api.twilio.com{recording.uri.replace('.json', '.mp3')}")

    print("-" * 60)