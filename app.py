from flask import Flask, request, jsonify, render_template
from memory import add_or_update_session, get_all_sessions
from datetime import datetime  # <-- added import

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/save_session", methods=["POST"])
def save_session():
    data = request.json
    try:
        session_id = data.get("session_id") or f"sess_{int(datetime.now().timestamp())}"
        session_id = add_or_update_session(
            session_id=session_id,
            customer_id=data.get("customer_id"),
            issue=data.get("issue"),
            summary=data.get("summary"),
            mood=data.get("mood", "neutral"),
            status=data.get("status", "unsolved")
        )
        return jsonify({"success": True, "session_id": session_id, "message": "Session stored successfully"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/sessions")
def get_sessions():
    sessions = get_all_sessions()
    return jsonify(sessions)

if __name__=="__main__":
    app.run(debug=True)