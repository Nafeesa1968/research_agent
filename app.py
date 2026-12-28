import streamlit as st

from agent import DEPTHS, run_research

st.set_page_config(page_title="Research Desk", page_icon="🔎", layout="centered")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600&display=swap');
h1, h2, h3 {font-family: 'Newsreader', Georgia, serif !important;}
.hero h1 {font-size: clamp(2.2rem, 7vw, 3.6rem); line-height: 1.25; margin: 0;}
.hero span {background: linear-gradient(transparent 62%, #FFE45C 62%);
            -webkit-box-decoration-break: clone; box-decoration-break: clone;}
.hero p {font-size: 1.1rem; opacity: .75; margin: .6rem 0 1.4rem;}
</style>
<div class="hero"><h1><span>What should we research?</span></h1>
<p>Type a topic. The agent searches the web and writes you a report with sources.</p></div>
""", unsafe_allow_html=True)


def saved_key() -> str:
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return ""


with st.sidebar:
    st.header("Settings")
    own_key = st.text_input("Your Gemini API key (optional)", type="password",
                            help="Get a free key at aistudio.google.com. "
                                 "Using your own avoids the shared limit.")
    st.caption("Your key is used for your session only. Reports can contain "
               "mistakes, so check the sources.")

with st.form("research"):
    topic = st.text_area("Research topic", max_chars=300,
                         placeholder="Example: How is solar power changing farming in Pakistan?")
    depth = st.radio("Report length", list(DEPTHS), index=1, horizontal=True)
    go = st.form_submit_button("Write report", type="primary", use_container_width=True)

if go:
    key = own_key.strip() or saved_key()
    if not topic.strip():
        st.warning("Enter a topic first.")
    elif not key:
        st.error("No API key found. Paste your Gemini key in the sidebar.")
    else:
        with st.status("Starting research...", expanded=True) as status:
            def show(message):
                status.update(label=message)
                st.write(message)
            try:
                st.session_state.result = run_research(topic.strip(), depth, key, show)
                status.update(label="Report ready", state="complete", expanded=False)
            except Exception as error:
                status.update(label="Research stopped", state="error")
                text = str(error)
                if "api key" in text.lower() or "api_key" in text.lower():
                    st.error("Google rejected the API key. Copy it again from AI Studio.")
                else:
                    st.error(f"Something went wrong: {text[:300]}")

if "result" in st.session_state:
    report, sources, model = st.session_state.result
    report_tab, source_tab = st.tabs(["Report", f"Pages found ({len(sources)})"])
    with report_tab:
        st.caption(f"Written by {model}")
        with st.container(border=True):
            st.markdown(report)
        st.download_button("Download report", report, "research_report.md",
                           "text/markdown", use_container_width=True)
    with source_tab:
        for url, title in sources.items():
            st.link_button(title[:90], url, use_container_width=True)
