import os
import json
import re
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from resume_parser import extract_text_from_file
from ibm_watsonx_ai import Credentials
from ibm_watsonx_ai.foundation_models import ModelInference
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams

# Load environment variables
load_dotenv("config.env")

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB limit
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

# ---------- IBM watsonx.ai setup ----------
IBM_API_KEY   = os.getenv("IBM_API_KEY")
IBM_URL       = os.getenv("IBM_URL", "https://us-south.ml.cloud.ibm.com")
PROJECT_ID    = os.getenv("IBM_PROJECT_ID")
MODEL_ID      = os.getenv("LLM_MODEL", "meta-llama/llama-3-3-70b-instruct")

credentials = Credentials(url=IBM_URL, api_key=IBM_API_KEY)

# Lazy model init: create on first request to avoid blocking app startup
_model = None

def get_model():
    global _model
    if _model is None:
        _model = ModelInference(
            model_id=MODEL_ID,
            credentials=credentials,
            project_id=PROJECT_ID,
            params={
                GenParams.MAX_NEW_TOKENS: 1200,
                GenParams.TEMPERATURE:    0.4,
                GenParams.TOP_P:          0.9,
                GenParams.REPETITION_PENALTY: 1.1,
            },
        )
    return _model

# ---------- Helpers ----------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def build_prompt(resume_text: str, job_role: str = "") -> str:
    role_line = f"The candidate is applying for: **{job_role}**.\n" if job_role.strip() else ""
    return f"""You are an expert HR consultant and professional resume coach with 15+ years of experience.
Analyse the resume below and provide a detailed, structured review.

{role_line}
=== RESUME ===
{resume_text[:4000]}
=== END RESUME ===

Respond ONLY with a valid JSON object (no markdown fences, no extra text) in this exact structure:
{{
  "overall_score": <integer 0-100>,
  "summary": "<2-3 sentence executive summary>",
  "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
  "improvements": [
    {{"area": "<area>", "issue": "<what is wrong>", "suggestion": "<how to fix it>"}},
    {{"area": "<area>", "issue": "<what is wrong>", "suggestion": "<how to fix it>"}},
    {{"area": "<area>", "issue": "<what is wrong>", "suggestion": "<how to fix it>"}}
  ],
  "missing_sections": ["<section 1>", "<section 2>"],
  "keyword_gaps": ["<keyword 1>", "<keyword 2>", "<keyword 3>"],
  "ats_score": <integer 0-100>,
  "action_items": ["<quick win 1>", "<quick win 2>", "<quick win 3>"]
}}"""


def parse_llm_response(raw: str) -> dict:
    """Extract and parse JSON from LLM output, handling common quirks."""
    # Strip markdown fences if present
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()
    # Find the first { ... } block
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    # Fallback: return error structure
    return {
        "overall_score": 0,
        "summary": "Could not parse the AI response. Please try again.",
        "strengths": [],
        "improvements": [],
        "missing_sections": [],
        "keyword_gaps": [],
        "ats_score": 0,
        "action_items": [],
        "raw_response": raw[:500],
    }


# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyse", methods=["POST"])
def analyse():
    resume_text = ""
    job_role    = request.form.get("job_role", "").strip()

    # ---- Accept uploaded file OR pasted text ----
    if "resume_file" in request.files and request.files["resume_file"].filename:
        file = request.files["resume_file"]
        if not allowed_file(file.filename):
            return jsonify({"error": "Unsupported file type. Upload PDF, DOCX, or TXT."}), 400
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        try:
            resume_text = extract_text_from_file(filepath)
        finally:
            os.remove(filepath)          # clean up immediately
    elif "resume_text" in request.form and request.form["resume_text"].strip():
        resume_text = request.form["resume_text"].strip()
    else:
        return jsonify({"error": "Please provide a resume file or paste resume text."}), 400

    if len(resume_text) < 50:
        return jsonify({"error": "Resume text is too short to analyse."}), 400

    prompt = build_prompt(resume_text, job_role)
    try:
        model = get_model()
        response = model.generate_text(prompt=prompt)
        result   = parse_llm_response(response)
    except Exception as exc:
        return jsonify({"error": f"AI service error: {str(exc)}"}), 500

    return jsonify(result)


if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    app.run(debug=True, port=5000)
