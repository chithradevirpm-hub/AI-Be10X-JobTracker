import re
from typing import TypedDict

COMMON_SKILLS = (
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "C",
    "C++",
    "C#",
    "Go",
    "Rust",
    "Ruby",
    "PHP",
    "Swift",
    "Kotlin",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "MongoDB",
    "Redis",
    "HTML",
    "CSS",
    "React",
    "Angular",
    "Vue",
    "Node.js",
    "Express",
    "Django",
    "Flask",
    "FastAPI",
    "Spring Boot",
    ".NET",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "GCP",
    "Terraform",
    "Git",
    "Linux",
    "CI/CD",
    "Jenkins",
    "GitHub Actions",
    "REST APIs",
    "GraphQL",
    "Kafka",
    "RabbitMQ",
    "pandas",
    "NumPy",
    "PyTorch",
    "TensorFlow",
    "scikit-learn",
)


class SkillsAnalysis(TypedDict):
    required_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_score: float


def _skill_pattern(skill: str) -> str:
    if skill == "C":
        return r"(?<![A-Za-z0-9])C(?![A-Za-z0-9+#])"
    if skill == "C++":
        return r"(?<![A-Za-z0-9])C\+\+(?![A-Za-z])"
    if skill == "C#":
        return r"(?<![A-Za-z0-9])C\#(?![A-Za-z])"
    if skill == ".NET":
        return r"(?<![A-Za-z0-9])\.NET(?![A-Za-z0-9])|(?<![A-Za-z0-9])ASP\.NET(?![A-Za-z0-9])"
    if skill == "CI/CD":
        return r"(?<!\w)CI\s*/\s*CD(?!\w)"
    if skill == "REST APIs":
        return r"(?<!\w)REST\s+APIs?(?!\w)"

    escaped = r"\s+".join(re.escape(part) for part in skill.split())
    return rf"(?<!\w){escaped}(?!\w)"


def find_skills(text: str) -> list[str]:
    """Find supported skill keywords with case-insensitive whole-term matching."""
    return [
        skill
        for skill in COMMON_SKILLS
        if re.search(_skill_pattern(skill), text, flags=re.IGNORECASE)
    ]


def analyze_job_description(
    job_description: str,
    user_skills: str,
) -> SkillsAnalysis:
    required_skills = find_skills(job_description)
    user_skill_set = set(find_skills(user_skills))
    matched_skills = [skill for skill in required_skills if skill in user_skill_set]
    missing_skills = [skill for skill in required_skills if skill not in user_skill_set]
    match_score = (
        len(matched_skills) / len(required_skills) * 100 if required_skills else 0.0
    )

    return {
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_score": match_score,
    }
