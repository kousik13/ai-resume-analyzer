import PyPDF2
import re
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from openai import OpenAI


# Load models
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ---------------- TEXT EXTRACTION ----------------
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text
    return text


# ---------------- CLEAN TEXT ----------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z ]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# ---------------- SEMANTIC MATCH ----------------
def calculate_semantic_match(resume_text, job_description):
    embeddings = embedding_model.encode([resume_text, job_description])
    similarity = np.dot(embeddings[0], embeddings[1]) / (
        np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
    )
    return round(float(similarity) * 100, 2)


# ---------------- KEYWORD MATCH ----------------
def calculate_keyword_match(resume_text, job_description):
    texts = [resume_text, job_description]
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=5000
    )
    tfidf_matrix = vectorizer.fit_transform(texts)
    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
    return round(float(similarity[0][0]) * 100, 2)


# ---------------- SKILL EXTRACTION ----------------
def extract_skills(text):
    skill_keywords = [
        "python", "sql", "machine learning", "deep learning",
        "flask", "django", "pandas", "numpy",
        "classification", "regression", "statistics",
        "data analysis", "scikit learn",
        "tensorflow", "pytorch", "aws", "cloud"
    ]
    return [skill for skill in skill_keywords if skill in text]


def calculate_skill_match(resume_skills, job_skills):
    if not job_skills:
        return 100.0
    matched = len(set(resume_skills) & set(job_skills))
    return round((matched / len(job_skills)) * 100, 2)


# ---------------- OPTIMIZED RESUME TEXT ----------------
def generate_optimized_resume_text(resume_text, job_description):

    prompt = f"""
You are an ATS optimization engine.

Improve this resume to better match the job description.

Rules:
- Emphasize overlapping skills
- Expand relevant projects
- Add quantified impact
- Do NOT invent fake experience
- Do NOT use markdown
- Return clean resume text only

Resume:
{resume_text}

Job Description:
{job_description}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You optimize resumes professionally."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.6,
        max_tokens=1200
    )

    text = response.choices[0].message.content
    text = text.replace("```", "")
    return text.strip()
