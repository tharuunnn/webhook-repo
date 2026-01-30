from flask import Flask, jsonify, request
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timezone
import uuid
import os
from flask_cors import CORS


# ---------- setup ----------
load_dotenv()

app = Flask(__name__)
CORS(app)

client = MongoClient(os.getenv("MONGO_URI"))
db = client.github_events
events_collection = db.events


# ---------- webhook ----------
@app.route("/webhook", methods=["POST"])
def webhook():
    event_type = request.headers.get("X-GitHub-Event")

    # only care about push for now
    if event_type != "push":
        return jsonify({"status": "ignored"}), 200

    payload = request.get_json()

    commit_message = None

    #extract the head commit 
    head_commit = payload.get("head_commit")
    commits = payload.get("commits", [])

    if head_commit and head_commit.get("message"):
        commit_message = head_commit["message"]
    elif commits and commits[-1].get("message"):
        commit_message = commits[-1]["message"]\
        
    is_merge = False
    if commit_message and commit_message.startswith("Merge"):
        is_merge = True

    event_doc = {
        "request_id": str(uuid.uuid4()),
        "author": payload.get("pusher", {}).get("name"),
        "action": "PUSH",
        "from_branch": None,
        "to_branch": payload.get("ref", "").split("/")[-1],
        "commit_message": commit_message,
        "is_merge" : is_merge,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    events_collection.insert_one(event_doc)

    print("====== STORED PUSH EVENT ======")
    print(event_doc)

    return jsonify({"status": "stored"}), 200


# ---------- read API ----------
@app.route("/events", methods=["GET"])
def get_events():
    events = list(
        events_collection
        .find({}, {"_id": 0})
        .sort("timestamp", -1)
    )
    return jsonify(events), 200


# ---------- run ----------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
