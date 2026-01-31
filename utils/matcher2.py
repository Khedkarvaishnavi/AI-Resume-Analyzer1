from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def calculate_matchs(resume_text, jd_text):
    if not resume_text or not jd_text:
        return 0

    tfidf = TfidfVectorizer(stop_words="english")
    vectors = tfidf.fit_transform([resume_text, jd_text])

    score = cosine_similarity(vectors[0], vectors[1])[0][0]
    return round(score * 100, 2)