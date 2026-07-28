import os
import sys
import requests
import streamlit as st
 
API_URL = os.environ.get("RAG_API_URL", "http://localhost:8000")
 
st.set_page_config(page_title="Nimbus Docs RAG", layout="wide")
st.title("Nimbus Internal Docs Assistant")

with st.sidebar:
    st.header("Settings")
    st.caption(f"API: {API_URL}")
    show_raw_chunks = st.checkbox("Show retrieved chunks", value=True)
 
question = st.text_input("Ask a question about Nimbus's internal docs:")
 
if st.button("Ask") and question:
    with st.spinner("Retrieving + generating..."):
        try:
            resp = requests.post(f"{API_URL}/v1/ask", json={"question": question}, timeout=60)
            resp.raise_for_status()
            result = resp.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Could not reach the API: {e}")
            st.stop()
 
    if result["answered"]:
        st.subheader("Answer")
        st.write(result["answer"])
 
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Retrieval confidence", f"{result['confidence']['retrieval_confidence']:.2f}")
            st.metric("Citation coverage", f"{result['confidence']['citation_coverage']:.2f}")
        with col2:
            st.metric("Completeness", f"{result['confidence']['completeness']:.2f}")
            st.metric("Composite score", f"{result['confidence']['composite_score']:.2f}")
 
        if show_raw_chunks and result.get("sources"):
            st.subheader("Sources")
            for s in result["sources"]:
                st.markdown(f"**[{s['index']}] {s.get('title', 'Untitled')}**")
                st.caption(s["text_preview"])
    else:
        st.warning("The system couldn't confidently answer this question.")
        st.write(f"Reason: {result.get('reason')}")
        if result.get("possible_sources"):
            st.write("You might check these documents manually:")
            for src in result["possible_sources"]:
                st.write(f"- {src}")
 