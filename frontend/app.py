"""
Streamlit Frontend for PDF Summarizer
Modern and intuitive interface
"""

import streamlit as st
import requests
import os
from typing import Optional

# Page configuration
st.set_page_config(
    page_title="PDF Summarizer AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for a modern look
st.markdown("""
    <style>
    /* Global style */
    .main {
        padding-top: 1rem;
        background-color: #f8f9fa;
    }
    
    /* Main title with gradient */
    h1 {
        background: -webkit-linear-gradient(45deg, #1e3c72, #2a5298);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
        font-size: 3rem !important;
        margin-bottom: 0 !important;
    }
    
    /* Descriptive subtitle */
    .subtitle {
        color: #6c757d;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        font-weight: 400;
    }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background-color: white;
        border: 1px solid #e9ecef;
        border-radius: 0.5rem;
        padding: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
    }
    
    /* Summary container */
    .summary-box {
        background-color: white;
        border-left: 4px solid #1e3c72;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        font-size: 1.1rem;
        line-height: 1.6;
        color: #212529;
        margin-top: 1rem;
    }
    
    /* Hide empty label for a cleaner interface */
    .stUpload > div > div > div {
        border-color: #1e3c72 !important;
        border-radius: 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Header (Hero section)
st.title("✨ PDF Summarizer AI")
st.markdown('<p class="subtitle">Powered by AI to extract the essence of your documents in seconds.</p>', unsafe_allow_html=True)

# Automatic method determination
def choose_method_for_size(file_size_bytes: Optional[int]) -> tuple[str, str]:
    if not file_size_bytes:
        return "map_reduce", "Ready for analysis"
    size_mb = file_size_bytes / (1024 * 1024)
    if size_mb <= 2:
        return "stuff", f"Small file ({size_mb:.1f} MB) - Fast"
    if size_mb <= 8:
        return "refine", f"Medium file ({size_mb:.1f} MB) - Balanced"
    return "map_reduce", f"Large PDF ({size_mb:.1f} MB) - Chunk processing"

# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    api_url = st.text_input(
        "API Server",
        value=os.getenv("API_URL", "http://localhost:8000"),
        help="The Backend API URL"
    )
    
    st.divider()
    
    with st.expander("🛠️ Advanced Options"):
        use_custom_prompt = st.checkbox("Customize the prompt", value=False)
        custom_prompt = None
        if use_custom_prompt:
            custom_prompt = st.text_area(
                "Prompt",
                value="Provide a concise and structured summary of the following text:",
                height=120
            )

# Main content
main_col, side_col = st.columns([2, 1], gap="large")

with side_col:
    st.markdown("### 📤 Upload PDF")
    uploaded_file = st.file_uploader(
        "Drag and drop your file here",
        type="pdf",
        label_visibility="collapsed"
    )
    
    method, method_reason = choose_method_for_size(
        uploaded_file.size if uploaded_file is not None else None
    )
    
    if uploaded_file:
        st.success(f"File loaded: **{uploaded_file.name}**")
        st.info(f"**Method:** {method.capitalize()}\n\n_{method_reason}_")
    
    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.markdown("- **Stuff**: Ideal for small PDFs with a few pages.\n- **Refine**: Best for medium-sized documents.\n- **Map-Reduce**: Designed for long reports and books.")

with main_col:
    st.markdown("### 📝 Document Summary")
    
    if uploaded_file is None:
        st.info("👈 Please first upload a PDF file from the right panel to get started.")
    else:
        # Prominent action button
        if st.button("🚀 Start Summarization", type="primary", use_container_width=True):
            
            # Use st.status for a modern progress indication
            with st.status("Processing document...", expanded=True) as status:
                st.write("Connecting to API...")
                
                try:
                    files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                    request_data = {
                        "method": method,
                        "custom_prompts": {"custom_prompt": custom_prompt} if custom_prompt else None
                    }
                    
                    st.write("Analyzing with Artificial Intelligence...")
                    response = requests.post(
                        f"{api_url}/summarize",
                        files=files,
                        json=request_data,
                        timeout=300
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        status.update(label="Summarization completed successfully!", state="complete", expanded=False)
                        
                        # Display metrics as columns
                        st.markdown("<br>", unsafe_allow_html=True)
                        m1, m2, m3 = st.columns(3)
                        m1.metric("Method", result["method"].capitalize())
                        m2.metric("Pages analyzed", result.get("pages_processed", "N/A"))
                        m3.metric("Characters (Summary)", len(result["summary"]))
                        
                        # Stylized summary display
                        st.markdown(f'<div class="summary-box">{result["summary"]}</div>', unsafe_allow_html=True)
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        b1, b2 = st.columns(2)
                        with b1:
                            st.download_button(
                                label="⬇️ Download (Text)",
                                data=result["summary"],
                                file_name=f"{uploaded_file.name.replace('.pdf', '')}_summary.txt",
                                mime="text/plain",
                                use_container_width=True
                            )
                        with b2:
                            st.download_button(
                                label="⬇️ Download (Markdown)",
                                data=f"# Summary of {uploaded_file.name}\n\n{result['summary']}",
                                file_name=f"{uploaded_file.name.replace('.pdf', '')}_summary.md",
                                mime="text/markdown",
                                use_container_width=True
                            )
                            
                    else:
                        status.update(label="Generation error", state="error", expanded=True)
                        st.error(f"Details : {response.status_code} - {response.text}")
                
                except requests.exceptions.ConnectionError:
                    status.update(label="Connection failure", state="error", expanded=True)
                    st.error(f"Unable to connect to the API at {api_url}.")
                except requests.exceptions.Timeout:
                    status.update(label="Timeout exceeded", state="error", expanded=True)
                    st.error("The processing took too long.")
                except Exception as e:
                    status.update(label="Unexpected error", state="error", expanded=True)
                    st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #6c757d; font-size: 0.9rem;'>Built with Streamlit • PDF Summarizer AI</div>", unsafe_allow_html=True)

