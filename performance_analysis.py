import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score
from matching_logic import MatchingEngine

print("Loading data for Performance Analysis...")
users_df = pd.read_csv('users.csv')
feedback_df = pd.read_csv('feedback.csv')

# Split feedback into train and test
train_split_idx = int(len(feedback_df) * 0.7)
train_feedback = feedback_df.iloc[:train_split_idx].copy()
test_feedback = feedback_df.iloc[train_split_idx:].copy()

print(f"Training on {len(train_feedback)} interactions, testing on {len(test_feedback)} interactions.")

# Initialize Engine with TRAIN data only
engine = MatchingEngine(users_df, train_feedback)

# Default Weights
w1_def, w2_def, w3_def = 0.4, 0.4, 0.2

y_true = test_feedback['action'].values
y_pred_default = []
y_pred_adaptive = []

print("Evaluating Default vs Adaptive Models on test data...")

for _, row in test_feedback.iterrows():
    uid1 = row['user_id']
    uid2 = row['matched_user_id']
    
    text_sim, mbti_score, loc_score = engine.get_raw_scores(uid1, uid2)
    
    # 1. Default Score Prediction
    def_score = (w1_def * text_sim) + (w2_def * mbti_score) + (w3_def * loc_score)
    # Binary prediction: threshold at mean default score ~0.55
    y_pred_default.append(1 if def_score >= 0.55 else 0)
    
    # 2. Adaptive Score Prediction
    aw1, aw2, aw3 = engine.get_user_weights(uid1)
    adp_score = (aw1 * text_sim) + (aw2 * mbti_score) + (aw3 * loc_score)
    y_pred_adaptive.append(1 if adp_score >= 0.55 else 0)

# Calculate Accuracies
acc_default = accuracy_score(y_true, y_pred_default)
acc_adaptive = accuracy_score(y_true, y_pred_adaptive)

print("\n--- PERFORMANCE REPORT ---")
print(f"Pre-Training (Default Weights) Accuracy: {acc_default*100:.2f}%")
print(f"Post-Training (Adaptive Weights) Accuracy: {acc_adaptive*100:.2f}%")
improvement = (acc_adaptive - acc_default) / acc_default * 100
print(f"Total Improvement: {improvement:.2f}%\n")

# Visualization
plt.figure(figsize=(8, 5))
accuracy_data = [acc_default*100, acc_adaptive*100]
labels = ['Pre-ML Default Logic', 'Post-ML Adaptive Feedback']
colors = ['#ff6b6b', '#1dd1a1']

bars = plt.bar(labels, accuracy_data, color=colors, width=0.5)
plt.ylabel("Accuracy (%)")
plt.title("Recommendation System Performance Improvement")
plt.ylim(0, 100)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval:.2f}%", ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig('performance_metrics.png', dpi=300)
print("Performance chart saved as 'performance_metrics.png'.")
