
from flask import Flask, render_template, jsonify, request, send_file

import os
import re
import uuid
import pymupdf as fitz

from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from werkzeug.utils import secure_filename

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


# ==========================================
# FLASK CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024
app.secret_key = os.getenv("SECRET_KEY", "talentiq-ai-secret-key")

ALLOWED_EXTENSIONS = {"pdf"}


# ==========================================
# SKILL ALIASES
# ==========================================

SKILL_ALIASES = {
    "Python": ["python"],
    "Java": ["java"],
    "C": ["c programming", "c language"],
    "C++": ["c++"],
    "C#": ["c#", "c sharp"],
    "JavaScript": ["javascript", "js"],
    "HTML5": ["html5", "html"],
    "CSS3": ["css3", "css"],
    "React.js": ["react.js", "reactjs", "react"],
    "Angular": ["angular"],
    "Node.js": ["node.js", "nodejs"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Spring Boot": ["spring boot"],
    ".NET": [".net", "dotnet"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Artificial Intelligence": ["artificial intelligence", "ai"],
    "Generative AI": ["generative ai", "gen ai"],
    "NLP": ["natural language processing", "nlp"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb"],
    "Power BI": ["power bi"],
    "Excel": ["excel", "ms excel", "microsoft excel"],
    "Power Query": ["power query"],
    "Tableau": ["tableau"],
    "Bootstrap": ["bootstrap"],
    "Git": ["git"],
    "GitHub": ["github"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes"],
    "Apache Spark": ["apache spark", "spark"],
    "Hadoop": ["hadoop"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Data Visualization": ["data visualization"],
    "Data Cleaning": ["data cleaning"],
    "REST API": ["rest api", "restful api"],
    "Postman": ["postman"],
    "Apache Tomcat": ["apache tomcat", "tomcat"],
    "VS Code": ["vs code", "visual studio code"],
    "Ollama": ["ollama"],
    "PyMuPDF": ["pymupdf", "fitz"],
    "JWT": ["jwt", "json web token"],
    "File Handling": ["file handling"],
    "PowerPoint": ["powerpoint", "ms powerpoint"],
    "Communication Skills": ["communication skills"],
    "Problem Solving": ["problem solving"],
    "API Testing": ["api testing"],
    "Web Development": ["web development"],
    "Web Application Development": ["web application development"]
}


# ==========================================
# SKILL EXTRACTION
# ==========================================

def make_skill_pattern(alias):

    if alias == "C":
        return re.compile(
            r"(?<![A-Za-z0-9])C(?![A-Za-z0-9+#])",
            re.IGNORECASE
        )

    return re.compile(
        r"(?<![A-Za-z0-9])" +
        re.escape(alias) +
        r"(?![A-Za-z0-9])",
        re.IGNORECASE
    )


def extract_skills(text):

    found_skills = []

    for skill, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            pattern = make_skill_pattern(alias)

            if pattern.search(text):
                found_skills.append(skill)
                break

    return sorted(set(found_skills))


# ==========================================
# PDF TEXT EXTRACTION
# ==========================================

def allowed_file(filename):

    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def extract_pdf_text(pdf_path):

    text = ""

    with fitz.open(pdf_path) as document:

        for page in document:
            text += page.get_text() + "\n"

    return text.strip()


# ==========================================
# RESUME INFORMATION EXTRACTION
# ==========================================

def extract_email(text):

    match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text
    )

    return match.group(0) if match else "Not Found"


def extract_phone(text):

    match = re.search(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
        text
    )

    return match.group(0) if match else "Not Found"


def extract_name(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    for line in lines[:8]:

        if (
            len(line) <= 60
            and not re.search(r"@", line)
            and not re.search(r"\d", line)
            and not re.search(
                r"resume|curriculum vitae|profile|contact|phone",
                line,
                re.IGNORECASE
            )
        ):
            return line

    return "Not Found"


def extract_education(text):

    education_keywords = [
        "B.Tech", "B.E.", "Bachelor",
        "B.Sc", "BCA", "MCA", "M.Tech",
        "Master", "Diploma", "HSC", "SSC",
        "Computer Science", "Engineering"
    ]

    found = []

    for keyword in education_keywords:

        if re.search(re.escape(keyword), text, re.IGNORECASE):
            found.append(keyword)

    return sorted(set(found))


# ==========================================
# TF-IDF TEXT SIMILARITY
# ==========================================

def calculate_semantic_similarity(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        return 0

    try:

        documents = [
            resume_text.lower(),
            job_description.lower()
        ]

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000
        )

        matrix = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            matrix[0:1],
            matrix[1:2]
        )[0][0]

        return round(float(similarity) * 100, 2)

    except ValueError:
        return 0

    except Exception as error:
        print("Similarity Error:", error)
        return 0


# ==========================================
# AI RESUME IMPROVEMENT ASSISTANT
# ==========================================

def generate_resume_improvements(
    resume_text,
    job_description,
    missing_skills
):

    recommendations = []

    skill_categories = {

        "Programming": [
            "Python", "Java", "C", "C++",
            "C#", "JavaScript"
        ],

        "Web Development": [
            "HTML5", "CSS3", "React.js",
            "Angular", "Node.js", "Flask",
            "Django", "Spring Boot"
        ],

        "Data Analytics": [
            "SQL", "MySQL", "MongoDB",
            "Power BI", "Excel", "Power Query",
            "Tableau", "Pandas", "NumPy",
            "Data Analysis", "Data Visualization",
            "Data Cleaning"
        ],

        "AI and Machine Learning": [
            "Machine Learning", "Deep Learning",
            "Artificial Intelligence", "Generative AI",
            "NLP", "TensorFlow", "PyTorch",
            "Scikit-learn"
        ],

        "Cloud and Tools": [
            "AWS", "Azure", "Docker",
            "Kubernetes", "Git", "GitHub",
            "Apache Spark", "Hadoop"
        ]
    }

    for category, skills in skill_categories.items():

        category_missing = [
            skill for skill in missing_skills
            if skill in skills
        ]

        if category_missing:

            recommendations.append({

                "category": category,

                "skills": category_missing,

                "priority": (
                    "High"
                    if len(category_missing) >= 3
                    else "Medium"
                ),

                "action": (
                    "Learn the fundamentals, practice with exercises, "
                    "and build a project before listing this skill "
                    "as an experienced skill."
                )
            })

    # Resume section suggestions

    resume_suggestions = []

    if not re.search(
        r"\b(project|projects)\b",
        resume_text,
        re.IGNORECASE
    ):

        resume_suggestions.append(
            "Add a Projects section with your actual academic "
            "or personal projects."
        )

    if not re.search(
        r"\b(internship|intern)\b",
        resume_text,
        re.IGNORECASE
    ):

        resume_suggestions.append(
            "Include relevant internship or practical experience "
            "if available."
        )

    if not re.search(
        r"\b(achievement|achievements|certification|certifications)\b",
        resume_text,
        re.IGNORECASE
    ):

        resume_suggestions.append(
            "Include relevant certifications and achievements "
            "if you have them."
        )

    if not re.search(
        r"\b(summary|objective|profile)\b",
        resume_text,
        re.IGNORECASE
    ):

        resume_suggestions.append(
            "Add a short professional summary highlighting "
            "your relevant skills."
        )

    jd_keywords = [
        skill
        for skill in extract_skills(job_description)
        if skill not in missing_skills
    ]

    return {

        "skill_roadmap": recommendations,

        "resume_suggestions": resume_suggestions,

        "recommended_keywords": jd_keywords[:15],

        "missing_skill_total": len(missing_skills)
    }


# ==========================================
# ATS SCORE CALCULATION
# ==========================================

def calculate_ats_score(resume_text, job_description):

    resume_skills = extract_skills(resume_text)

    required_skills = extract_skills(job_description)

    matched_skills = [
        skill
        for skill in required_skills
        if skill in resume_skills
    ]

    missing_skills = [
        skill
        for skill in required_skills
        if skill not in resume_skills
    ]

    total_required = len(required_skills)

    if total_required:

        skill_match_score = round(
            (len(matched_skills) / total_required) * 100
        )

    else:
        skill_match_score = 0

    semantic_score = calculate_semantic_similarity(
        resume_text,
        job_description
    )

    if total_required:

        ats_score = round(
            (skill_match_score * 0.80) +
            (semantic_score * 0.20)
        )

    else:
        ats_score = semantic_score

    suggestions = []

    if missing_skills:

        suggestions.append(
            "Consider learning these missing skills: "
            + ", ".join(missing_skills)
        )

    if not required_skills:

        suggestions.append(
            "No recognized technical skills were found "
            "in the Job Description."
        )

    if not resume_skills:

        suggestions.append(
            "No recognized technical skills were found "
            "in the resume."
        )

    if not suggestions:

        suggestions.append(
            "All detected required skills are present "
            "in your resume."
        )

    improvement_plan = generate_resume_improvements(
        resume_text,
        job_description,
        missing_skills
    )

    return {

        "ats_score": ats_score,

        "skill_match_score": skill_match_score,

        "semantic_score": semantic_score,

        "matched_skills": matched_skills,

        "missing_skills": missing_skills,

        "required_skill_count": total_required,

        "resume_skill_count": len(resume_skills),

        "resume_skills": resume_skills,

        "suggestions": suggestions,

        "improvement_plan": improvement_plan
    }


# ==========================================
# HOME ROUTE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# SERVER STATUS API
# ==========================================

@app.route("/api/status", methods=["GET"])
def status():

    return jsonify({

        "status": "online",

        "message": "TalentIQ AI server is running successfully"

    })


# ==========================================
# RESUME ANALYZER API
# ==========================================

@app.route("/api/analyze-resume", methods=["POST"])

def analyze_resume():

    pdf_path = None

    try:

        file = (
            request.files.get("resume")
            or request.files.get("file")
            or request.files.get("resume_file")
        )

        if not file or file.filename == "":

            return jsonify({
                "success": False,
                "error": "Please upload a resume PDF."
            }), 400

        if not allowed_file(file.filename):

            return jsonify({
                "success": False,
                "error": "Only PDF files are supported."
            }), 400

        filename = secure_filename(file.filename)

        unique_filename = str(uuid.uuid4()) + "_" + filename

        pdf_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            unique_filename
        )

        file.save(pdf_path)

        resume_text = extract_pdf_text(pdf_path)

        if not resume_text:

            return jsonify({
                "success": False,
                "error": (
                    "No readable text found. "
                    "This PDF may be scanned or image-based."
                )
            }), 400

        skills = extract_skills(resume_text)

        return jsonify({

            "success": True,

            "name": extract_name(resume_text),

            "email": extract_email(resume_text),

            "phone": extract_phone(resume_text),

            "education": extract_education(resume_text),

            "skills": skills,

            "skill_count": len(skills),

            "message": "Resume analyzed successfully."

        })

    except Exception as error:

        print("Resume Analysis Error:", error)

        return jsonify({
            "success": False,
            "error": "Unable to analyze resume. Please try again."
        }), 500

    finally:

        if pdf_path and os.path.exists(pdf_path):

            try:
                os.remove(pdf_path)

            except OSError:
                pass


# ==========================================
# ATS MATCHER API
# ==========================================

@app.route("/api/ats-score", methods=["POST"])

def ats_score():

    pdf_path = None

    try:

        job_description = (
            request.form.get("job_description")
            or request.form.get("jobDescription")
            or ""
        ).strip()

        if not job_description:

            return jsonify({
                "success": False,
                "error": "Please enter a Job Description."
            }), 400

        file = (
            request.files.get("resume")
            or request.files.get("file")
            or request.files.get("resume_file")
        )

        resume_text = ""

        if file and file.filename:

            if not allowed_file(file.filename):

                return jsonify({
                    "success": False,
                    "error": "Please upload a PDF resume."
                }), 400

            filename = secure_filename(file.filename)

            unique_filename = str(uuid.uuid4()) + "_" + filename

            pdf_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                unique_filename
            )

            file.save(pdf_path)

            resume_text = extract_pdf_text(pdf_path)

        else:

            resume_text = (
                request.form.get("resume_text")
                or request.form.get("resumeText")
                or ""
            ).strip()

        if not resume_text:

            return jsonify({
                "success": False,
                "error": "Please upload a resume PDF."
            }), 400

        result = calculate_ats_score(
            resume_text,
            job_description
        )

        result["success"] = True

        return jsonify(result)

    except Exception as error:

        print("ATS Error:", error)

        return jsonify({
            "success": False,
            "error": "ATS analysis failed. Please try again."
        }), 500

    finally:

        if pdf_path and os.path.exists(pdf_path):

            try:
                os.remove(pdf_path)

            except OSError:
                pass


# ==========================================
# DOWNLOAD ATS REPORT PDF API
# ==========================================

@app.route("/api/download-report", methods=["POST"])

def download_report():

    try:

        data = request.get_json(silent=True) or {}

        if not data:

            return jsonify({
                "success": False,
                "error": "No ATS report data received."
            }), 400

        ats_score = data.get("ats_score", 0)
        skill_score = data.get("skill_match_score", 0)
        tfidf_score = data.get("semantic_score", 0)

        matched_skills = data.get("matched_skills", [])
        missing_skills = data.get("missing_skills", [])
        suggestions = data.get("suggestions", [])

        improvement = data.get("improvement_plan", {}) or {}

        roadmap = improvement.get("skill_roadmap", [])
        resume_suggestions = improvement.get(
            "resume_suggestions", []
        )
        keywords = improvement.get(
            "recommended_keywords", []
        )

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=45
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=23,
            textColor=colors.HexColor("#6D28D9"),
            alignment=1,
            spaceAfter=10
        )

        heading_style = ParagraphStyle(
            "ReportHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            textColor=colors.HexColor("#6D28D9"),
            spaceBefore=16,
            spaceAfter=8
        )

        normal_style = ParagraphStyle(
            "ReportNormal",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=14,
            spaceAfter=5
        )

        story = []

        def add_paragraph(text, style=normal_style):

            safe_text = escape(str(text))

            story.append(
                Paragraph(safe_text, style)
            )

        def add_skill_list(title, items):

            story.append(
                Paragraph(title, heading_style)
            )

            if not items:
                add_paragraph("None")
                return

            for item in items:
                add_paragraph("- " + str(item))

        # HEADER

        story.append(
            Paragraph("TalentIQ AI", title_style)
        )

        add_paragraph(
            "ATS Resume Analysis Report",
            styles["Heading2"]
        )

        add_paragraph(
            "Generated on: " +
            datetime.now().strftime("%d-%m-%Y %I:%M %p")
        )

        story.append(Spacer(1, 12))

        story.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=colors.HexColor("#A78BFA")
            )
        )

        # SCORE ANALYSIS

        story.append(
            Paragraph("ATS Score Analysis", heading_style)
        )

        score_data = [
            ["Analysis", "Score"],
            ["Combined ATS Score", str(ats_score) + "%"],
            ["Skill Match Score", str(skill_score) + "%"],
            ["TF-IDF Similarity Score", str(tfidf_score) + "%"]
        ]

        score_table = Table(
            score_data,
            colWidths=[270, 180]
        )

        score_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#6D28D9")),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

                ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),

                ("FONTSIZE", (0, 0), (-1, -1), 10),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("BACKGROUND", (0, 1), (-1, -1),
                 colors.HexColor("#F3F0FF")),

                ("PADDING", (0, 0), (-1, -1), 9)
            ])
        )

        story.append(score_table)

        # SKILL SUMMARY

        story.append(
            Paragraph("Skill Match Summary", heading_style)
        )

        add_paragraph(
            f"Matched Skills: {len(matched_skills)}"
        )

        add_paragraph(
            f"Missing Skills: {len(missing_skills)}"
        )

        add_paragraph(
            f"Required Skills: {len(matched_skills) + len(missing_skills)}"
        )

        # MATCHED AND MISSING

        add_skill_list(
            "Matched Skills",
            matched_skills
        )

        add_skill_list(
            "Missing Skills",
            missing_skills
        )

        # ATS SUGGESTIONS

        add_skill_list(
            "ATS Improvement Suggestions",
            suggestions
        )

        # RESUME SUGGESTIONS

        add_skill_list(
            "Resume Improvement Suggestions",
            resume_suggestions
        )

        # SKILL ROADMAP

        story.append(
            Paragraph("AI Skill Learning Roadmap", heading_style)
        )

        if roadmap:

            for item in roadmap:

                category = item.get("category", "General")
                priority = item.get("priority", "Medium")
                skills = item.get("skills", [])
                action = item.get("action", "")

                add_paragraph("Category: " + category)

                add_paragraph("Priority: " + priority)

                add_paragraph(
                    "Skills: " + ", ".join(skills)
                )

                add_paragraph(
                    "Recommended Action: " + action
                )

                story.append(Spacer(1, 8))

        else:

            add_paragraph("No skill roadmap available.")

        # RECOMMENDED KEYWORDS

        add_skill_list(
            "Recommended Resume Keywords",
            keywords
        )

        story.append(Spacer(1, 20))

        story.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=colors.HexColor("#A78BFA")
            )
        )

        add_paragraph(
            "Note: This ATS score is an indicative project-based "
            "calculation and is not an official employer ATS result."
        )

        add_paragraph(
            "Generated by TalentIQ AI"
        )

        document.build(story)

        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name="TalentIQ_ATS_Report.pdf",
            mimetype="application/pdf"
        )

    except Exception as error:

        print("PDF Report Error:", error)

        return jsonify({
            "success": False,
            "error": "Unable to generate PDF report."
        }), 500


# ==========================================
# FILE SIZE ERROR HANDLER
# ==========================================

@app.errorhandler(413)

def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "File is too large. Maximum allowed size is 15 MB."
    }), 413


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
