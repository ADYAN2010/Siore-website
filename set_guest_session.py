# set_guest_cookie.py
import os
import json
import uuid

GUEST_FILE = "guest_sessions.json"

# load existing guests
if os.path.exists(GUEST_FILE):
    with open(GUEST_FILE, "r") as f:
        guests = json.load(f)
else:
    guests = {}

# generate a new guest session
guest_id = str(uuid.uuid4())
guests[guest_id] = {
    "created_at": str(os.environ.get("GUEST_TIME", "now")),
    "cart": {}
}

# save back
with open(GUEST_FILE, "w") as f:
    json.dump(guests, f, indent=2)

print(f"Guest session created ✅ ID: {guest_id}")
print("Use this guest_id in a cookie for testing guest checkout.")
