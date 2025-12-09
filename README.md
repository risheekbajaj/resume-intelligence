# 🚀 Resume Intelligence & Battle Arena 3D

**The Ultimate AI-Powered ATS Auditor, Resume DNA Analyzer, and Head-to-Head Candidate Battler.**
*100% Offline • Privacy-First • Enterprise-Grade Analytics*

![Python](https://img.shields.io/badge/Python-3.12-3776AB) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B) ![Plotly](https://img.shields.io/badge/3D_Viz-Plotly-3F4F75) ![NLP](https://img.shields.io/badge/NLP-Spacy%20%7C%20NLTK-green) ![License](https://img.shields.io/badge/License-MIT-blue)

---

## 🌟 Overview
**Resume Intelligence 3D** is not just a keyword counter. It is a comprehensive **Talent Analytics Suite** that visualizes candidate data in interactive 3D space. It decodes the "DNA" of a resume, detecting whether a candidate is a *Strategic Leader*, *Data Wizard*, or *Pure Technologist*.

It features a **Gamified Battle Arena** where you can pit two candidates against each other to see who wins on impact, skills, and resume health.

---

## 💎 Key Features

### 🧠 Deep Analysis Engine
* **Resume DNA:** Automatically classifies candidates into archetypes (e.g., *"The Tech Lead"*) based on skill distribution.
* **Tone Analysis:** Detects if a candidate sounds *Confident & Active* or *Passive & Dry* using Sentiment Analysis.
* **Impact Audit:** Counts quantified metrics (e.g., "$50k revenue", "20% growth") to measure candidate quality.

### 🌌 3D Visualization Lab
* **The Talent Universe:** An interactive **3D Scatter Plot** clustering candidates by Health, Impact, and Match Score.
* **Sunburst DNA Charts:** A multi-layered pie chart visualizing the hierarchy of Technical vs. Management vs. Data skills.
* **Market Position:** A distribution curve showing exactly where a candidate stands compared to the rest of the applicants.

### ⚔️ Battle Arena (Game Mode)
* **Head-to-Head:** Select two candidates to enter the ring.
* **Winning Animation:** Celebrate the winner with balloons and a victory card.
* **Radar Chart Face-Off:** A hexagonal chart comparing 4 key dimensions: *Overall Score, Resume Health, Impact, and Action Verbs*.

### 📄 Enterprise Reporting
* **Visual PDF Reports:** Generates a multi-page PDF for every candidate, embedding the **DNA Chart** image directly into the file.
* **Skill Gap Matrix:** Automatically lists which keywords from the Job Description are missing.

---

## 🛠️ Installation Guide

### Prerequisites
* Python 3.10 or newer (Python 3.12 recommended).

### 1. Clone the Repository
```bash
git clone [https://github.com/risheekbajaj/resume-intelligence.git](https://github.com/risheekbajaj/resume-intelligence.git)
cd resume-intelligence-3d
````

### 2\. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3\. Download NLP Models

This project uses **Spacy** and **NLTK** for advanced text processing. Run these commands once:

```bash
python -m spacy download en_core_web_sm
python -m nltk.downloader stopwords
```

-----

## 🚀 How to Run

Launch the dashboard using Streamlit:

```bash
python -m streamlit run app.py
```

*Note: If you have multiple Python versions installed, use the full path to your Python executable:*

```bash
"C:\Program Files\Python312\python.exe" -m streamlit run app.py
```

-----

## 📖 User Manual

### Mode 1: 🎯 Targeted (JD Match)

  * **Best for:** Hiring for a specific role.
  * **Action:** Paste a Job Description (JD) and upload resumes.
  * **Result:** Candidates are ranked by how well they match the keywords in the JD.

### Mode 2: 🏥 General Health Check

  * **Best for:** Auditing a pool of resumes without a specific job in mind.
  * **Action:** Upload resumes only.
  * **Result:** Scores are based on "Resume Health" (Formatting, Grammar, Quantification, and Impact).

### The Tabs

1.  **🏆 Leaderboard:** Sortable table of all candidates.
2.  **🔬 DNA Lab:** Deep dive into individual profiles with Word Clouds and Tone Gauges.
3.  **🌌 3D Analytics:** Explore the entire candidate pool in 3D space.
4.  **⚔️ Battle Arena:** Pick 2 candidates and fight\!
5.  **📄 Deep Reports:** Download the PDF audit for any candidate.

-----

## 📂 Project Structure

```text
resume-intelligence-3d/
│
├── app.py                # The Streamlit Frontend (UI, 3D Charts, Battle Mode)
├── utils.py              # The Brain (NLP, Math, PDF Generation, Visuals)
├── requirements.txt      # List of dependencies
└── README.md             # This file
```

-----

## 📦 Tech Stack

  * **Frontend:** Streamlit
  * **Data Processing:** Pandas, NumPy
  * **NLP & AI:** Spacy, NLTK, TextBlob, Scikit-Learn (TF-IDF)
  * **Visualization:** Plotly (3D & Interactive), Matplotlib, WordCloud
  * **Reporting:** FPDF (PDF Generation)
  * **PDF Parsing:** PDFPlumber

-----

## 🔮 Future Roadmap

  * [ ] **OCR Integration:** Add Tesseract to read scanned image resumes.
  * [ ] **Local LLM Chat:** Integrate Ollama (Llama 3) for Q\&A with resumes.
  * [ ] **Email Assistant:** Auto-draft interview invites for top candidates.

-----

## 🤝 Contributing

Contributions are welcome\! Please fork the repository and submit a pull request.

## 📄 License

This project is licensed under the MIT License.
