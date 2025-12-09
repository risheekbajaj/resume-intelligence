import pdfplumber
import re
import textstat
import spacy
from textblob import TextBlob
from fpdf import FPDF
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import tempfile
import os
import nltk
from nltk.corpus import stopwords
import requests

# --- INITIALIZATION ---
try:
    nlp = spacy.load("en_core_web_sm")
except:
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

stop_words = set(stopwords.words('english'))

# --- DATABASE ---
SKILL_DB = {
    "Technical": ["python", "sql", "java", "react", "aws", "docker", "kubernetes", "linux", "html", "css", "javascript", "node", "git", "c++", "c#", "azure", "gcp", "tableau", "powerbi"],
    "Management": ["agile", "scrum", "project management", "budgeting", "strategy", "leadership", "mentoring", "hiring", "roadmap", "stakeholder", "kpi"],
    "Data Science": ["machine learning", "tensorflow", "pytorch", "pandas", "numpy", "statistics", "forecasting", "etl", "big data", "hadoop", "spark"],
    "Soft Skills": ["communication", "teamwork", "problem solving", "adaptability", "critical thinking", "time management", "creativity", "collaboration", "emotional intelligence"]
}

ACTION_VERBS = ["achieved", "managed", "created", "developed", "increased", "decreased", "improved", "launched", "negotiated", "led", "designed", "analyzed", "generated", "saved", "accelerated", "engineered", "spearheaded"]
WEAK_PHRASES = ["responsible for", "duties included", "helped", "assisted", "worked on", "attempted to", "familiar with"]

# --- HELPER FUNCTIONS ---
def extract_text(file):
    try:
        with pdfplumber.open(file) as pdf:
            return " ".join([p.extract_text() or "" for p in pdf.pages])
    except: return ""

def clean_text(text):
    return re.sub(r'[^a-zA-Z0-9\s]', '', text.lower())

def clean_for_pdf(text):
    if not isinstance(text, str): return str(text)
    return text.encode('latin-1', 'ignore').decode('latin-1')

# --- DARK MODE VISUALIZATION ENGINES ---
def generate_wordcloud(text):
    """Generates a Neon/Dark Word Cloud."""
    return WordCloud(
        width=800, 
        height=400, 
        background_color='#0E1117', # Matches Streamlit Dark BG
        colormap='cool',            # Neon Cyan/Purple
        contour_color='#00FF00', 
        contour_width=0
    ).generate(text)

def create_dna_chart(dist):
    """Generates a Dark Mode Pie Chart for the PDF."""
    labels = [k for k, v in dist.items() if v > 0]
    sizes = [v for k, v in dist.items() if v > 0]
    
    # Neon Color Palette
    colors = ['#FF007F', '#00E5FF', '#76FF03', '#D500F9'] 
    
    if not sizes: return None

    # Use explicit Figure/Axes to avoid threading errors
    fig, ax = plt.subplots(figsize=(4, 4), facecolor='#0E1117')
    
    wedges, texts, autotexts = ax.pie(
        sizes, 
        labels=labels, 
        autopct='%1.1f%%', 
        colors=colors, 
        startangle=90,
        textprops=dict(color="white") # White text for dark mode
    )
    
    plt.setp(autotexts, size=10, weight="bold")
    plt.setp(texts, size=12)
    ax.axis('equal')
    
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
    plt.savefig(temp_file.name, bbox_inches='tight', facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close(fig) # Close explicitly
    return temp_file.name

def get_top_keywords(text, n=15):
    clean = clean_text(text)
    words = [w for w in clean.split() if w not in stop_words and len(w) > 3]
    freq = Counter(words)
    return dict(freq.most_common(n))

# --- ANALYSIS MODULES ---
def analyze_tone(text):
    blob = TextBlob(text)
    if blob.sentiment.polarity > 0.15: return "Confident & Active", blob.sentiment.polarity
    elif blob.sentiment.polarity > 0.05: return "Professional", blob.sentiment.polarity
    else: return "Passive / Dry", blob.sentiment.polarity

def analyze_focus_area(text):
    clean = clean_text(text)
    scores = {"Technical": 0, "Management": 0, "Data Science": 0}
    for category, keywords in SKILL_DB.items():
        if category == "Soft Skills": continue
        count = sum(1 for k in keywords if f" {k} " in f" {clean} ")
        scores[category] = count
    
    total = sum(scores.values()) or 1
    dist = {k: round((v/total)*100, 1) for k, v in scores.items()}
    primary = max(dist, key=dist.get)
    return primary, dist, scores

def get_dna_archetype(dist):
    tech = dist.get("Technical", 0)
    mgmt = dist.get("Management", 0)
    data = dist.get("Data Science", 0)
    
    if tech > 60: return "The Pure Technologist 💻"
    if mgmt > 50: return "The Strategic Leader 👔"
    if data > 50: return "The Data Wizard 🔮"
    if tech > 30 and mgmt > 30: return "The Tech Lead ⚖️"
    if tech > 30 and data > 30: return "The AI Engineer 🤖"
    return "The Generalist 🌐"

def analyze_completeness(text):
    missing = []
    if not re.search(r'[\w\.-]+@[\w\.-]+', text): missing.append("Email")
    if not re.search(r'\d{3}[-\.\s]??\d{3}[-\.\s]??\d{4}', text): missing.append("Phone")
    if "linkedin" not in text.lower(): missing.append("LinkedIn")
    score = 100 - (len(missing) * 15)
    return max(0, score), missing

def extract_entities(text):
    doc = nlp(text)
    orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG" and len(ent.text) > 2]
    return list(set(orgs))[:6]

def query_local_llm(resume_text, prompt_type="summary"):
    """Connects to Ollama (Llama 3) running locally."""
    url = "http://localhost:11434/api/generate"
    prompts = {
        "summary": f"Summarize this candidate in 3 bullets:\n\n{resume_text[:2000]}",
        "red_flags": f"Find red flags (gaps, vague terms) in this resume:\n\n{resume_text[:2000]}"
    }
    payload = {"model": "llama3.2", "prompt": prompts.get(prompt_type, prompts["summary"]), "stream": False}
    try:
        response = requests.post(url, json=payload)
        return response.json().get("response", "No response.") if response.status_code == 200 else "Ollama Error."
    except: return "⚠️ Ollama is not running. Please run 'ollama serve' in terminal."

def deep_analyze(text, jd=None):
    # Metrics
    readability = textstat.flesch_reading_ease(text)
    tone_label, tone_score = analyze_tone(text)
    focus, dist, raw_scores = analyze_focus_area(text)
    archetype = get_dna_archetype(dist)
    comp_score, missing_contact = analyze_completeness(text)
    entities = extract_entities(text)
    
    clean = clean_text(text)
    verb_count = sum(1 for w in clean.split() if w in ACTION_VERBS)
    weak_count = sum(1 for phrase in WEAK_PHRASES if phrase in clean)
    metrics = re.findall(r'\d+%|\$\d+|\d+k\b|\d+\s?users', text.lower())
    quant_score = min(100, len(metrics) * 12)
    soft_skills = [s for s in SKILL_DB["Soft Skills"] if f" {s} " in f" {clean} "]
    
    match_score = 0
    missing_kw = []
    if jd:
        vec = TfidfVectorizer(stop_words='english')
        try:
            matrix = vec.fit_transform([text, jd])
            match_score = round(cosine_similarity(matrix)[0][1] * 100, 1)
        except: pass
        
        jd_clean = clean_text(jd)
        all_tech = SKILL_DB["Technical"] + SKILL_DB["Data Science"]
        jd_tech = set([w for w in all_tech if f" {w} " in f" {jd_clean} "])
        res_tech = set([w for w in all_tech if f" {w} " in f" {clean} "])
        missing_kw = list(jd_tech - res_tech)

    health_score = (quant_score * 0.3) + (comp_score * 0.2) + (max(0, 100-weak_count*5)*0.2) + (readability*0.1) + (min(100, verb_count*10)*0.2)
    final_score = (match_score * 0.6 + health_score * 0.4) if jd else health_score

    return {
        "final_score": round(final_score, 1),
        "health_score": round(health_score, 1),
        "match_score": match_score if jd else 0,
        "quant_count": len(metrics),
        "quant_score": quant_score,
        "verb_count": verb_count,
        "tone": tone_label,
        "tone_score": tone_score, 
        "focus": focus,
        "focus_dist": dist,
        "archetype": archetype,
        "raw_scores": raw_scores,
        "soft_skills": soft_skills,
        "missing_contact": missing_contact,
        "missing_keywords": missing_kw,
        "entities": entities
    }

# --- PDF GENERATOR ---
class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'Candidate Intelligence Report', 0, 1, 'R')
        self.ln(5)
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    def chapter_title(self, title):
        self.set_font('Arial', 'B', 16)
        self.set_fill_color(200, 200, 200)
        self.cell(0, 12, clean_for_pdf(title), 0, 1, 'L', fill=True)
        self.ln(5)
    def chapter_body(self, body):
        self.set_font('Arial', size=11)
        self.multi_cell(0, 7, clean_for_pdf(body))
        self.ln()

def generate_pdf(data, name):
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 24)
    safe_name = clean_for_pdf(name)
    pdf.cell(0, 20, f"Analysis: {safe_name}", 0, 1, 'C')
    pdf.ln(5)
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(100, 10, f"Overall Score: {data['final_score']}/100", 0, 0)
    pdf.cell(100, 10, f"Match Score: {data['match_score']}%", 0, 1)
    pdf.ln(5)
    pdf.chapter_title("1. Resume DNA & Archetype")
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, f"Detected Archetype: {clean_for_pdf(data['archetype'])}", 0, 1)
    pdf.set_font('Arial', '', 11)
    pdf.multi_cell(0, 7, f"Tone: {data['tone']}. Focus: {data['focus']}.")
    
    # Insert Chart
    chart_path = create_dna_chart(data['focus_dist'])
    if chart_path:
        pdf.ln(5)
        pdf.image(chart_path, x=60, w=90)
        os.remove(chart_path)
    pdf.ln(10)
    
    pdf.chapter_title("2. Impact Audit")
    pdf.chapter_body(f"Quantified Metrics Found: {data['quant_count']}")
    pdf.chapter_body(f"Action Verbs Used: {data['verb_count']}")
    
    if data['missing_keywords']:
        pdf.chapter_title("3. Skill Gaps")
        pdf.set_text_color(200, 50, 50)
        pdf.multi_cell(0, 7, clean_for_pdf(", ".join(data['missing_keywords'])))
        pdf.set_text_color(0, 0, 0)
        
    return pdf.output(dest='S').encode('latin-1', 'replace')