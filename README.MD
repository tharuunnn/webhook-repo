# GitHub Webhook Activity Feed

This repository contains a Flask backend and a simple frontend UI that displays
GitHub push activity in near real time using webhooks.

---

## Features

- Receives GitHub **push** webhooks
- Stores events in MongoDB Atlas
- Displays activity feed in the browser
- Incremental polling (no full re-render)
- Deduplication using unique request IDs
- Merge detection (extra feature)

---

## Backend

### Stack
- Python (Flask)
- MongoDB Atlas
- flask-cors

### Webhook Handling

GitHub emits only **push** events, even for merges.
A merge is detected by inspecting the commit message:

- Merge commit → `is_merge = true`
- Normal commit → `is_merge = false`

Each webhook delivery is stored with:
- `request_id` (UUID)
- `author`
- `to_branch`
- `commit_message`
- `is_merge`
- `timestamp` (server receive time)

---

## Frontend

- Plain HTML, CSS, and vanilla JavaScript
- Polls `/events` every 15 seconds
- Renders each event **exactly once**
- Deduplicates using `request_id`
- Treats the feed as **append-only**

> Previously rendered events are intentionally not re-rendered or mutated.

---

## Merge Labeling Note

The UI may display events as "pushed" or "merged" based on backend enrichment.
Since the feed is append-only, labels are decided at first render to avoid
reprocessing large activity streams.

---

## Running Locally

```bash
pip install -r requirements.txt
python backend/app.py
