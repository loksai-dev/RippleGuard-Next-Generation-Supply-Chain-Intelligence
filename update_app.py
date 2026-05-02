import re

with open("c:/Users/itslo/OneDrive/Desktop/RippleGaurd/frontend/app.py", "r", encoding="utf-8") as f:
    content = f.read()

# Add sidebar
sidebar_code = """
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

"""

# Insert sidebar before MAIN INTERFACE TABS
content = content.replace("# MAIN INTERFACE TABS", sidebar_code + "\n# MAIN INTERFACE TABS")

# Change tabs
content = content.replace(
    'tab1, tab3 = st.tabs(["🔍 Intelligence Console", "📊 Enterprise ROI & Metrics"])',
    'tab1, tab2, tab3 = st.tabs(["🔍 Intelligence Console", "⚠️ Global Shock Simulator & Mitigation", "📊 Enterprise ROI & Metrics"])'
)

# Replace query input
old_input = 'query = st.text_input("Enter natural language query (evaluates across TigerGraph, Cognee, and Traditional RAG):", value=demo_queries[0])'
new_input = '''if 'auto_query' in st.session_state:
        query = st.text_input("Enter natural language query (evaluates across TigerGraph, Cognee, and Traditional RAG):", value=st.session_state['auto_query'])
    else:
        query = st.text_input("Enter natural language query (evaluates across TigerGraph, Cognee, and Traditional RAG):", value=demo_queries[0])'''
content = content.replace(old_input, new_input)

# Add logic to update total_saved
savings_logic = """
                    st.session_state['last_l_res'] = res_l
                    
                    if "error" not in res_g and "error" not in res_r:
                        # 1M queries scale to show impact
                        saved = ((res_r.get('context_tokens', 0) - res_g.get('context_tokens', 0)) / 1_000_000) * 0.60 * 1000000
                        if saved > 0:
                            st.session_state['total_saved'] += saved
"""
content = content.replace("st.session_state['last_l_res'] = res_l", savings_logic)

# Replace Tab 2
tab2_code = """
with tab2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Global Shock Simulator")
    st.markdown("Simulate a node failure (e.g., port closure, bankruptcy, climate event) to calculate the exact downstream Blast Radius using GraphRAG.")
    
    target_node = st.selectbox("Select Node to Discard/Kill:", ["Supplier T1 (Shanghai)", "Facility X", "Supplier T2-A"])
    
    if st.button("Trigger Disruption Protocol", use_container_width=True):
        with st.spinner("Calculating Blast Radius..."):
            try:
                import requests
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
                    
                # Render Mitigation
                st.subheader("Multi-Agent Recovery Protocol")
                colA, colB, colC = st.columns(3)
                colA.metric("Affected SKUs", res_shock.get("metrics", {}).get("sku_count", 0))
                colB.metric("Revenue at Risk", f"${res_shock.get('metrics', {}).get('revenue_at_risk', 0):,}")
                colC.metric("Choke Point", res_shock.get("metrics", {}).get("choke_point", "N/A"))
                
                st.markdown("### 🛡️ Mitigation Plan")
                m_col1, m_col2 = st.columns(2)
                with m_col1:
                    st.error(f"**Broken Path:**\\n{res_mitigate.get('broken_path', '')}")
                with m_col2:
                    st.success(f"**Proposed Path:**\\n{res_mitigate.get('proposed_path', '')}")
                st.info(f"**Risk Score:** {res_mitigate.get('risk_score', '')} | **Cost Delta:** {res_mitigate.get('cost_delta', '')}")
                
            except Exception as e:
                st.error(f"Simulation failed: {e}")
    st.markdown('</div>', unsafe_allow_html=True)
"""
content = content.replace("# Tab 2 (Graph Explorer) was removed per user request", tab2_code)

with open("c:/Users/itslo/OneDrive/Desktop/RippleGaurd/frontend/app.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Updated app.py successfully!")
