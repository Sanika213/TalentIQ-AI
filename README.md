# TalentIQ AI – AI-Powered Resume Analyzer & ATS Matcher

TalentIQ AI is an intelligent resume analysis and career assistance web application built using Python and Flask. It helps candidates analyze their resumes, compare them with job descriptions, identify missing skills, and generate personalized improvement plans.

## 🚀 Features

- **Resume Analyzer:** Upload a PDF resume and extract candidate details, education, and technical skills.
- **ATS Matcher:** Compare your resume with a job description.
- **AI-Based Matching:** Calculate Skill Match Score, TF-IDF Similarity Score, and Combined ATS Score.
- **Skill Gap Analysis:** Identify matched and missing skills.
- **Resume Improvement Plan:** Get recommendations to improve your resume.
- **PDF Report Generation:** Download the ATS analysis report.
- **Career Assistance:** Explore career-related insights and recommendations.

## 🖥️ Screenshots

### Homepage
![Homepage](screenshots/Homepage.png)

### Resume Analyzer
![Resume Analyzer](screenshots/Resume_Analyzer1.png)

![Resume Analyzer Details](screenshots/Resume_Analyzer2.png)

### ATS Matcher
![ATS Matcher](screenshots/ATS_Matcher.png)

![ATS Matcher Analysis](screenshots/ATS_Matcher1.png)

![ATS Matcher Details](screenshots/ATS_Matcher2.png)

### Improvement Plan
![Improvement Plan](screenshots/Improvement_Plan.png)

![Improvement Plan Details](screenshots/Improvement_Plan2.png)

### Career Decisions
![Career Decisions](screenshots/Career_Decisions.png)

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Backend:** Flask
- **Frontend:** HTML, CSS, JavaScript
- **Machine Learning:** Scikit-learn
- **Text Processing:** TF-IDF, Cosine Similarity
- **PDF Processing:** PyMuPDF
- **PDF Report Generation:** ReportLab

## 📊 ATS Scoring Method

TalentIQ AI calculates the combined ATS score using:

**Combined ATS Score = (80% × Skill Match Score) + (20% × TF-IDF Similarity Score)**

The score is an indicative resume-to-job-description match, not an official score from an employer's ATS.

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Sanika213/TalentIQ-AI.git
```

### 2. Navigate to Project Folder

```bash
cd TalentIQ-AI
```

### 3. Create Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install flask pandas numpy scikit-learn pymupdf reportlab
```

### 6. Run the Application

```bash
python Backend/app.py
```

### 7. Open in Browser

```text
http://127.0.0.1:5000
```

## 📁 Project Structure

```text
TalentIQ-AI/
│
├── Backend/
│   └── app.py
│
├── static/
│   ├── script.js
│   └── style.css
│
├── templates/
│   └── index.html
│
├── screenshots/
│   ├── Homepage.png
│   ├── Resume_Analyzer1.png
│   ├── Resume_Analyzer2.png
│   ├── ATS_Matcher.png
│   ├── ATS_Matcher1.png
│   ├── ATS_Matcher2.png
│   ├── Improvement_Plan.png
│   ├── Improvement_Plan2.png
│   └── Career_Decisions.png
│
├── .gitignore
└── README.md
```

## 🎯 Project Objective

The main objective of TalentIQ AI is to help job seekers understand how well their resumes match job requirements and identify the skills they need to improve.

## 👩‍💻 Developer

**Sanika Kamble**

- GitHub: https://github.com/Sanika213
- LinkedIn: https://linkedin.com/in/sanika-kamble-35ab38264

---

⭐ If you find this project useful, consider giving it a star!
