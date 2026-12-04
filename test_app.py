import app

RESUME = "Full-stack developer. Built a SaaS with Node.js, Express, SQLite and Docker. Blender 3D modeling, Python, React basics."
JD = "We need a developer with React, Node.js, PostgreSQL, Docker and AWS experience. Python is a plus. Must know Git."

def test_skill_extraction_handles_symbols():
    s = app.find_skills("Experience with C++, C#, Node.js and CI/CD pipelines")
    assert {"c++", "c#", "node.js", "ci/cd"} <= s

def test_analysis():
    score, matched, missing = app.analyse(RESUME, JD)
    assert {"react", "node.js", "docker", "python"} <= set(matched)
    assert {"postgresql", "aws", "git"} <= set(missing)
    assert 0 < score < 100

def test_prompt_guards_against_invention():
    p = app.build_prompt(RESUME, JD, "Cold email", "Friendly", "Aditya", "Acme")
    assert "Never invent" in p and "aws" in p and "subject line" in p

def test_run_without_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    report, out = app.run(RESUME * 2, JD * 2, "Cover letter", "Formal", "A", "B")
    assert "Match score" in report and "GEMINI_API_KEY" in out
