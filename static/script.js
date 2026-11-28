
// ==========================================
// TalentIQ AI - Complete Updated JavaScript
// With ATS PDF Download Feature
// ==========================================


// ==========================================
// API STATUS
// ==========================================

async function checkServerStatus() {

    try {

        const response = await fetch("/api/status");
        const data = await response.json();

        console.log("TalentIQ AI:", data.status);

    } catch (error) {

        console.error("Server connection failed:", error);
    }
}

checkServerStatus();


// ==========================================
// HELPER - DISPLAY SKILLS
// ==========================================

function showSkills(elementId, skills) {

    const container = document.getElementById(elementId);

    if (!container) return;

    container.innerHTML = "";

    if (!skills || skills.length === 0) {

        container.textContent = "No skills detected.";
        return;
    }

    skills.forEach(skill => {

        const tag = document.createElement("span");

        tag.className = "skill-tag";
        tag.textContent = skill;

        container.appendChild(tag);
    });
}


// ==========================================
// HELPER - SCORE BREAKDOWN
// ==========================================

function showScoreBreakdown(data) {

    const resultBox = document.getElementById("atsResult");

    if (!resultBox) return;

    let panel = document.getElementById("atsScoreBreakdown");

    if (!panel) {

        panel = document.createElement("div");

        panel.id = "atsScoreBreakdown";
        panel.className = "ats-score-breakdown";

        resultBox.prepend(panel);
    }

    panel.innerHTML = "";

    const heading = document.createElement("h3");

    heading.textContent = "AI Matching Analysis";

    panel.appendChild(heading);

    const scores = [
        {
            label: "Skill Match Score",
            value: data.skill_match_score
        },
        {
            label: "TF-IDF Similarity Score",
            value: data.semantic_score
        },
        {
            label: "Combined ATS Score",
            value: data.ats_score
        }
    ];

    scores.forEach(item => {

        const row = document.createElement("div");

        row.className = "score-detail-row";

        const label = document.createElement("span");

        label.textContent = item.label;

        const value = document.createElement("strong");

        const score = Number(item.value);

        value.textContent = Number.isFinite(score)
            ? score + "%"
            : "Not available";

        row.appendChild(label);
        row.appendChild(value);

        panel.appendChild(row);

        if (Number.isFinite(score)) {

            const progress = document.createElement("div");

            progress.className = "score-progress";

            const fill = document.createElement("div");

            fill.className = "score-progress-fill";

            fill.style.width =
                Math.max(0, Math.min(100, score)) + "%";

            progress.appendChild(fill);

            panel.appendChild(progress);
        }
    });

    const note = document.createElement("p");

    note.textContent =
        "Combined Score = 80% Skill Match + 20% TF-IDF Similarity";

    panel.appendChild(note);
}


// ==========================================
// DOWNLOAD ATS REPORT PDF
// ==========================================

function addDownloadReportButton(reportData) {

    const resultBox = document.getElementById("atsResult");

    if (!resultBox) return;

    // Remove previous button

    const oldButton = document.getElementById("downloadReportBtn");

    if (oldButton) {
        oldButton.remove();
    }

    // Create button

    const button = document.createElement("button");

    button.id = "downloadReportBtn";
    button.type = "button";
    button.className = "primary-btn";

    button.textContent = "Download ATS Report PDF";

    // Ensure button is visible

    button.style.display = "block";
    button.style.margin = "25px auto";
    button.style.padding = "14px 25px";
    button.style.borderRadius = "10px";
    button.style.border = "none";
    button.style.cursor = "pointer";
    button.style.fontSize = "15px";
    button.style.fontWeight = "600";

    // Download click event

    button.addEventListener("click", async () => {

        button.disabled = true;

        button.textContent = "Generating PDF...";

        try {

            const response = await fetch("/api/download-report", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(reportData)

            });

            if (!response.ok) {

                const errorData = await response.json().catch(
                    () => ({})
                );

                throw new Error(
                    errorData.error || "PDF generation failed."
                );
            }

            const blob = await response.blob();

            const url = window.URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;

            link.download = "TalentIQ_ATS_Report.pdf";

            document.body.appendChild(link);

            link.click();

            link.remove();

            window.setTimeout(() => {
                window.URL.revokeObjectURL(url);
            }, 1000);

            button.textContent = "PDF Downloaded Successfully!";

        } catch (error) {

            console.error("PDF Download Error:", error);

            alert(error.message);

            button.textContent = "Download ATS Report PDF";

        } finally {

            button.disabled = false;

            if (button.textContent === "Generating PDF...") {

                button.textContent = "Download ATS Report PDF";
            }
        }
    });

    // Add button below ATS results

    resultBox.appendChild(button);
}


// ==========================================
// RESUME ANALYZER
// ==========================================

const analyzeBtn = document.getElementById("analyzeBtn");

if (analyzeBtn) {

    analyzeBtn.addEventListener("click", async () => {

        const fileInput = document.getElementById("resumeFile");

        const message = document.getElementById("uploadMessage");

        const resultBox = document.getElementById("resumeResult");

        const file = fileInput.files[0];

        resultBox.hidden = true;

        if (!file) {

            message.textContent = "Please select your PDF resume.";
            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {

            message.textContent = "Only PDF files are supported.";
            return;
        }

        if (file.size > 15 * 1024 * 1024) {

            message.textContent = "PDF must be smaller than 15 MB.";
            return;
        }

        const formData = new FormData();

        formData.append("resume", file);

        analyzeBtn.disabled = true;

        analyzeBtn.textContent = "Analyzing...";

        message.textContent =
            "Please wait. Analyzing your resume...";

        try {

            const response = await fetch("/api/analyze-resume", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Resume analysis failed."
                );
            }

            document.getElementById("candidateName").textContent =
                data.name || data.candidate_name || "Not Found";

            document.getElementById("candidateEmail").textContent =
                data.email || "Not Found";

            document.getElementById("candidatePhone").textContent =
                data.phone || "Not Found";

            document.getElementById("skillCount").textContent =
                data.skill_count ?? 0;

            showSkills("skillsList", data.skills);

            const educationList =
                document.getElementById("educationList");

            educationList.innerHTML = "";

            if (!data.education || data.education.length === 0) {

                const li = document.createElement("li");

                li.textContent = "No education details detected.";

                educationList.appendChild(li);

            } else {

                data.education.forEach(item => {

                    const li = document.createElement("li");

                    li.textContent = item;

                    educationList.appendChild(li);
                });
            }

            const pageCount = document.getElementById("pageCount");

            if (pageCount) {

                pageCount.textContent =
                    data.pages
                        ? "Total PDF Pages: " + data.pages
                        : "";
            }

            resultBox.hidden = false;

            message.textContent =
                data.message || "Resume analyzed successfully.";

        } catch (error) {

            message.textContent = error.message;

            console.error("Resume Error:", error);

        } finally {

            analyzeBtn.disabled = false;

            analyzeBtn.textContent = "Analyze Resume →";
        }
    });
}


// ==========================================
// AI RESUME IMPROVEMENT ASSISTANT
// ==========================================

function showResumeImprovement(data) {

    const resultBox =
        document.getElementById("improvementResult");

    const emptyBox =
        document.getElementById("improvementEmpty");

    if (!resultBox || !emptyBox) return;

    const plan = data.improvement_plan;

    if (!plan) {

        resultBox.hidden = true;
        emptyBox.hidden = false;

        console.warn("Improvement plan not found.");

        return;
    }

    resultBox.hidden = false;

    emptyBox.hidden = true;


    // SKILL ROADMAP

    const roadmap =
        document.getElementById("skillRoadmap");

    roadmap.innerHTML = "";

    if (
        plan.skill_roadmap &&
        plan.skill_roadmap.length > 0
    ) {

        plan.skill_roadmap.forEach(item => {

            const card = document.createElement("div");

            card.className = "improvement-card";

            const heading = document.createElement("h4");

            heading.textContent = item.category;

            const priority = document.createElement("span");

            priority.className =
                "priority-badge " +
                (
                    item.priority === "High"
                        ? "priority-high"
                        : "priority-medium"
                );

            priority.textContent =
                item.priority + " Priority";

            const skillContainer = document.createElement("div");

            skillContainer.className = "skills-list";

            (item.skills || []).forEach(skill => {

                const tag = document.createElement("span");

                tag.className = "skill-tag";

                tag.textContent = skill;

                skillContainer.appendChild(tag);
            });

            const action = document.createElement("p");

            action.textContent = item.action;

            card.appendChild(heading);

            card.appendChild(priority);

            card.appendChild(skillContainer);

            card.appendChild(action);

            roadmap.appendChild(card);
        });

    } else {

        const message = document.createElement("p");

        message.textContent =
            "Excellent! No missing skills were detected from the supported skill list.";

        roadmap.appendChild(message);
    }


    // RESUME SUGGESTIONS

    const suggestions =
        document.getElementById("resumeSuggestions");

    suggestions.innerHTML = "";

    if (
        plan.resume_suggestions &&
        plan.resume_suggestions.length > 0
    ) {

        plan.resume_suggestions.forEach(item => {

            const li = document.createElement("li");

            li.textContent = item;

            suggestions.appendChild(li);
        });

    } else {

        const li = document.createElement("li");

        li.textContent =
            "Your basic resume sections appear to be present. Review their content and relevance.";

        suggestions.appendChild(li);
    }


    // RECOMMENDED KEYWORDS

    showSkills(
        "recommendedKeywords",
        plan.recommended_keywords || []
    );

    console.log("Resume Improvement Plan:", plan);
}


// ==========================================
// ATS RESUME MATCHER
// ==========================================

const atsAnalyzeBtn =
    document.getElementById("atsAnalyzeBtn");

if (atsAnalyzeBtn) {

    atsAnalyzeBtn.addEventListener("click", async () => {

        const fileInput =
            document.getElementById("atsResumeFile");

        const jobInput =
            document.getElementById("jobDescription");

        const message =
            document.getElementById("atsMessage");

        const resultBox =
            document.getElementById("atsResult");

        const improvementResult =
            document.getElementById("improvementResult");

        const improvementEmpty =
            document.getElementById("improvementEmpty");

        const file = fileInput.files[0];

        const jobDescription = jobInput.value.trim();

        resultBox.hidden = true;

        if (improvementResult) {
            improvementResult.hidden = true;
        }

        if (improvementEmpty) {
            improvementEmpty.hidden = false;
        }

        if (!file) {

            message.textContent =
                "Please upload your PDF resume.";

            return;
        }

        if (!file.name.toLowerCase().endsWith(".pdf")) {

            message.textContent =
                "Only PDF files are supported.";

            return;
        }

        if (file.size > 15 * 1024 * 1024) {

            message.textContent =
                "PDF must be smaller than 15 MB.";

            return;
        }

        if (!jobDescription) {

            message.textContent =
                "Please enter a Job Description.";

            return;
        }

        const formData = new FormData();

        formData.append("resume", file);

        formData.append("job_description", jobDescription);

        atsAnalyzeBtn.disabled = true;

        atsAnalyzeBtn.textContent = "Calculating...";

        message.textContent =
            "Analyzing resume and preparing your improvement plan...";

        try {

            const response = await fetch("/api/ats-score", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "ATS analysis failed."
                );
            }


            // ATS SCORE

            document.getElementById("atsScore").textContent =
                data.ats_score + "%";


            // SKILL COUNTS

            document.getElementById("matchedCount").textContent =
                data.matched_skills.length;

            document.getElementById("missingCount").textContent =
                data.missing_skills.length;

            document.getElementById("requiredCount").textContent =
                data.required_skill_count;


            // SCORE MESSAGE

            document.getElementById("atsScoreMessage").textContent =

                data.ats_score >= 75
                    ? "Excellent match!"
                    : data.ats_score >= 50
                    ? "Good match. Some skills need improvement."
                    : "More relevant skills may be required.";


            // SCORE BREAKDOWN

            showScoreBreakdown(data);


            // MATCHED SKILLS

            showSkills(
                "matchedSkills",
                data.matched_skills
            );


            // MISSING SKILLS

            showSkills(
                "missingSkills",
                data.missing_skills
            );


            // ATS SUGGESTIONS

            const suggestions =
                document.getElementById("atsSuggestions");

            suggestions.innerHTML = "";

            if (
                data.suggestions &&
                data.suggestions.length > 0
            ) {

                data.suggestions.forEach(item => {

                    const li = document.createElement("li");

                    li.textContent = item;

                    suggestions.appendChild(li);
                });

            } else {

                const li = document.createElement("li");

                li.textContent = "No suggestions available.";

                suggestions.appendChild(li);
            }


            // SHOW ATS RESULTS

            resultBox.hidden = false;


            // AI IMPROVEMENT ASSISTANT

            showResumeImprovement(data);


            // ==================================
            // ADD PDF DOWNLOAD BUTTON
            // ==================================

            addDownloadReportButton(data);


            // SCROLL TO RESULTS

            resultBox.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

            message.textContent =
                "ATS analysis and resume improvement plan generated successfully.";

            console.log("TalentIQ ATS Result:", data);

        } catch (error) {

            message.textContent = error.message;

            console.error("ATS Error:", error);

        } finally {

            atsAnalyzeBtn.disabled = false;

            atsAnalyzeBtn.textContent =
                "Calculate ATS Score →";
        }
    });
}
