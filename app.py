import streamlit as st
import utils
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import matplotlib.pyplot as plt
import time

st.set_page_config(page_title="Resume Intelligence 3D", page_icon="🔮", layout="wide")

# --- DARK MODE / CYBERPUNK CSS ---
st.markdown("""
<style>
    /* Global Text */
    h1, h2, h3, h4 { color: #ffffff !important; font-family: 'Segoe UI', sans-serif; }
    p, li, label { color: #e0e0e0 !important; }

    /* Winner Card - Neon Green Glow */
    .winner-card { 
        background-color: #1b5e20; border: 2px solid #69f0ae; color: white;
        padding: 20px; border-radius: 15px; text-align: center; box-shadow: 0 0 20px #69f0ae;
    }
    
    /* Loser Card - Dim Orange */
    .loser-card { 
        background-color: #3e2723; border: 2px solid #ffab91; color: white;
        padding: 20px; border-radius: 15px; text-align: center; opacity: 0.9;
    }
    
    /* VS Badge */
    .vs-badge { font-size: 50px; font-weight: 900; color: #ffeb3b; text-align: center; padding-top: 40px; text-shadow: 0 0 15px #ffeb3b; }
    
    /* DNA Archetype Card - Dark Purple Neon */
    .dna-card { 
        background-color: #2d1b2e; padding: 20px; border-radius: 12px; 
        border: 2px solid #e040fb; text-align: center; color: white;
        box-shadow: 0 0 15px #e040fb; margin-bottom: 20px;
    }

    /* Metric Card - Cyber Blue */
    .metric-card { 
        background-color: #0d1117; padding: 15px; border-radius: 10px; 
        border-left: 5px solid #00e5ff; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.title("🔮 Resume Intel 3D")
    mode = st.radio("Analysis Mode:", ["🎯 Targeted (JD Match)", "🏥 General Health Check"])
    
    jd = None
    if mode == "🎯 Targeted (JD Match)":
        jd = st.text_area("Paste Job Description", height=150)
    
    files = st.file_uploader("Upload Resumes (PDF)", type=["pdf"], accept_multiple_files=True)
    run = st.button("🚀 Run Analysis", type="primary", use_container_width=True)

if "results" not in st.session_state:
    st.session_state.results = []

# --- MAIN ANALYSIS ---
if run and files:
    results = []
    bar = st.progress(0)
    for i, f in enumerate(files):
        text = utils.extract_text(f)
        if text:
            data = utils.deep_analyze(text, jd)
            data['name'] = f.name
            data['full_text'] = text
            results.append(data)
        bar.progress((i+1)/len(files))
    bar.empty()
    st.session_state.results = results

# --- DASHBOARD ---
if st.session_state.results:
    res = st.session_state.results
    
    st.title("📊 Talent Command Center")
    c1, c2, c3, c4 = st.columns(4)
    avg_score = sum(r['final_score'] for r in res) / len(res)
    best = max(res, key=lambda x: x['final_score'])
    
    c1.metric("Resumes", len(res))
    c2.metric("Avg Score", round(avg_score, 1))
    c3.metric("Top Talent", best['name'])
    c4.metric("Top Archetype", best['archetype'])
    st.divider()

    # TABS
    tabs = st.tabs(["🏆 Leaderboard", "🔬 DNA Lab", "🌌 3D Universe", "⚔️ Battle Arena", "🤖 AI Chat"])
    
    # --- TAB 1: LEADERBOARD ---
    with tabs[0]:
        df = pd.DataFrame(res)
        cols = ["name", "final_score", "archetype", "quant_count"]
        if jd: cols.insert(2, "match_score")
        st.dataframe(df[cols].sort_values("final_score", ascending=False).style.background_gradient(subset=["final_score"], cmap="Purples"), use_container_width=True)

    # --- TAB 2: DNA LAB ---
    with tabs[1]:
        sel = st.selectbox("Select Candidate:", [r['name'] for r in res])
        cand = next(r for r in res if r['name'] == sel)
        
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown(f"<div class='dna-card'><h2>{cand['archetype']}</h2><h3>{cand['focus']} Focus</h3><p>{cand['tone']}</p></div>", unsafe_allow_html=True)
            
            # Sunburst
            sb_data = [dict(id=cat, parent="", value=val) for cat, val in cand['raw_scores'].items() if val > 0]
            if sb_data:
                fig = px.sunburst(sb_data, names='id', parents='parent', values='value', color_discrete_sequence=px.colors.qualitative.Pastel)
                fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
                st.plotly_chart(fig, use_container_width=True)
                
        with c2:
            st.markdown("#### ☁️ Neural Keyword Cloud")
            wc = utils.generate_wordcloud(cand['full_text'])
            
            # FIX: Use explicit Figure/Axes for Matplotlib to prevent Threading Error
            fig, ax = plt.subplots(figsize=(10, 5), facecolor='#0E1117')
            ax.imshow(wc, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig)
            
            st.write("#### 📄 Visual Report")
            pdf = utils.generate_pdf(cand, cand['name'])
            st.download_button("📥 Download PDF", pdf, f"{cand['name']}.pdf", "application/pdf")

    # --- TAB 3: 3D UNIVERSE ---
    with tabs[2]:
        st.subheader("🌌 The 3D Talent Universe")
        df_3d = pd.DataFrame(res)
        fig_3d = px.scatter_3d(
            df_3d, x='final_score', y='quant_score', z='health_score',
            color='archetype', hover_name='name', size='final_score',
            color_discrete_sequence=px.colors.qualitative.Bold,
            title="Candidate Clusters (Rotate to Explore)"
        )
        fig_3d.update_layout(scene=dict(bgcolor='#0E1117'), paper_bgcolor='#0E1117', font=dict(color='white'))
        st.plotly_chart(fig_3d, use_container_width=True)
        
        if jd:
            st.divider()
            c_a, c_b = st.columns(2)
            with c_a:
                st.write("#### JD Keywords")
                jd_kw = pd.DataFrame(list(utils.get_top_keywords(jd).items()), columns=['Keyword', 'Count'])
                fig_bar1 = px.bar(jd_kw, x='Count', y='Keyword', orientation='h', color_discrete_sequence=['#00e5ff'])
                fig_bar1.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
                st.plotly_chart(fig_bar1, use_container_width=True)
            with c_b:
                st.write("#### Fleet Keywords")
                fleet_kw = pd.DataFrame(list(utils.get_top_keywords(" ".join([r['full_text'] for r in res])).items()), columns=['Keyword', 'Count'])
                fig_bar2 = px.bar(fleet_kw, x='Count', y='Keyword', orientation='h', color_discrete_sequence=['#76ff03'])
                fig_bar2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
                st.plotly_chart(fig_bar2, use_container_width=True)

    # --- TAB 4: BATTLE ARENA ---
    with tabs[3]:
        st.subheader("🥊 Head-to-Head Arena")
        if len(res) < 2: st.warning("Upload 2+ resumes.")
        else:
            b1, b2, b3 = st.columns([1, 0.2, 1])
            with b1: p1_n = st.selectbox("Fighter 1", [r['name'] for r in res], index=0)
            with b3: p2_n = st.selectbox("Fighter 2", [r['name'] for r in res], index=1)
            
            if st.button("🔥 FIGHT!", type="primary", use_container_width=True):
                p1 = next(r for r in res if r['name'] == p1_n)
                p2 = next(r for r in res if r['name'] == p2_n)
                
                if p1['final_score'] > p2['final_score']: w, l, wc, lc = p1, p2, b1, b3
                else: w, l, wc, lc = p2, p1, b3, b1
                
                with st.spinner("Calculating DNA match..."):
                    time.sleep(1.0)
                    st.balloons()
                
                with wc: st.markdown(f"<div class='winner-card'><h1>🏆 WINNER</h1><h3>{w['name']}</h3><h1>{w['final_score']}</h1><p>{w['archetype']}</p></div>", unsafe_allow_html=True)
                with b2: st.markdown("<div class='vs-badge'>VS</div>", unsafe_allow_html=True)
                with lc: st.markdown(f"<div class='loser-card'><h3>{l['name']}</h3><h1>{l['final_score']}</h1><p>{l['archetype']}</p></div>", unsafe_allow_html=True)
                
                st.divider()
                st.write("### ⚔️ Radar Stats")
                fig = go.Figure()
                cats = ['Overall', 'Health', 'Impact', 'Verbs']
                fig.add_trace(go.Scatterpolar(r=[p1['final_score'], p1['health_score'], min(100, p1['quant_score']), min(100, p1['verb_count']*5)], theta=cats, fill='toself', name=p1['name'], line_color='#00e5ff'))
                fig.add_trace(go.Scatterpolar(r=[p2['final_score'], p2['health_score'], min(100, p2['quant_score']), min(100, p2['verb_count']*5)], theta=cats, fill='toself', name=p2['name'], line_color='#ff007f'))
                fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100]), bgcolor='#0E1117'), paper_bgcolor='#0E1117', font=dict(color='white'))
                st.plotly_chart(fig, use_container_width=True)

    # --- TAB 5: AI CHAT ---
    with tabs[4]:
        st.subheader("🤖 Local AI Assistant (Ollama)")
        sel_ai = st.selectbox("Select Resume:", [r['name'] for r in res])
        cand_ai = next(r for r in res if r['name'] == sel_ai)
        
        prompt_type = st.radio("Ask AI:", ["📝 Summarize", "🚩 Find Red Flags", "💼 Career Advice"], horizontal=True)
        
        if st.button("✨ Generate Insight"):
            mapping = {"📝 Summarize": "summary", "🚩 Find Red Flags": "red_flags", "💼 Career Advice": "summary"}
            with st.spinner("Asking Llama 3..."):
                ans = utils.query_local_llm(cand_ai['full_text'], mapping[prompt_type])
                st.success(ans)