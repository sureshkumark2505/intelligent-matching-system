import pandas as pd
import numpy as np
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.linear_model import LogisticRegression
import re
import warnings

warnings.filterwarnings("ignore")

# Static dictionary mapping for 16 MBTI types
# Scores based on typical MBTI compatibility (0.0 to 1.0)
def mbti_compatibility(type1, type2):
    if type1 == type2: return 1.0
    
    analysts = ['INTJ', 'INTP', 'ENTJ', 'ENTP']
    diplomats = ['INFJ', 'INFP', 'ENFJ', 'ENFP']
    sentinels = ['ISTJ', 'ISFJ', 'ESTJ', 'ESFJ']
    explorers = ['ISTP', 'ISFP', 'ESTP', 'ESFP']
    
    # If same group, reasonably high compatibility 0.8
    groups = [analysts, diplomats, sentinels, explorers]
    for group in groups:
        if type1 in group and type2 in group:
            return 0.8
            
    # Exact opposite logic mappings (simplified)
    if (type1 in analysts and type2 in explorers) or (type1 in explorers and type2 in analysts):
        return 0.2
    
    # Otherwise average
    return 0.5 

class MatchingEngine:
    def __init__(self, users_df, feedback_df):
        self.users_df = users_df.copy()
        self.feedback_df = feedback_df.copy()
        
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        self.user_data = self.users_df.set_index('user_id').to_dict('index')
        
        # NLP Layer initialization
        self.users_df['combined_text'] = self.users_df['professional_summary'] + " " + self.users_df['about_me']
        self.users_df['cleaned_text'] = self.users_df['combined_text'].apply(self.preprocess)
        
        self.vectorizer = TfidfVectorizer(max_features=1000)
        self.tfidf_matrix = self.vectorizer.fit_transform(self.users_df['cleaned_text'])
        self.user_indices = {user_id: idx for idx, user_id in enumerate(self.users_df['user_id'])}
        
        # Default Weights
        self.W_TEXT = 0.4
        self.W_MBTI = 0.4
        self.W_LOC = 0.2
        
        self.user_specific_models = {}
        self.train_adaptive_models()
        
    def preprocess(self, text):
        if not isinstance(text, str): return ""
        text = text.lower()
        text = re.sub(r'[^a-z\s]', '', text)
        words = text.split()
        words = [self.lemmatizer.lemmatize(w) for w in words if w not in self.stop_words]
        return " ".join(words)
        
    def get_text_similarity(self, uid1, uid2):
        idx1 = self.user_indices.get(uid1)
        idx2 = self.user_indices.get(uid2)
        if idx1 is None or idx2 is None: return 0.0
        return cosine_similarity(self.tfidf_matrix[idx1], self.tfidf_matrix[idx2])[0][0]
        
    def get_raw_scores(self, uid1, uid2):
        u1 = self.user_data[uid1]
        u2 = self.user_data[uid2]
        
        text_sim = self.get_text_similarity(uid1, uid2)
        mbti_score = mbti_compatibility(u1['mbti'], u2['mbti'])
        loc_score = 1.0 if u1['location'] == u2['location'] else 0.0
        
        return text_sim, mbti_score, loc_score
        
    def train_adaptive_models(self):
        trained_count = 0
        for uid in self.users_df['user_id'].unique():
            user_feedback = self.feedback_df[self.feedback_df['user_id'] == uid]
            
            if len(user_feedback) >= 3 and len(user_feedback['action'].unique()) > 1:
                X = []
                y = []
                for _, row in user_feedback.iterrows():
                    match_id = row['matched_user_id']
                    if match_id in self.user_data:
                        text_sim, mbti_score, loc_score = self.get_raw_scores(uid, match_id)
                        X.append([text_sim, mbti_score, loc_score])
                        y.append(row['action'])
                        
                if len(X) > 0:
                    model = LogisticRegression(class_weight='balanced')
                    model.fit(X, y)
                    # Convert coefficients to normalized positive weights
                    coefs = model.coef_[0]
                    weights = np.maximum(coefs, 0.05)
                    weights = weights / weights.sum()
                    
                    self.user_specific_models[uid] = {
                        'w_text': float(weights[0]),
                        'w_mbti': float(weights[1]),
                        'w_loc': float(weights[2])
                    }
                    trained_count += 1
        return trained_count

    def get_user_weights(self, uid):
        custom_weights = self.user_specific_models.get(uid, None)
        if custom_weights:
            return custom_weights['w_text'], custom_weights['w_mbti'], custom_weights['w_loc']
        return self.W_TEXT, self.W_MBTI, self.W_LOC

    def get_recommendations(self, uid, top_n=5, include_swiped=False):
        if uid not in self.user_data:
            return []
            
        w1, w2, w3 = self.get_user_weights(uid)
            
        results = []
        for other_uid in self.user_indices.keys():
            if uid == other_uid: continue
            
            if not include_swiped:
                # Skip users already interacted with
                if len(self.feedback_df[(self.feedback_df['user_id']==uid) & (self.feedback_df['matched_user_id']==other_uid)]) > 0:
                    continue
                
            text_sim, mbti_score, loc_score = self.get_raw_scores(uid, other_uid)
            final_score = (w1 * text_sim) + (w2 * mbti_score) + (w3 * loc_score)
            
            results.append({
                'user_id': other_uid,
                'name': self.user_data[other_uid]['name'],
                'profession': self.user_data[other_uid]['profession'],
                'experience': self.user_data[other_uid]['experience_years'],
                'mbti': self.user_data[other_uid]['mbti'],
                'location': self.user_data[other_uid]['location'],
                'score': round(final_score * 100, 1),
                'text_sim': round(text_sim, 2),
                'mbti_score': mbti_score,
                'loc_score': loc_score,
                'summary': self.user_data[other_uid]['professional_summary'],
                'about': self.user_data[other_uid]['about_me'],
                'interests': self.user_data[other_uid]['interests']
            })
            
        results = sorted(results, key=lambda x: x['score'], reverse=True)
        return results[:top_n]
        
    def add_feedback(self, viewer_id, matched_id, action):
        from datetime import datetime
        new_row = pd.DataFrame([{
            'user_id': viewer_id,
            'matched_user_id': matched_id,
            'action': action,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        self.feedback_df = pd.concat([self.feedback_df, new_row], ignore_index=True)
        
        # Retrain to update weights dynamically
        self.train_adaptive_models()
