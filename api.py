import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from matching_logic import MatchingEngine

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

# Load engine globally
def get_engine():
    users_df = pd.read_csv('users.csv')
    if os.path.exists('feedback.csv'):
        feedback_df = pd.read_csv('feedback.csv')
    else:
        feedback_df = pd.DataFrame(columns=['user_id', 'matched_user_id', 'action', 'timestamp'])
    return MatchingEngine(users_df, feedback_df)

engine = get_engine()

@app.route('/api/users', methods=['GET'])
def get_users():
    users_list = engine.users_df[['user_id', 'name']].to_dict('records')
    return jsonify(users_list)

@app.route('/api/user/<uid>', methods=['GET'])
def get_user(uid):
    if uid in engine.user_data:
        # Avoid circular dependencies or non-serializable objects
        u = engine.user_data[uid]
        return jsonify({
            "name": u['name'],
            "profession": u['profession'],
            "mbti": u['mbti'],
            "location": u['location']
        })
    return jsonify({"error": "User not found"}), 404

@app.route('/api/recommendations/<uid>', methods=['GET'])
def get_recommendations(uid):
    recs = engine.get_recommendations(uid, top_n=10)
    return jsonify(recs)

@app.route('/api/feedback', methods=['POST'])
def post_feedback():
    data = request.json
    viewer_id = data.get('viewer_id')
    matched_id = data.get('matched_id')
    action = data.get('action') # 1 or 0
    
    if viewer_id and matched_id and action is not None:
        engine.add_feedback(viewer_id, matched_id, action)
        engine.feedback_df.to_csv('feedback.csv', index=False)
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "Invalid payload"}), 400

@app.route('/api/weights/<uid>', methods=['GET'])
def get_user_weights(uid):
    w1, w2, w3 = engine.get_user_weights(uid)
    return jsonify({
        "nlp_weight": round(w1, 2),
        "mbti_weight": round(w2, 2),
        "location_weight": round(w3, 2),
        "is_adaptive": (w1 != engine.W_TEXT)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
