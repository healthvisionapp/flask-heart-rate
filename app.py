import os
import json
from flask import Flask, request
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# ---------- Firebase Admin ----------
db = None
sa_json = os.getenv("SA_JSON")  # store your service account JSON in Koyeb env
if sa_json:
    cred = credentials.Certificate(json.loads(sa_json))
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("✅ Firebase initialized")
else:
    print("❌ SA_JSON not found. Firebase not initialized")

# ---------- Routes ----------

@app.route("/add_bpm", methods=["POST"])
def add_bpm():
    """
    Receives:
    { "uid": "USER_UID", "bpm": 78 }
    Saves to Firestore under /users/{uid}/heart_rate_records
    """
    try:
        data = request.get_json()
        uid = data.get("uid")
        bpm = int(data.get("bpm"))

        if not uid or not bpm:
            return {"error": "uid and bpm required"}, 400

        # Save to Firestore
        db.collection("users").document(uid)\
          .collection("heart_rate_records").add({
              "bpm": bpm,
              "timestamp": firestore.SERVER_TIMESTAMP
          })

        return {"message": f"BPM {bpm} saved for user {uid}"}, 200

    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/health", methods=["GET"])
def health():
    return "ok", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
