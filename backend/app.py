from flask import Flask, request, jsonify
from flask_cors import CORS
from analyzer import (
    extract_text_from_pdf,
    clean_text,
    calculate_semantic_match,
    calculate_keyword_match,
    extract_skills,
    calculate_skill_match,
    generate_optimized_resume_text
)

app = Flask(__name__)
CORS(app)


@app.route("/analyze", methods=["POST"])
def analyze():

    resume_file = request.files["resume"]
    job_description = request.form.get("job_description")

    resume_raw = extract_text_from_pdf(resume_file)

    resume_clean = clean_text(resume_raw)
    job_clean = clean_text(job_description)

    # ---------------- BEFORE ----------------
    semantic_before = calculate_semantic_match(resume_clean, job_clean)
    keyword_before = calculate_keyword_match(resume_clean, job_clean)

    resume_skills = extract_skills(resume_clean)
    job_skills = extract_skills(job_clean)

    skill_before = calculate_skill_match(resume_skills, job_skills)

    before_score = round(
        (semantic_before * 0.5) +
        (keyword_before * 0.2) +
        (skill_before * 0.3),
        2
    )

    matched_skills_before = list(set(resume_skills) & set(job_skills))
    missing_skills_before = list(set(job_skills) - set(resume_skills))

    # ---------------- OPTIMIZE ----------------
    optimized_text = generate_optimized_resume_text(resume_raw, job_description)
    optimized_clean = clean_text(optimized_text)

    # ---------------- AFTER ----------------
    semantic_after = calculate_semantic_match(optimized_clean, job_clean)
    keyword_after = calculate_keyword_match(optimized_clean, job_clean)

    optimized_skills = extract_skills(optimized_clean)
    skill_after = calculate_skill_match(optimized_skills, job_skills)

    after_score = round(
        (semantic_after * 0.5) +
        (keyword_after * 0.2) +
        (skill_after * 0.3),
        2
    )

    improvement = round(after_score - before_score, 2)

    matched_skills_after = list(set(optimized_skills) & set(job_skills))
    missing_skills_after = list(set(job_skills) - set(optimized_skills))

    return jsonify({
        "scores": {
            "before": {
                "overall": before_score,
                "semantic": semantic_before,
                "keyword": keyword_before,
                "skill": skill_before
            },
            "after": {
                "overall": after_score,
                "semantic": semantic_after,
                "keyword": keyword_after,
                "skill": skill_after
            },
            "improvement": improvement
        },
        "skills_analysis": {
            "resume_skills": resume_skills,
            "job_skills": job_skills,
            "matched_skills_before": matched_skills_before,
            "missing_skills_before": missing_skills_before,
            "matched_skills_after": matched_skills_after,
            "missing_skills_after": missing_skills_after
        },
        "optimized_resume": optimized_text
    })


if __name__ == "__main__":
    app.run(debug=True)
