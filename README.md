# Resume Reviewer

An AI-powered resume reviewer built with **Flask** and **IBM watsonx.ai** (Llama 3.3 70B).  
Upload or paste your resume and receive a structured, scored review in seconds.

## Features

- 📄 Upload **PDF**, **DOCX**, or **TXT** resumes — or paste text directly
- 🎯 Optional **target job role** for tailored feedback
- 📊 **Overall score** (0–100) and **ATS score**
- ✅ Highlights **strengths**, **improvements**, **missing sections**, and **keyword gaps**
- ⚡ **Quick-win action items** to improve your resume immediately

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3 / Flask |
| AI Model | IBM watsonx.ai — `meta-llama/llama-3-3-70b-instruct` |
| File Parsing | PyPDF2, python-docx |
| Frontend | HTML / CSS / Vanilla JS |

## Setup

```bash
# 1. Clone the repo
git clone https://github.com/deepikabysani/resume_reviewer.git
cd resume_reviewer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure credentials
# Create a config.env file (never commit this file)
cp config.env.example config.env
# Edit config.env with your IBM watsonx.ai API key and project ID

# 4. Run
python app.py
```

Open http://localhost:5000 in your browser.

## Environment Variables

Create a `config.env` file (excluded from version control):

```
IBM_API_KEY=your_ibm_api_key
IBM_PROJECT_ID=your_project_id
IBM_URL=https://us-south.ml.cloud.ibm.com
LLM_MODEL=meta-llama/llama-3-3-70b-instruct
```

## Project Structure

```
resume_reviewer/
├── app.py              # Flask application & routes
├── resume_parser.py    # PDF/DOCX/TXT text extraction
├── requirements.txt    # Python dependencies
├── config.env          # Secrets (not committed)
├── static/
│   ├── css/style.css
│   └── js/main.js
├── templates/
│   └── index.html
└── uploads/            # Temp upload folder (not committed)
```

## License

MIT
