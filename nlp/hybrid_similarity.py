def calculate_hybrid_similarity(exact_score, tfidf_score):
    score = (0.60 * exact_score) + (0.40 * tfidf_score)
    return round(score, 2)