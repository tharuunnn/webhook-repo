from datetime import datetime, timezone
import uuid

from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/webhook", methods=["POST"])
def webhook():
    event_type = request.headers.get("X-GitHub-Event")

    # Ignore everything except push
    if event_type != "push":
        return jsonify({"status": "ignored"}), 200

    payload = request.get_json()

    # request_id
    request_id = str(uuid.uuid4())

    # author (person who performed the push)
    author = payload.get("pusher", {}).get("name")

    # action
    action = "PUSH"

    # branch (cleaned from ref)
    ref = payload.get("ref", "")
    to_branch = ref.split("/")[-1] if ref else None

    # for push, from_branch is usually None
    from_branch = None

    # timestamp (UTC)
    timestamp = datetime.now(timezone.utc).isoformat()

    print("====== PARSED PUSH EVENT ======")
    print("request_id:", request_id)
    print("author:", author)
    print("action:", action)
    print("from_branch:", from_branch)
    print("to_branch:", to_branch)
    print("timestamp:", timestamp)

    return jsonify({"status": "received"}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
