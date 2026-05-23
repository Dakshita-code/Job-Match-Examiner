# analyzer.py
# NLP logic for the job match tool.
# Skill extraction, gap detection, and recommendations live here
# so they can be tested separately from the Streamlit UI.

import re

# skill list I built out manually based on job descriptions I was seeing
# during my own job search — covers data, analytics, AI, cloud, and PM skills
# not exhaustive but covers what actually shows up in JDs

SKILLS = {
    # programming
    "python", "r", "java", "javascript", "scala", "c++",
    # databases and querying
    "sql", "mysql", "postgresql", "oracle", "nosql", "mongodb",
    "spark", "hadoop", "hive", "databricks", "snowflake", "bigquery", "dbt",
    # BI and visualization
    "power bi", "tableau", "looker", "qlik", "excel", "chart.js",
    "matplotlib", "seaborn", "plotly",
    # ML and AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "scikit-learn", "tensorflow", "pytorch", "keras", "xgboost",
    "random forest", "decision tree", "logistic regression", "svm",
    "computer vision", "llm", "langchain", "openai", "rag",
    "prompt engineering", "hugging face", "transformers",
    # cloud and devops
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "airflow", "mlflow", "ci/cd", "git", "github",
    # analytics and business
    "statistics", "forecasting", "a/b testing", "regression analysis",
    "data modeling", "etl", "data pipeline", "data warehouse",
    "business intelligence", "kpi", "dashboards", "reporting",
    "supply chain", "product analytics", "financial modeling",
    # supply chain tools from my internship background
    "kinaxis", "sap", "erp", "demand planning", "inventory management",
    # project management
    "agile", "scrum", "jira", "stakeholder management", "cross-functional",
    "requirements gathering", "roadmap", "project management",
}


def normalise(text):
    text = text.lower()
    text = re.sub(r"[^\w\s+#./]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def extract_skills(text):
    # check multi-word skills before single words
    # otherwise "r" matches inside "forecasting" etc
    text_norm = normalise(text)
    found = set()
    for skill in SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_norm):
            found.add(skill)
    return found


def get_missing_skills(resume_skills, job_skills):
    # what the job wants that my resume doesn't have
    return job_skills - resume_skills


def get_recommendations(score, missing, resume_text):
    recs = []
    text_lower = resume_text.lower()

    # top level advice based on score band
    if score < 45:
        recs.append(
            "Your resume language is quite different from this job description. "
            "Try using their exact terminology — if they say 'data pipeline' and "
            "you say 'data workflow', just swap it. Same experience, better match."
        )
    elif score < 70:
        recs.append(
            "Decent overlap but not strong enough. The gap is usually vocabulary — "
            "you have the right experience but aren't using the same words they are. "
            "Go through the JD and match their specific tool names and action verbs."
        )
    else:
        recs.append(
            "Strong match. Make sure your top two or three bullet points directly "
            "reflect the most important requirements in the JD — that's what gets "
            "read in the first few seconds."
        )

    # flag high-value missing tools specifically
    # these come up way more than people realize in data and AI JDs
    important_missing = {
        "aws", "snowflake", "databricks", "spark", "airflow",
        "mlflow", "kubernetes", "dbt", "bigquery"
    }
    flagged = missing & important_missing
    if flagged:
        recs.append(
            f"These tools are missing but appear constantly in data/AI JDs: "
            f"{', '.join(sorted(flagged))}. If you have any adjacent experience "
            f"(e.g. AWS RDS or S3 counts as cloud), spell it out explicitly."
        )

    # check for quantified results — numbers, percentages, dollar amounts
    numbers = re.findall(r"\d+%|\d+ percent|\d+x|\$\d+", text_lower)
    if len(numbers) < 3:
        recs.append(
            f"Only {len(numbers)} measurable result(s) visible in your resume. "
            "Recruiters respond to numbers — 'improved efficiency by 30%' lands "
            "better than 'improved efficiency'. Add at least 3-4 quantified outcomes."
        )

    # dashboard mention without naming the tool
    bi_tools = {"power bi", "tableau", "looker", "qlik"}
    if "dashboard" in text_lower and not (bi_tools & extract_skills(resume_text)):
        recs.append(
            "You mention dashboards but don't name a BI tool anywhere. "
            "Add Power BI or Tableau explicitly — even in a skills list. "
            "ATS systems look for tool names, not just 'dashboard'."
        )

    # cloud gap
    cloud = {"aws", "azure", "gcp", "google cloud"}
    if cloud & missing and not cloud & extract_skills(resume_text):
        recs.append(
            "No cloud platform appears in your resume but this role expects one. "
            "Even basic AWS or GCP experience from a project is worth listing."
        )

    # low score summary tip
    if score < 60:
        recs.append(
            "Add a 2-line summary at the top of your resume that names the role "
            "and your top 3 matching skills from this JD. ATS systems weight the "
            "top of the document more than the rest."
        )

    return recs
