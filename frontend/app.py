import streamlit as st
import pandas as pd
import plotly.express as px
from pyvis.network import Network
import streamlit.components.v1 as components
import requests

st.set_page_config(page_title="RippleGuard | GraphRAG", layout="wide", page_icon="🔗")

API_URL = "http://localhost:8000/query"

# PREMIUM CSS INJECTION
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Dark Cyberpunk Background */
    .stApp {
        background: radial-gradient(circle at top left, #0d1323, #000000);
        color: #e5e7eb;
    }
    
    /* Hero Section */
    .hero-title {
        font-size: 4rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #00ff87, #60efff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 1.2rem;
        color: #9ca3af;
        margin-bottom: 30px;
        font-weight: 300;
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.02);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
    }
    
    /* Output Box Styles */
    .output-box-g {
        border-left: 4px solid #00ff87;
        background: linear-gradient(90deg, rgba(0,255,135,0.05) 0%, rgba(0,0,0,0) 100%);
        padding: 20px;
        border-radius: 0 12px 12px 0;
        margin-top: 10px;
    }
    .output-box-r {
        border-left: 4px solid #ff4b4b;
        background: linear-gradient(90deg, rgba(255,75,75,0.05) 0%, rgba(0,0,0,0) 100%);
        padding: 20px;
        border-radius: 0 12px 12px 0;
        margin-top: 10px;
    }
    
    /* Glowing Buttons */
    .stButton>button {
        background: linear-gradient(45deg, #00ff87, #60efff) !important;
        color: #000 !important;
        font-weight: 800 !important;
        border: none !important;
        transition: all 0.3s ease !important;
        border-radius: 8px !important;
        box-shadow: 0 0 15px rgba(0, 255, 135, 0.3) !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: scale(1.02) !important;
        box-shadow: 0 0 25px rgba(0, 255, 135, 0.6) !important;
    }
    
    /* Tech Stack Badges */
    .badge-container { margin-bottom: 30px; }
    .badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 10px;
        letter-spacing: 0.5px;
    }
    .badge-tg { background: rgba(255, 153, 0, 0.1); color: #ff9900; border: 1px solid rgba(255, 153, 0, 0.4); }
    .badge-groq { background: rgba(245, 80, 54, 0.1); color: #f55036; border: 1px solid rgba(245, 80, 54, 0.4); }
    .badge-fast { background: rgba(0, 201, 147, 0.1); color: #00c993; border: 1px solid rgba(0, 201, 147, 0.4); }
</style>
""", unsafe_allow_html=True)

# HERO SECTION
st.markdown('<div class="hero-title">RippleGuard</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Next-Generation Supply Chain Intelligence Engine</div>', unsafe_allow_html=True)

st.markdown("""
<div class="badge-container">
    <span class="badge badge-tg">🐅 Powered by TigerGraph</span>
    <span class="badge badge-groq">⚡ Powered by Groq</span>
    <span class="badge badge-fast">🚀 FastAPI Backend</span>
</div>
""", unsafe_allow_html=True)


with st.sidebar:
    st.markdown("### 📈 Financial Telemetry")
    if 'total_saved' not in st.session_state:
        st.session_state['total_saved'] = 0.0
    
    st.metric("Cumulative Infrastructure Savings", f"${st.session_state['total_saved']:.2f}")
    st.markdown("*(Based on token reduction vs Vector RAG)*")
    
    st.markdown("---")
    st.markdown("### 🚨 ESG Simulated News Feed")
    st.warning("10:45 AM - Labor strike reported at Supplier T1 (Shanghai).")
    if st.button("Investigate T1 Strike"):
        st.session_state['auto_query'] = "Which products are affected by EVT-0?"
        
    st.error("14:20 PM - New ESG Regulation REG-2 active in EU.")
    if st.button("Trace REG-2 Exposure"):
        st.session_state['auto_query'] = "Which products are linked to ESG violation REG-2?"


# MAIN INTERFACE TABS
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Intelligence Console", "⚠️ Global Shock Simulator", "📊 Enterprise ROI & Metrics", "🧪 Cognee Memory (Experimental)"])

demo_queries = [
    "Which products are affected by EVT-0?",
    "Which products are linked to ESG violation REG-2?",
    "Show multi-tier suppliers impacting PROD-10"
]

with tab1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Deep-Tier Supply Chain Querying")
    
    if 'auto_query' in st.session_state:
        query = st.text_input("Enter natural language query (evaluates across LLM, RAG, and GraphRAG):", value=st.session_state['auto_query'])
    else:
        query = st.text_input("Enter natural language query (evaluates across LLM, RAG, and GraphRAG):", value=demo_queries[0])
        
    if st.button("Execute Query & Compare", use_container_width=True):
        if not query:
            st.warning("Please enter a query.")
        else:
            with st.spinner("Compiling query and traversing graph..."):
                try:
                    response = requests.post(API_URL, json={
                        "query": query,
                        "method": "all"
                    })
                    response.raise_for_status()
                    data = response.json()
                    
                    st.markdown("<br>", unsafe_allow_html=True)
                    cols = st.columns(3)
                    
                    # 1. LLM Only
                    with cols[0]:
                        st.markdown("### ⚪ LLM Only (Baseline)")
                        res_llm = data.get("llm", {})
                        if "error" in res_llm:
                            st.error(f"Error: {res_llm['error']}")
                        else:
                            st.markdown(f"""
                            <div class="output-box-r" style="border-left-color: #9ca3af; background: linear-gradient(90deg, rgba(156,163,175,0.05) 0%, rgba(0,0,0,0) 100%);">
                                <h4 style="margin-top:0; color:#9ca3af;">AI Guesswork</h4>
                                <p style="font-size:1.1rem;">{res_llm.get('answer', 'N/A')}</p>
                                <div style="margin-top: 15px; font-size: 0.85rem; color: #8b949e;">
                                    ⏱️ <b>{res_llm.get('latency_ms', 0)} ms</b> roundtrip &nbsp;|&nbsp; 
                                    📦 <b>0</b> context tokens
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.session_state['last_llm_res'] = res_llm

                    # 2. Traditional RAG
                    with cols[1]:
                        st.markdown("### 🟠 Traditional RAG")
                        res_r = data.get("rag", {})
                        if "error" in res_r:
                            st.error(f"Error: {res_r['error']}")
                        else:
                            st.markdown(f"""
                            <div class="output-box-r" style="border-left-color: #ff9900; background: linear-gradient(90deg, rgba(255,153,0,0.05) 0%, rgba(0,0,0,0) 100%);">
                                <h4 style="margin-top:0; color:#ff9900;">Vector Retrieval Answer</h4>
                                <p style="font-size:1.1rem;">{res_r.get('answer', 'N/A')}</p>
                                <div style="margin-top: 15px; font-size: 0.85rem; color: #8b949e;">
                                    ⏱️ <b>{res_r.get('latency_ms', 0)} ms</b> roundtrip &nbsp;|&nbsp; 
                                    📦 <b>{res_r.get('context_tokens', 0)}</b> context tokens
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            with st.expander("🔍 View FAISS Chunks"):
                                st.code(res_r.get("context", "N/A"))
                            st.session_state['last_r_res'] = res_r

                    # 3. GraphRAG
                    with cols[2]:
                        st.markdown("### 🟢 GraphRAG (TigerGraph)")
                        res_g = data.get("graphrag", {})
                        if "error" in res_g:
                            st.error(f"Error: {res_g['error']}")
                        else:
                            st.markdown(f"""
                            <div class="output-box-g">
                                <h4 style="margin-top:0; color:#00ff87;">Graph-Native Synthesis</h4>
                                <p style="font-size:1.1rem;">{res_g.get('answer', 'N/A')}</p>
                                <div style="margin-top: 15px; font-size: 0.85rem; color: #8b949e;">
                                    ⏱️ <b>{res_g.get('latency_ms', 0)} ms</b> roundtrip &nbsp;|&nbsp; 
                                    📦 <b>{res_g.get('context_tokens', 0)}</b> context tokens
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            with st.expander("🔍 View GSQL Context"):
                                st.code(res_g.get("context", "N/A"), language="json")
                            st.session_state['last_g_res'] = res_g
                    
                    if "error" not in res_g and "error" not in res_r:
                        saved = ((res_r.get('context_tokens', 0) - res_g.get('context_tokens', 0)) / 1_000_000) * 0.60 * 1000000
                        if saved > 0:
                            st.session_state['total_saved'] += saved
                                
                except Exception as e:
                    st.error(f"Failed to connect to AI Engine: {e}")
    st.markdown('</div>', unsafe_allow_html=True)


with tab2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Global Shock Simulator")
    st.markdown("Simulate a node failure (e.g., port closure, bankruptcy, climate event) to calculate the exact downstream Blast Radius using GraphRAG.")
    
    target_node = st.selectbox("Select Node to Discard/Kill:", ["Supplier T1 (Shanghai)", "Facility X", "Supplier T2-A"])
    
    if st.button("Trigger Disruption Protocol", use_container_width=True):
        with st.spinner("Calculating Blast Radius..."):
            try:
                res_shock = requests.post("http://localhost:8000/simulate_shock", json={"node_id": target_node}).json()
                res_mitigate = requests.post("http://localhost:8000/mitigate", json={"node_id": target_node}).json()
                
                # Render PyVis
                net = Network(height='400px', width='100%', bgcolor='#0b0f19', font_color='white', directed=True)
                for n in res_shock.get("nodes", []):
                    net.add_node(n["id"], label=n["label"], color=n["color"], size=30 if n["group"]=="killed" else 20)
                for e in res_shock.get("edges", []):
                    net.add_edge(e["from"], e["to"], title=e["label"], color="#e5e7eb")
                    
                net.set_options('{"physics": {"forceAtlas2Based": {"gravitationalConstant": -50, "springLength": 100}}}')
                net.save_graph("blast.html")
                with open("blast.html", "r", encoding="utf-8") as f:
                    components.html(f.read(), height=450)
                    
                # Render Metrics
                st.subheader("Multi-Agent Recovery Protocol")
                colA, colB, colC = st.columns(3)
                colA.metric("Affected SKUs", res_shock.get("metrics", {}).get("sku_count", 0))
                colB.metric("Revenue at Risk", f"${res_shock.get('metrics', {}).get('revenue_at_risk', 0):,}")
                colC.metric("Choke Point", res_shock.get("metrics", {}).get("choke_point", "N/A"))
                
                st.markdown("### 🛡️ Mitigation Plan")
                m_col1, m_col2 = st.columns(2)
                with m_col1:
                    st.error(f"**Broken Path:**\n{res_mitigate.get('broken_path', '')}")
                with m_col2:
                    st.success(f"**Proposed Path:**\n{res_mitigate.get('proposed_path', '')}")
                st.info(f"**Risk Score:** {res_mitigate.get('risk_score', '')} | **Cost Delta:** {res_mitigate.get('cost_delta', '')}")
                
            except Exception as e:
                st.error(f"Simulation failed: {e}")
    st.markdown('</div>', unsafe_allow_html=True)


with tab3:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Executive Dashboard: GraphRAG ROI")
    st.markdown("Real-time telemetry comparing LLM Baseline, Traditional RAG, and GraphRAG.")
    
    if 'last_g_res' in st.session_state and 'last_r_res' in st.session_state and 'last_llm_res' in st.session_state:
        g_res = st.session_state['last_g_res']
        r_res = st.session_state['last_r_res']
        llm_res = st.session_state['last_llm_res']
        
        g_lat, r_lat, llm_lat = g_res.get('latency_ms', 0), r_res.get('latency_ms', 0), llm_res.get('latency_ms', 0)
        g_tok, r_tok, llm_tok = g_res.get('context_tokens', 0), r_res.get('context_tokens', 0), 0
        
        # Custom KPI Cards
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("GraphRAG Speed", f"{g_lat} ms", f"{r_lat - g_lat:.1f} ms adv. vs RAG" if g_lat <= r_lat else "Slower", delta_color="inverse")
        c2.metric("Legacy RAG Speed", f"{r_lat} ms")
        
        reduction = ((r_tok - g_tok) / max(1, r_tok)) * 100
        c3.metric("Token Efficiency", f"{g_tok} tokens", f"{reduction:.1f}% less noise", delta_color="normal")
        
        savings = ((r_tok - g_tok) / 1000000) * 0.60
        c4.metric("Cost Savings (1M Queries)", f"${savings * 1000000:,.0f}", "Pure ROI")
        
        st.divider()
        
        # Charts
        fig_col1, fig_col2 = st.columns(2)
        with fig_col1:
            df_lat = pd.DataFrame({"Engine": ["LLM Baseline", "Traditional RAG", "GraphRAG"], "Milliseconds": [llm_lat, r_lat, g_lat]})
            fig_lat = px.bar(df_lat, x="Engine", y="Milliseconds", color="Engine", 
                             title="⚡ Inference Latency (ms)",
                             color_discrete_map={"GraphRAG": "#00ff87", "Traditional RAG": "#ff9900", "LLM Baseline": "#9ca3af"},
                             text_auto=True, template="plotly_dark")
            st.plotly_chart(fig_lat, use_container_width=True)
            
        with fig_col2:
            df_tok = pd.DataFrame({"Engine": ["LLM Baseline", "Traditional RAG", "GraphRAG"], "Tokens": [0, r_tok, g_tok]})
            fig_tok = px.bar(df_tok, x="Engine", y="Tokens", color="Engine",
                             title="🧠 Context Payload (Tokens)",
                             color_discrete_map={"GraphRAG": "#00ff87", "Traditional RAG": "#ff9900", "LLM Baseline": "#9ca3af"},
                             text_auto=True, template="plotly_dark")
            st.plotly_chart(fig_tok, use_container_width=True)
    else:
        st.info("💡 Run a query in the Intelligence Console to unlock real-time ROI metrics.")
    st.markdown('</div>', unsafe_allow_html=True)


with tab4:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("🧪 Cognee Memory (Experimental)")
    st.markdown("Exploring Cognitive Memory graphs for unstructured supply chain knowledge.")
    
    c_query = st.text_input("Test Cognee Memory independently:", value="How is Facility X connected to Product Y?")
    if st.button("Run Cognee Query"):
        with st.spinner("Searching cognitive memory..."):
            try:
                res_c = requests.post(API_URL, json={"query": c_query, "method": "cognee"}).json()
                data_c = res_c.get("cognee", {})
                if "error" in data_c:
                    st.error(data_c["error"])
                else:
                    st.info(f"**Cognee Answer:**\n\n{data_c.get('answer', '')}")
                    st.code(data_c.get("context", ""), language="text")
            except Exception as e:
                st.error(f"Cognee error: {e}")
    st.markdown('</div>', unsafe_allow_html=True)
