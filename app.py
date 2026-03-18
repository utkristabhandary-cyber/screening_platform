from flask import Flask, render_template, request

app = Flask(__name__)

# In-memory "database" for demo
candidates = []
requests_ = []


def calculate_match_score(candidate, job):
    """Very simple demo scoring (not real AI)."""

    score = 0

    # Skills match (40%)
    cand_skills = {
        s.strip().lower()
        for s in candidate.get("skills", "").split(",")
        if s.strip()
    }
    job_skills = {
        s.strip().lower()
        for s in job.get("skills", "").split(",")
        if s.strip()
    }

    if job_skills:
        overlap = len(cand_skills & job_skills)
        skill_score = (overlap / max(1, len(job_skills))) * 40
        score += skill_score

    # Experience (30%)
    years = 0
    try:
        years = int(candidate.get("experience", 0))
    except ValueError:
        years = 0
    exp_score = min(years * 5, 30)  # 6+ years caps at 30
    score += exp_score

    # Availability (20%)
    availability = candidate.get("availability", "flexible").lower()
    if availability == "immediate":
        score += 20
    elif availability == "soon":
        score += 10

    # Location (10%)
    if candidate.get("location", "").lower() == job.get("location", "").lower():
        score += 10

    return round(score, 1)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/candidates", methods=["GET", "POST"])
def candidates_page():
    global candidates
    message = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        skills = request.form.get("skills", "").strip()
        experience = request.form.get("experience", "0").strip()
        availability = request.form.get("availability", "flexible").lower()
        location = request.form.get("location", "").strip()

        candidates.append(
            {
                "name": name,
                "skills": skills,
                "experience": experience,
                "availability": availability,
                "location": location,
            }
        )

        message = "Profile saved and ready for matching."

    return render_template("candidates.html", message=message, candidates=candidates)


@app.route("/companies", methods=["GET", "POST"])
def companies_page():
    global requests_
    shortlist = []
    message = ""

    if request.method == "POST":
        role = request.form.get("role", "").strip()
        skills = request.form.get("skills", "").strip()
        quantity = int(request.form.get("quantity", "1") or "1")
        urgency = request.form.get("urgency", "normal").strip()
        location = request.form.get("location", "").strip()

        job_request = {
            "role": role,
            "skills": skills,
            "quantity": quantity,
            "urgency": urgency,
            "location": location,
        }

        requests_.append(job_request)

        # Shortlisting logic
        scored = []
        for c in candidates:
            score = calculate_match_score(c, job_request)
            scored.append({**c, "score": score})

        scored.sort(key=lambda x: x["score"], reverse=True)
        shortlist = scored[:quantity]
        message = f"Generated shortlist of top {len(shortlist)} candidates in seconds."

    return render_template("companies.html", message=message, shortlist=shortlist)


@app.route("/admin")
def admin_page():
    # Simple view of all candidates and requests
    return render_template("admin.html", candidates=candidates, requests=requests_)


if __name__ == "__main__":
    app.run(debug=True)
