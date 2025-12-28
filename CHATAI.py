import requests
import json
import uuid
import gzip
from io import BytesIO

# ================================
# CONFIG
# ================================

API_URL = "https://pixeldojo.ai/api/help-system/chat"
REFERER = "https://pixeldojo.ai/ai-chat-online-free-no-login"

# ================================
# FUNCTIONS
# ================================

def new_session_id():
    """Create anonymous session ID"""
    return "anon_" + uuid.uuid4().hex[:12]


def build_headers():
    return {
        "User-Agent": (
            "Mozilla/5.0 (Linux; Android 10) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/132.0.0.0 Mobile Safari/537.36"
        ),
        "Accept": "*/*",
        "Accept-Encoding": "gzip",
        "Content-Type": "application/json",
        "Origin": "https://pixeldojo.ai",
        "Referer": REFERER,
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Dest": "empty",
        "Accept-Language": "en-US,en;q=0.9",
    }


def decode_response(resp):
    raw = resp.content

    try:
        if raw[:2] == b"\x1f\x8b":
            text = gzip.GzipFile(fileobj=BytesIO(raw)).read()
        else:
            text = raw

        return text.decode("utf-8", errors="ignore")

    except Exception as e:
        return f"[ERROR] Decode failed: {e}"


def send_message(session, user_id, message):
    payload = {
        "messages": [
            {
                "role": "user",
                "content": message
            }
        ],
        "userId": user_id
    }

    response = session.post(
        API_URL,
        headers=build_headers(),
        data=json.dumps(payload),
        timeout=30
    )

    print("[INFO] Status:", response.status_code)

    text = decode_response(response)

    try:
        data = json.loads(text)
        return data.get("message", text)
    except json.JSONDecodeError:
        return text


# ================================
# MAIN
# ================================

def main():
    session = requests.Session()
    user_id = new_session_id()

    print("=" * 50)
    print(" AI CHAT STARTED ")
    print(" Session:", user_id)
    print(" Type 'exit' to quit")
    print("=" * 50)

    while True:
        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit"]:
            print("Bye 👋")
            break

        reply = send_message(session, user_id, user_input)

        print("\nAI:")
        print(reply)
        print("-" * 50)


if __name__ == "__main__":
    main()
