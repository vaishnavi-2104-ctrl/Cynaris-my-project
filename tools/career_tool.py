"""
Career Guidance Tool — provides structured career path recommendations,
skill-gap analysis, and learning roadmaps.
"""

from .base_tool import BaseTool

CAREER_DATA = {
    "ai_ml_engineer": {
        "title": "AI/ML Engineer",
        "description": "Design, build, and deploy machine learning models and AI systems.",
        "skills": [
            "Python", "NumPy", "Pandas", "Scikit-learn", "TensorFlow or PyTorch",
            "SQL", "Statistics & Probability", "Data Preprocessing",
            "Model Evaluation", "MLOps basics", "Git",
        ],
        "roadmap": [
            "1. Master Python and data manipulation (Pandas, NumPy)",
            "2. Learn statistics and probability fundamentals",
            "3. Study machine learning algorithms (Scikit-learn)",
            "4. Practice deep learning (PyTorch or TensorFlow)",
            "5. Build end-to-end ML projects",
            "6. Learn model deployment (FastAPI, Docker, cloud basics)",
            "7. Contribute to open-source AI projects",
            "8. Build a portfolio with 3-5 diverse projects",
        ],
        "resources": [
            "fast.ai — Practical Deep Learning",
            "Andrew Ng's Machine Learning Specialization (Coursera)",
            "Hands-On Machine Learning (book by Aurélien Géron)",
            "Kaggle competitions for practice",
            "Papers with Code — read research papers",
        ],
        "timeline": "6-12 months for entry-level, 2+ years for mid-level",
    },
    "python_developer": {
        "title": "Python Developer",
        "description": "Build web applications, APIs, scripts, and automation tools in Python.",
        "skills": [
            "Python", "FastAPI or Django or Flask", "SQL", "SQLAlchemy",
            "Git", "REST APIs", "Testing (pytest)", "Docker basics",
            "HTML/CSS basics", "Linux command line",
        ],
        "roadmap": [
            "1. Master Python fundamentals and OOP",
            "2. Learn a web framework (FastAPI recommended)",
            "3. Understand databases and ORMs (SQLAlchemy)",
            "4. Practice building REST APIs",
            "5. Write tests with pytest",
            "6. Learn Docker and deployment basics",
            "7. Build 3-5 portfolio projects",
            "8. Contribute to open source",
        ],
        "resources": [
            "Python.org official documentation",
            "FastAPI documentation — excellent for beginners",
            "Real Python — in-depth tutorials",
            "GitHub — explore popular Python repos",
        ],
        "timeline": "4-8 months for entry-level",
    },
    "data_scientist": {
        "title": "Data Scientist",
        "description": "Analyse data, build predictive models, and generate insights.",
        "skills": [
            "Python or R", "SQL", "Pandas", "NumPy", "Matplotlib/Seaborn",
            "Scikit-learn", "Statistics", "Machine Learning",
            "Jupyter Notebooks", "Data Storytelling", "Excel",
        ],
        "roadmap": [
            "1. Learn Python and SQL fundamentals",
            "2. Master data manipulation with Pandas",
            "3. Study statistics and exploratory data analysis",
            "4. Learn machine learning fundamentals",
            "5. Practice with real datasets (Kaggle, UCI)",
            "6. Build data visualisation skills",
            "7. Create a portfolio of analysis projects",
            "8. Learn business communication of insights",
        ],
        "resources": [
            "Kaggle Learn — free, hands-on courses",
            "StatQuest on YouTube — statistics explained clearly",
            "Python for Data Analysis (book by Wes McKinney)",
            "DataCamp or Codecademy for structured learning",
        ],
        "timeline": "6-12 months for entry-level",
    },
    "devops_engineer": {
        "title": "DevOps Engineer",
        "description": "Automate infrastructure, CI/CD pipelines, and deployment processes.",
        "skills": [
            "Linux", "Shell scripting", "Git", "Docker", "Kubernetes basics",
            "CI/CD (GitHub Actions, Jenkins)", "Cloud (AWS/GCP/Azure basics)",
            "Monitoring (Prometheus, Grafana)", "Infrastructure as Code (Terraform)",
        ],
        "roadmap": [
            "1. Master Linux and command line",
            "2. Learn Git and version control workflows",
            "3. Understand Docker and containerisation",
            "4. Set up a CI/CD pipeline",
            "5. Learn a cloud provider (AWS free tier)",
            "6. Study Kubernetes basics",
            "7. Practice Infrastructure as Code",
            "8. Build monitoring and alerting skills",
        ],
        "resources": [
            "Linux Foundation free courses",
            "Docker official documentation",
            "AWS free tier + official tutorials",
            "The DevOps Handbook (book)",
        ],
        "timeline": "8-18 months for entry-level",
    },
}

INTERNSHIP_TIPS = [
    "Tailor your resume to each job description using relevant keywords.",
    "Build a GitHub portfolio with 3-5 well-documented projects.",
    "Write a clear README for every project explaining what it does and how to run it.",
    "Practice LeetCode Easy and Medium problems for technical interviews.",
    "Network on LinkedIn — connect with people in your target field.",
    "Apply to internships early; many programs fill spots 3-6 months in advance.",
    "Prepare a 2-minute elevator pitch about your skills and goals.",
    "Follow up after interviews within 24 hours with a thank-you note.",
    "Contribute to open-source projects to demonstrate real collaboration skills.",
    "Take on personal projects that solve real problems you care about.",
]

RESUME_TIPS = [
    "Use a clean, ATS-friendly format (single column, standard fonts).",
    "Lead each bullet point with a strong action verb (Built, Designed, Implemented).",
    "Quantify achievements where possible (e.g. 'Reduced load time by 40%').",
    "Put your most impressive projects near the top.",
    "Include GitHub and LinkedIn URLs.",
    "Keep it to one page for entry-level positions.",
    "List relevant coursework if you lack professional experience.",
    "Proofread carefully — typos are disqualifying at top companies.",
]


class CareerTool(BaseTool):
    name = "career_guidance"
    description = (
        "Provide career path recommendations, skill-gap analysis, "
        "learning roadmaps, internship tips, and resume advice."
    )
    parameters_schema = {
        "type": "object",
        "properties": {
            "query_type": {
                "type": "string",
                "description": "Type of guidance: 'career_path', 'internship_tips', 'resume_tips', 'skills'",
                "enum": ["career_path", "internship_tips", "resume_tips", "skills"],
            },
            "career_role": {
                "type": "string",
                "description": "Target role: 'ai_ml_engineer', 'python_developer', 'data_scientist', 'devops_engineer'",
                "enum": ["ai_ml_engineer", "python_developer", "data_scientist", "devops_engineer"],
            },
        },
        "required": ["query_type"],
    }

    def execute(self, query_type: str = "career_path",
                career_role: str = "ai_ml_engineer", **kwargs) -> dict:
        if query_type == "internship_tips":
            return {
                "success": True,
                "result": INTERNSHIP_TIPS,
                "message": "Here are actionable internship tips:\n" +
                           "\n".join(f"• {t}" for t in INTERNSHIP_TIPS),
            }

        if query_type == "resume_tips":
            return {
                "success": True,
                "result": RESUME_TIPS,
                "message": "Resume improvement tips:\n" +
                           "\n".join(f"• {t}" for t in RESUME_TIPS),
            }

        role_data = CAREER_DATA.get(career_role, CAREER_DATA["ai_ml_engineer"])

        if query_type == "skills":
            return {
                "success": True,
                "result": role_data["skills"],
                "message": f"Key skills for {role_data['title']}:\n" +
                           "\n".join(f"• {s}" for s in role_data["skills"]),
            }

        # Default: full career path
        lines = [
            f"**Career: {role_data['title']}**",
            f"{role_data['description']}",
            "",
            f"**Timeline:** {role_data['timeline']}",
            "",
            "**Key Skills:**",
        ] + [f"• {s}" for s in role_data["skills"]] + [
            "",
            "**Learning Roadmap:**",
        ] + role_data["roadmap"] + [
            "",
            "**Recommended Resources:**",
        ] + [f"• {r}" for r in role_data["resources"]]

        return {
            "success": True,
            "result": role_data,
            "message": "\n".join(lines),
        }
