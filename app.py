"""ApplyAI — tailor cover letters & cold emails to a job description.

1. Offline analysis: extracts skills/keywords from the job description and checks
   which ones the resume covers (match score, matched, missing).
2. Gemini writes the cover letter / cold email / LinkedIn note, told to use only
   facts from the resume and to address the job's top requirements.
"""
import os
import re

import gradio as gr

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

SKILLS = """python javascript typescript java c++ c# go rust php ruby kotlin swift sql nosql html css react next.js
vue angular svelte node.js express django flask fastapi spring graphql rest api docker kubernetes aws azure gcp
linux git ci/cd github actions terraform postgresql mysql mongodb redis sqlite supabase firebase tailwind figma
machine learning deep learning nlp computer vision pytorch tensorflow scikit-learn pandas numpy llm rag
langchain prompt engineering openai gemini data analysis power bi tableau excel blender maya houdini
nuke after effects premiere pro davinci resolve unreal engine unity substance painter zbrush cinema 4d
3d modeling animation rigging lighting rendering compositing vfx motion graphics texturing video editing
communication teamwork leadership agile scrum testing jest selenium security oauth microservices""".split("\n")
# Multi-word skills are matched as whole phrases; their single words are not matched alone.
SKILL_LIST = sorted(set(
    ["machine learning", "deep learning", "computer vision", "prompt engineering", "data analysis", "power bi",
     "after effects", "premiere pro", "davinci resolve", "unreal engine", "substance painter", "cinema 4d",
     "3d modeling", "motion graphics", "video editing", "github actions", "ci/cd", "rest api", "scikit-learn",
     "node.js", "next.js", "c++", "c#"]
    + [w for line in SKILLS for w in line.split() if w not in
       {"machine", "learning", "deep", "computer", "vision", "prompt", "engineering", "data", "analysis", "power",
        "bi", "after", "effects", "premiere", "pro", "davinci", "resolve", "unreal", "engine", "substance",
        "painter", "cinema", "4d", "3d", "modeling", "motion", "graphics", "video", "editing", "github",
        "actions", "rest", "api"}]
), key=len, reverse=True)


def find_skills(text: str) -> set[str]:
    t = " " + re.sub(r"[^a-z0-9+#./ ]", " ", text.lower()) + " "
    found = set()
    for s in SKILL_LIST:
        if re.search(rf"(?<![a-z0-9]){re.escape(s)}(?![a-z0-9+#])", t):
            found.add(s)
    return found


def analyse(resume: str, jd: str):
    want, have = find_skills(jd), find_skills(resume)
    matched, missing = sorted(want & have), sorted(want - have)
    score = round(100 * len(matched) / len(want)) if want else 0
    return score, matched, missing


def build_prompt(resume, jd, kind, tone, name, company):
    score, matched, missing = analyse(resume, jd)
    length = {"Cover letter": "250-330 words, 4 short paragraphs",
              "Cold email": "120-170 words with a specific subject line on the first line",
              "LinkedIn message": "under 280 characters"}[kind]
    return f"""Write a {kind.lower()} for {name or 'the candidate'} applying to {company or 'the company'}.
Tone: {tone}. Length: {length}.
Rules:
- Use ONLY facts found in the resume. Never invent jobs, degrees, numbers or skills.
- Lead with the candidate's most relevant project or result for THIS job.
- Naturally mention these matching skills where true: {', '.join(matched) or 'n/a'}.
- Do not claim these skills (not in the resume): {', '.join(missing) or 'none'}; if one is central, show eagerness to learn it instead.
- End with a clear, polite call to action. No clichés like "I am writing to express my interest".

RESUME:
{resume}

JOB DESCRIPTION:
{jd}
"""


def generate(prompt: str) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return "⚠️ Set GEMINI_API_KEY to generate text (free key: https://aistudio.google.com/apikey)."
    from google import genai
    return genai.Client(api_key=key).models.generate_content(model=MODEL, contents=prompt).text


def run(resume, jd, kind, tone, name, company):
    if len(resume.strip()) < 50 or len(jd.strip()) < 50:
        return "Paste a resume and a job description (at least a few lines each).", ""
    score, matched, missing = analyse(resume, jd)
    bar = "🟩" * (score // 10) + "⬜" * (10 - score // 10)
    report = (f"### Match score: {score}%\n{bar}\n\n"
              f"**✅ You have:** {', '.join(matched) or '—'}\n\n"
              f"**⚠️ Job asks for, not in resume:** {', '.join(missing) or 'nothing — great fit!'}")
    return report, generate(build_prompt(resume, jd, kind, tone, name, company))


with gr.Blocks(title="ApplyAI — tailored applications") as demo:
    gr.Markdown("# ✉️ ApplyAI\nPaste your resume and a job description. Get a skill-match report and a tailored cover letter, cold email or LinkedIn note — grounded in your real experience.")
    with gr.Row():
        resume = gr.Textbox(lines=14, label="Your resume (plain text)")
        jd = gr.Textbox(lines=14, label="Job description")
    with gr.Row():
        kind = gr.Radio(["Cover letter", "Cold email", "LinkedIn message"], value="Cold email", label="Write a…")
        tone = gr.Dropdown(["Confident", "Friendly", "Formal", "Enthusiastic"], value="Confident", label="Tone")
        name = gr.Textbox(label="Your name")
        company = gr.Textbox(label="Company")
    go = gr.Button("Analyse & write", variant="primary")
    with gr.Row():
        report = gr.Markdown()
        out = gr.Textbox(lines=16, label="Draft (edit before sending)")
    go.click(run, [resume, jd, kind, tone, name, company], [report, out])

if __name__ == "__main__":
    # 0.0.0.0 + $PORT so it also runs on hosts like Render; locally it opens on http://127.0.0.1:7860
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
