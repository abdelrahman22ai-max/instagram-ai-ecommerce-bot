# app.py
# -------------------------------------------------------------------
# Main Flask application for the Instagram AI E-commerce Chatbot.
#
# Routes:
#   GET  /               → Redirect to simulator
#   GET  /simulator      → Browser-based chat simulator (no Instagram needed)
#   POST /chat           → API endpoint used by simulator to get bot reply
#   GET  /dashboard      → View all logged conversations and events
#   GET  /webhook        → Meta webhook verification endpoint
#   POST /webhook        → Receive Instagram messages/comments
#   POST /auto-post-demo → Demo endpoint to test the content publishing API
# -------------------------------------------------------------------

import os
import json
import datetime
import traceback

from flask import Flask, request, jsonify, render_template, redirect, url_for

import config
from ai import get_bot_reply
from instagram_api import InstagramAPI

# -------------------------------------------------------------------
# Create the Flask app
# -------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# -------------------------------------------------------------------
# Ensure the data/ directory exists at startup
# (We store logs here as .log files in JSON Lines format)
# -------------------------------------------------------------------
os.makedirs("data", exist_ok=True)

# Ensure log files exist (touch them if not present)
for log_path in [config.LOG_FILE, config.EVENT_LOG_FILE]:
    if not os.path.exists(log_path):
        open(log_path, "w", encoding="utf-8").close()

# -------------------------------------------------------------------
# Logging helpers
# -------------------------------------------------------------------

def log_conversation(source_type: str, sender_id: str, message: str, reply: str, status: str):
    """
    Append a single conversation record to the conversations log file.

    Each line is a JSON object (JSONL format) containing:
      - timestamp   : ISO 8601 datetime string
      - source_type : "dm", "comment", or "simulator"
      - sender_id   : Instagram user ID or simulator
      - message     : what the user said
      - reply       : what the bot replied
      - status      : "sent", "failed", or "simulator"
    """
    record = {
        "timestamp":   datetime.datetime.utcnow().isoformat() + "Z",
        "source_type": source_type,
        "sender_id":   sender_id,
        "message":     message,
        "reply":       reply,
        "status":      status,
    }
    try:
        with open(config.LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[LOG ERROR] Could not write conversation log: {e}")


def log_event(payload: dict):
    """
    Append a raw webhook event payload to the events log file.
    This helps debug what Instagram is sending us.
    """
    record = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "payload":   payload,
    }
    try:
        with open(config.EVENT_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"[LOG ERROR] Could not write event log: {e}")


def read_log_file(path: str) -> list:
    """
    Read a JSONL log file and return a list of records (dicts).
    Returns empty list if file is missing or has errors.
    """
    records = []
    if not os.path.exists(path):
        return records
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass  # Skip malformed lines
    except Exception as e:
        print(f"[READ ERROR] Could not read log: {e}")
    return records


# -------------------------------------------------------------------
# Routes
# -------------------------------------------------------------------

@app.route("/")
def index():
    """Redirect the root URL to the simulator page."""
    return redirect(url_for("simulator"))


@app.route("/simulator")
def simulator():
    """
    Render the browser-based Instagram simulator.
    The simulator lets you test the chatbot without real Instagram credentials.
    """
    return render_template("simulator.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    API endpoint called by the simulator's JavaScript.

    Expects JSON body:
      { "message": "...", "source_type": "dm" | "comment" }

    Returns JSON:
      { "reply": "...", "source_type": "..." }
    """
    data        = request.get_json(silent=True) or {}
    message     = data.get("message", "").strip()
    source_type = data.get("source_type", "simulator")

    if not message:
        return jsonify({"reply": "الرجاء إدخال رسالة.", "source_type": source_type})

    # Get bot reply using the NLP engine in ai.py
    reply = get_bot_reply(message)

    # Log this simulator interaction
    log_conversation(
        source_type=source_type,
        sender_id="simulator_user",
        message=message,
        reply=reply,
        status="simulator",
    )

    return jsonify({"reply": reply, "source_type": source_type})


@app.route("/dashboard")
def dashboard():
    """
    Render the admin dashboard showing all logged conversations and events.
    """
    conversations = read_log_file(config.LOG_FILE)
    events        = read_log_file(config.EVENT_LOG_FILE)

    # Compute summary statistics
    total    = len(conversations)
    dms      = sum(1 for c in conversations if c.get("source_type") == "dm")
    comments = sum(1 for c in conversations if c.get("source_type") == "comment")
    sim      = sum(1 for c in conversations if c.get("source_type") == "simulator")

    stats = {
        "total":     total,
        "dms":       dms,
        "comments":  comments,
        "simulator": sim,
        "events":    len(events),
    }

    # Show conversations in reverse chronological order
    conversations = list(reversed(conversations))

    return render_template(
        "dashboard.html",
        conversations=conversations,
        events=events,
        stats=stats,
    )


# -------------------------------------------------------------------
# Webhook Routes (Instagram / Meta)
# -------------------------------------------------------------------

@app.route("/webhook", methods=["GET"])
def webhook_verify():
    """
    Meta sends a GET request to verify our webhook URL.
    We must respond with hub.challenge if the verify token matches.

    Meta sends these query parameters:
      hub.mode        = "subscribe"
      hub.challenge   = a random number we must echo back
      hub.verify_token = the token we set in Meta Developer Dashboard
    """
    mode      = request.args.get("hub.mode")
    challenge = request.args.get("hub.challenge")
    token     = request.args.get("hub.verify_token")

    if mode == "subscribe" and token == config.VERIFY_TOKEN:
        print(f"[WEBHOOK] Verified successfully. Challenge: {challenge}")
        return challenge, 200
    else:
        print(f"[WEBHOOK] Verification FAILED. Token received: {token}")
        return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook_receive():
    """
    Instagram/Meta sends POST requests here when:
      - A user sends a Direct Message
      - A user comments on a post

    We parse the payload safely, get the bot reply, and attempt to send it back.
    The app never crashes even if the payload structure is unexpected.
    """
    payload = request.get_json(silent=True) or {}

    # Log the raw event first (always, even if parsing fails later)
    log_event(payload)

    instagram = InstagramAPI()

    try:
        # Instagram webhook payloads have this structure:
        # { "object": "instagram", "entry": [ { "messaging": [...] or "changes": [...] } ] }
        object_type = payload.get("object", "")

        if object_type not in ("instagram", "page"):
            return jsonify({"status": "ignored", "reason": "unknown object type"}), 200

        entries = payload.get("entry", [])

        for entry in entries:

            # ----------------------------------------------------------
            # Handle Direct Messages (DMs)
            # ----------------------------------------------------------
            messaging_events = entry.get("messaging", [])
            for event in messaging_events:
                sender_id = event.get("sender", {}).get("id", "unknown")
                msg_obj   = event.get("message", {})
                text      = msg_obj.get("text", "").strip()

                if not text:
                    continue  # Skip attachments, stickers, etc.

                print(f"[DM] From: {sender_id} | Message: {text}")
                reply  = get_bot_reply(text)
                result = instagram.send_dm(sender_id, reply)
                status = "sent" if result.get("ok") else "failed"

                log_conversation(
                    source_type="dm",
                    sender_id=sender_id,
                    message=text,
                    reply=reply,
                    status=status,
                )

            # ----------------------------------------------------------
            # Handle Comments on Posts
            # ----------------------------------------------------------
            changes = entry.get("changes", [])
            for change in changes:
                field = change.get("field", "")
                value = change.get("value", {})

                # Comment events have field = "comments"
                if field != "comments":
                    continue

                comment_id = value.get("id", "unknown")
                sender_id  = value.get("from", {}).get("id", "unknown")
                text       = value.get("text", "").strip()

                if not text:
                    continue

                print(f"[COMMENT] From: {sender_id} | Comment: {text}")
                reply  = get_bot_reply(text)
                result = instagram.reply_to_comment(comment_id, reply)
                status = "sent" if result.get("ok") else "failed"

                log_conversation(
                    source_type="comment",
                    sender_id=sender_id,
                    message=text,
                    reply=reply,
                    status=status,
                )

    except Exception as e:
        # Log the error but always return 200 to Meta (otherwise Meta retries endlessly)
        print(f"[WEBHOOK ERROR] {e}")
        print(traceback.format_exc())

    # Always return 200 OK to Meta to acknowledge receipt
    return jsonify({"status": "ok"}), 200


# -------------------------------------------------------------------
# Optional Auto-Post Demo Route
# -------------------------------------------------------------------

@app.route("/auto-post-demo", methods=["POST"])
def auto_post_demo():
    """
    Demo endpoint to test the Instagram Content Publishing API.

    Expects JSON body:
      { "image_url": "https://...", "caption": "Your caption here" }

    Steps:
      1. Create a media container with the image and caption
      2. Publish the media container

    NOTE: Requires valid ACCESS_TOKEN and INSTAGRAM_ACCOUNT_ID.
          The image_url must be a publicly accessible HTTPS URL.
    """
    data      = request.get_json(silent=True) or {}
    image_url = data.get("image_url", "").strip()
    caption   = data.get("caption", "").strip()

    if not image_url:
        return jsonify({"ok": False, "error": "image_url is required"}), 400

    instagram = InstagramAPI()

    # Check if credentials are configured
    if not config.ACCESS_TOKEN:
        return jsonify({
            "ok": False,
            "error": "ACCESS_TOKEN is not set. Please configure your .env file with real Meta credentials.",
            "hint": "See README.md for setup instructions."
        }), 400

    if not config.INSTAGRAM_ACCOUNT_ID:
        return jsonify({
            "ok": False,
            "error": "INSTAGRAM_ACCOUNT_ID is not set. Please configure your .env file.",
        }), 400

    # Step 1: Create media container
    container_result = instagram.create_media_container(image_url, caption)
    if not container_result.get("ok"):
        return jsonify({
            "ok": False,
            "step": "create_media_container",
            "error": container_result.get("error"),
        }), 500

    creation_id = container_result["creation_id"]

    # Step 2: Publish the media
    publish_result = instagram.publish_media(creation_id)
    if not publish_result.get("ok"):
        return jsonify({
            "ok": False,
            "step": "publish_media",
            "creation_id": creation_id,
            "error": publish_result.get("error"),
        }), 500

    return jsonify({
        "ok": True,
        "creation_id": creation_id,
        "publish_data": publish_result.get("data"),
    })


# -------------------------------------------------------------------
# Run the app
# -------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  Instagram AI E-commerce Chatbot")
    print("=" * 60)
    print(f"  Dashboard : http://127.0.0.1:5000/dashboard")
    print(f"  Simulator : http://127.0.0.1:5000/simulator")
    print(f"  Webhook   : http://127.0.0.1:5000/webhook")
    print("=" * 60)
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
