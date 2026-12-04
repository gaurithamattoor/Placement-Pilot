# PlacementPilot – Placement Readiness Coaching Agent

**PlacementPilot** is an AI-powered placement readiness coaching agent designed to help students prepare for campus placements through personalised resume analysis, job description matching, skill gap identification and structured preparation plans.  

## Features

- **Resume Analysis:** Analyses student resumes in PDF format and extracts relevant skills, qualifications and experience.
- **Job Description Analysis:** Analyses job descriptions to identify the skills, qualifications and requirements expected by recruiters.
- **Skill Gap Analysis:** Compares a student's resume against target job descriptions to identify missing skills and areas that need improvement.
- **Personalised Preparation Plan:** Generates a structured four-week placement preparation roadmap based on identified skill gaps.
- **Mentor Support:** Allows mentors to review and approve personalised preparation plans.
- **Progress Tracking:** Helps students monitor their preparation progress through the application....
- **Application Memory:** Uses SQLite to store application-related data and support progress tracking.

## How It Works

1. **Resume Upload:** The student uploads their resume in PDF format.
2. **Job Description Selection:** The student selects or provides relevant job descriptions.
3. **Resume Analysis:** The Resume Analyzer extracts the student's skills, qualifications and experience.
4. **Job Description Analysis:** The JD Analyzer identifies the key requirements of the selected job descriptions.
5. **Skill Gap Identification:** The Gap Analyzer compares the resume with the job requirements and identifies missing skills.
6. **Preparation Plan Generation:** The Plan Agent creates a personalised four-week preparation roadmap.
7. **Mentor Review:** The mentor reviews and approves the generated preparation plan.
8. **Progress Tracking:** The student tracks preparation progress through the application.

## Multi-Agent Architecture

PlacementPilot follows a multi-agent architecture in which individual agents handle different stages of the placement preparation process.

| Agent / Module | Responsibility |
|---|---|
| Resume Analyzer | Extracts and analyses information from uploaded resumes. |
| Job Description Analyzer | Identifies important skills and requirements from job descriptions. |
| Gap Analyzer | Compares resumes with job descriptions and identifies skill gaps. |
| Preparation Plan Agent | Generates personalised placement preparation plans. |
| LLM Integration | Connects the application with the Google Gemini API. |
| Memory Module | Uses SQLite for application data and memory management. |

## Technology Stack

- **Programming Language:** Python
- **Frontend and Application Framework:** Streamlit
- **AI Model:** Google Gemini API
- **PDF Processing:** pdfplumber
- **Database:** SQLite
- **Environment and Configuration:** python-dotenv

## Project Structure

```text
PlacementPilot/
│
├── agents/
│   ├── __init__.py
│   ├── llm.py
│   ├── resume_agent.py
│   ├── jd_agent.py
│   ├── gap_agent.py
│   └── plan_agent.py
│
├── sample_data/
│   ├── sample_resume_1.pdf
│   ├── sample_resume_2.pdf
│   ├── sample_jd_1.pdf
│   └── sample_jd_2.pdf
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── memory.py
├── pipeline.py
├── styles.py
├── sample_jds.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

Follow these steps to run PlacementPilot locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/placementpilot.git
cd placementpilot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API Key

Create a `.env` file in the project root directory and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at `http://localhost:8501`.

## Sample Data

The repository includes sample PDF files to help users explore and test the application's resume analysis and job description matching features.

- `sample_resume_1.pdf`
- `sample_resume_2.pdf`
- `sample_jd_1.pdf`
- `sample_jd_2.pdf`

## Security

- API keys and sensitive credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- Users should configure their own Gemini API key before running the application.

## Project Objective

PlacementPilot aims to make campus placement preparation more structured, personalised and efficient by combining AI-powered analysis, skill gap identification, mentor guidance and progress tracking.

---

**PlacementPilot – Analyse. Identify. Prepare. Succeed.**
