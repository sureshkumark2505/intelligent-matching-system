# Intelligent Hybrid Recommendation System

## Overview
This repository contains the dataset and application codebase for an AI-powered professional and personal matcher. The system dynamically matches users based on NLP feature extraction (TF-IDF vectorization), Personality Profiles (MBTI scoring conventions), and Adaptive Machine Learning Feedback Loops (Logistic Regression tracking Accept/Reject interactions).

## Dataset Submission
* **users.csv**: Contains 150+ synthetically generated professional user profiles. Includes professions, experience duration, valid MBTIs, and free-text fields capturing career goals and personal traits.
* **feedback.csv**: Demonstrates realistic user historical interactions (Accept/Reject), ensuring sufficient data for individualized recommendation logic weighting.
* **Short Explanation**: This dataset was synthetically generated using a Python script and Faker to simulate real-world user profiles for an intelligent hybrid recommendation system.

## Project Structure
* **`api.py`**: The core Flask communication server. Exposes the endpoints bridging the Frontend securely to the Machine Learning logic.
* **`matching_logic.py`**: Contains the complex algorithms (TF-IDF, NLTK Lemmatization, Scikit-learn Logistic Regression).
* **`performance_analysis.py`**: Generates metrics and plots demonstrating how the feedback loop improves model performance.
* **`static/`**: Contains the Vanilla HTML, JS, and CSS that renders our premium, humanized, modern application interface.

## Running the Application
1. **Dependency Setup**: 
   ```bash
   pip install -r requirements.txt
   python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet');"
   ```
2. **Analysis Report** (Optional): 
   Run `python performance_analysis.py` to view accurate terminal feedback and save `.png` plots comparing static logic versus our Adaptive Machine Learning logic.
3. **Run Application Demo**: 
   Launch the web server by entering:
   ```bash
   python api.py
   ```
   *Then, open `http://localhost:5000` in your web browser!*

## Features
- Dynamic recommendation formulas balancing text similarities, strict categorical matching, and geographical availability.
- Individualized Machine Learning tracking (the algorithm learns *specifically* what a user values).
- A seamless, premium UI design prioritizing human-readable logic summaries and easy interaction swiping.
