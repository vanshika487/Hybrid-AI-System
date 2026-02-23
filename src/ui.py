import streamlit as st
import os
import sys
import json
from typing import List, Dict
import time

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

# ============================================
# CUSTOM CSS - Colorful & Interactive Design
# ============================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=Fredoka:wght@400;500;600;700&display=swap');
    
    /* Main App Styling */
    .stApp {
        background: linear-gradient(135deg, #e0f7fa 0%, #b2ebf2 50%, #ffffff 100%);
        background-attachment: fixed;
    }
    
    /* Glassmorphism Card Effect */
    .glass-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 25px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 25impl5, 255, 0.3);
        margin-bottom: 20px;
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15);
    }
    
    /* Enhanced Title Styling with Multiple Animations */
    h1 {
        font-family: 'Fredoka', sans-serif;
        background: linear-gradient(90deg, #ff6b6b, #feca57, #48dbfb, #ff9ff3, #ff6b6b);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3.5rem !important;
        font-weight: 700 !important;
        text-align: center;
        margin-bottom: 20px !important;
        animation: shimmer 4s infinite linear, float 3s ease-in-out infinite;
        background-size: 300% auto;
        text-shadow: 0 0 30px rgba(255, 107, 107, 0.3);
        position: relative;
    }
    
    h1::after {
        content: '🎓';
        position: absolute;
        right: -50px;
        top: 0;
        animation: bounce 2s ease-in-out infinite;
        -webkit-text-fill-color: initial;
    }
    
    h1::before {
        content: '✨';
        position: absolute;
        left: -50px;
        top: 0;
        animation: bounce 2s ease-in-out infinite 0.5s;
        -webkit-text-fill-color: initial;
    }
    
    @keyframes shimmer {
        0% { background-position: 0% center; }
        100% { background-position: 300% center; }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-15px); }
    }
    
    /* Animated Subtitle */
    .animated-subtitle {
        font-family: 'Poppins', sans-serif;
        font-size: 1.3rem;
        font-weight: 500;
        text-align: center;
        color: #1a1a2e;
        background: linear-gradient(135deg, #feca57, #ff9f43);
        padding: 15px 30px;
        border-radius: 50px;
        display: inline-block;
        margin: 0 auto 30px;
        animation: pulse-glow 2s ease-in-out infinite;
        box-shadow: 0 4px 15px rgba(254, 202, 87, 0.4);
    }
    
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(255, 107, 107, 0.3); }
        50% { box-shadow: 0 0 40px rgba(254, 202, 87, 0.5); }
    }
    
    /* Subtitle Styling */
    .subtitle {
        font-family: 'Poppins', sans-serif;
        font-size: 1.2rem;
        color: #636e72;
        text-align: center;
        margin-bottom: 30px;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: rgba(255, 255, 255, 0.3);
        padding: 10px;
        border-radius: 15px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 12px;
        padding: 10px 20px;
        font-family: 'Poppins', sans-serif;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #ff6b6b, #feca57) !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
    }
    
    /* Button Styling */
    .stButton > button {
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        border-radius: 12px;
        padding: 12px 24px;
        transition: all 0.3s ease;
        border: none;
    }
    
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #ff6b6b, #feca57);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.3);
    }
    
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(255, 107, 107, 0.5);
        background: linear-gradient(135deg, #ff5252, #ffb830);
    }
    
    .stButton > button[kind="secondary"] {
        background: linear-gradient(135deg, #48dbfb, #0abde3);
        color: white;
        box-shadow: 0 4px 15px rgba(72, 219, 251, 0.3);
    }
    
    .stButton > button[kind="secondary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(72, 219, 251, 0.5);
    }
    
    /* Select Box Styling */
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        border: 2px solid transparent;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
    }
    
    .stSelectbox > div > div:focus-within {
        border-color: #feca57;
        box-shadow: 0 0 0 3px rgba(254, 202, 87, 0.2);
    }
    
    /* Multiselect Styling */
    .stMultiSelect > div > div {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
    }
    
    /* Slider Styling */
    .stSlider [data-baseweb="slider"] {
        background: rgba(255, 255, 255, 0.5);
        border-radius: 10px;
    }
    
    /* Checkbox Styling */
    .stCheckbox > label > div:first-child {
        border-radius: 8px;
    }
    
    /* Expander Styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 12px;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.95);
    }
    
    /* Text Input & Text Area */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 12px;
        border: 2px solid transparent;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #48dbfb;
        box-shadow: 0 0 0 3px rgba(72, 219, 251, 0.2);
    }
    
    /* Question Card Styling */
    .question-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 25px;
        margin: 15px 0;
        color: white;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
        animation: fadeIn 0.5s ease;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .question-card h3 {
        font-family: 'Fredoka', sans-serif;
        color: #feca57;
        margin-bottom: 15px;
    }
    
    .question-card p {
        font-family: 'Poppins', sans-serif;
        font-size: 1.1rem;
        line-height: 1.6;
    }
    
    /* Answer Card */
    .answer-card {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        border-radius: 20px;
        padding: 20px;
        margin: 15px 0;
        color: white;
        box-shadow: 0 10px 30px rgba(17, 153, 142, 0.3);
        animation: slideIn 0.5s ease;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    /* Options Card */
    .options-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        border-left: 5px solid #48dbfb;
    }
    
    /* Info Box Styling */
    .info-box {
        background: linear-gradient(135deg, #48dbfb, #0abde3);
        border-radius: 15px;
        padding: 20px;
        color: white;
        margin: 15px 0;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }
    
    /* Success Box */
    .success-box {
        background: linear-gradient(135deg, #11998e, #38ef7d);
        border-radius: 15px;
        padding: 20px;
        color: white;
        animation: bounce 0.5s ease;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    /* Error Box */
    .error-box {
        background: linear-gradient(135deg, #eb3349, #f45c43);
        border-radius: 15px;
        padding: 20px;
        color: white;
    }
    
    /* Feature List Styling */
    .feature-list {
        font-family: 'Poppins', sans-serif;
    }
    
    .feature-item {
        display: flex;
        align-items: center;
        padding: 10px;
        margin: 5px 0;
        background: rgba(255, 255, 255, 0.5);
        border-radius: 10px;
        transition: all 0.3s ease;
    }
    
    .feature-item:hover {
        background: rgba(255, 255, 255, 0.8);
        transform: translateX(5px);
    }
    
    .feature-icon {
        font-size: 1.5rem;
        margin-right: 10px;
    }
    
    /* Section Headers */
    .section-header {
        font-family: 'Fredoka', sans-serif;
        font-size: 1.5rem;
        color: #2d3436;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
    }
    
    .section-header::before {
        content: '';
        display: inline-block;
        width: 5px;
        height: 30px;
        background: linear-gradient(135deg, #ff6b6b, #feca57);
        border-radius: 3px;
        margin-right: 15px;
    }
    
    /* Image Gallery */
    .image-gallery {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 15px;
        padding: 15px;
    }
    
    .gallery-item {
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
    }
    
    .gallery-item:hover {
        transform: scale(1.05);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    }
    
    /* Status Indicators */
    .status-complete {
        color: #11998e;
        font-weight: 600;
    }
    
    .status-running {
        color: #feca57;
        font-weight: 600;
    }
    
    .status-error {
        color: #eb3349;
        font-weight: 600;
    }
    
    /* Loading Animation */
    .loading-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 50px;
    }
    
    .loading-spinner {
        width: 50px;
        height: 50px;
        border: 5px solid #f3f3f3;
        border-top: 5px solid #ff6b6b;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Badge Styling */
    .badge {
        display: inline-block;
        padding: 5px 15px;
        border-radius: 20px;
        font-family: 'Poppins', sans-serif;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 5px;
    }
    
    /* Difficulty Badges */
    .badge-easy {
        background: linear-gradient(135deg, #11998e, #38ef7d);
        color: white;
    }
    
    .badge-medium {
        background: linear-gradient(135deg, #feca57, #ff9f43);
        color: white;
    }
    
    .badge-hard {
        background: linear-gradient(135deg, #eb3349, #f45c43);
        color: white;
    }
    
    /* Topic Badges */
    .badge-history {
        background: linear-gradient(135deg, #8e44ad, #9b59b6);
        color: white;
    }
    
    .badge-geography {
        background: linear-gradient(135deg, #2980b9, #3498db);
        color: white;
    }
    
    .badge-colonial {
        background: linear-gradient(135deg, #c0392b, #e74c3c);
        color: white;
    }
    
    .badge-independence {
        background: linear-gradient(135deg, #27ae60, #2ecc71);
        color: white;
    }
    
    .badge-natural-resources {
        background: linear-gradient(135deg, #16a085, #1abc9c);
        color: white;
    }
    
    .badge-climate {
        background: linear-gradient(135deg, #00b4db, #0083b0);
        color: white;
    }
    
    .badge-population {
        background: linear-gradient(135deg, #f39c12, #f1c40f);
        color: white;
    }
    
    .badge-economy {
        background: linear-gradient(135deg, #d35400, #e67e22);
        color: white;
    }
    
    .badge-tourism {
        background: linear-gradient(135deg, #e91e63, #ff4081);
        color: white;
    }
    
    .badge-environment {
        background: linear-gradient(135deg, #4caf50, #8bc34a);
        color: white;
    }
    
    /* Question Type Badges */
    .badge-mcq {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
    }
    
    .badge-recall {
        background: linear-gradient(135deg, #11998e, #38ef7d);
        color: white;
    }
    
    .badge-comprehension {
        background: linear-gradient(135deg, #4facfe, #00f2fe);
        color: white;
    }
    
    .badge-application {
        background: linear-gradient(135deg, #fa709a, #fee140);
        color: white;
    }
    
    .badge-fill-blanks {
        background: linear-gradient(135deg, #a18cd1, #fbc2eb);
        color: white;
    }
    
    .badge-true-false {
        background: linear-gradient(135deg, #f093fb, #f5576c);
        color: white;
    }
    
    .badge-matching {
        background: linear-gradient(135deg, #4facfe, #00f2fe);
        color: white;
    }
    
    .badge-ordering {
        background: linear-gradient(135deg, #43e97b, #38f9d7);
        color: white;
    }
    
    .badge-image-labeling {
        background: linear-gradient(135deg, #fa709a, #fee140);
        color: white;
    }
    
    .badge-visual-reasoning {
        background: linear-gradient(135deg, #a8edea, #fed6e3);
        color: #333;
    }
    
    /* Status Badges */
    .badge-new {
        background: linear-gradient(135deg, #ff6b6b, #feca57);
        color: white;
        animation: pulse-glow 2s ease-in-out infinite;
    }
    
    .badge-popular {
        background: linear-gradient(135deg, #ffd700, #ffed4e);
        color: #333;
    }
    
    .badge-featured {
        background: linear-gradient(135deg, #e91e63, #ff9a8b);
        color: white;
    }
    
    .badge-trending {
        background: linear-gradient(135deg, #00d2ff, #3a7bd5);
        color: white;
    }
    
    /* Special Badges */
    .badge-rag {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border: 2px solid #feca57;
    }
    
    .badge-ai {
        background: linear-gradient(135deg, #ff9a9e, #fecfef);
        color: #333;
    }
    
    .badge-fallback {
        background: linear-gradient(135deg, #bdc3c7, #2c3e50);
        color: white;
    }
    
    .badge-image {
        background: linear-gradient(135deg, #ffecd2, #fcb69f);
        color: #333;
    }
    
    .badge-no-image {
        background: linear-gradient(135deg, #d3cce3, #e9e4f0);
        color: #666;
    }
    
    /* Icon Badges */
    .badge-icon {
        display: inline-flex;
        align-items: center;
        gap: 5px;
    }
    
    /* Download Button Enhancement */
    .download-btn {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border-radius: 12px;
        padding: 10px 20px;
        font-family: 'Poppins', sans-serif;
        transition: all 0.3s ease;
    }
    
    .download-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }
    
    /* Divider */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, #ff6b6b, #feca57, #48dbfb, #ff9ff3);
        margin: 30px 0;
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #ff6b6b, #feca57);
        border-radius: 10px;
    }
    
    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 20px;
        color: white;
        text-align: center;
        margin: 10px;
    }
    
    .metric-value {
        font-family: 'Fredoka', sans-serif;
        font-size: 2rem;
        font-weight: 700;
    }
    
    .metric-label {
        font-family: 'Poppins', sans-serif;
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.95);
    }
    
    /* Column Layout Enhancement */
    .css-1r6slb0 {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 15px;
        padding: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'single_question_result' not in st.session_state:
    st.session_state.single_question_result = None
if 'single_question_images' not in st.session_state:
    st.session_state.single_question_images = []
if 'batch_result' not in st.session_state:
    st.session_state.batch_result = None
if 'batch_filename' not in st.session_state:
    st.session_state.batch_filename = None
if 'evaluation_result' not in st.session_state:
    st.session_state.evaluation_result = None
if 'evaluation_feedback' not in st.session_state:
    st.session_state.evaluation_feedback = None
if 'system_status' not in st.session_state:
    st.session_state.system_status = None
if 'loading' not in st.session_state:
    st.session_state.loading = False

# Global variables for components
generator = None
rag_pipeline = None
question_image_pairing = None

def initialize_components():
    """Initialize the AI components"""
    global generator, rag_pipeline, question_image_pairing

    if generator is None:
        from generate import QuestionGenerator
        generator = QuestionGenerator()

    if rag_pipeline is None and os.path.exists("models/text_index.faiss"):
        try:
            from rag import RAGPipeline
            rag_pipeline = RAGPipeline()
            rag_pipeline.initialize()
        except Exception as e:
            st.error(f"RAG pipeline initialization failed: {e}")
    
    if question_image_pairing is None:
        try:
            from question_image_pairing import QuestionImagePairing, MultiModalQuestionGenerator
            question_image_pairing = QuestionImagePairing()
            question_image_pairing.load_models()
            question_image_pairing.load_embeddings_and_indexes()
        except Exception as e:
            st.error(f"Question-Image Pairing initialization failed: {e}")

def main():
    """Main Streamlit application"""
    st.set_page_config(
        page_title="Hybrid AI Question Generator for Children",
        page_icon="🎓",
        layout="wide"
    )

    # Initialize components on first run
    initialize_components()

    # ============================================
    # HERO SECTION - Enhanced Visual Layout
    # ============================================
    
    # Custom HTML for hero section with better visual layout
    st.markdown("""
    <div class="glass-card" style="text-align: center; padding: 40px;">
        <h1 style="font-size: 3rem; margin-bottom: 10px;">🎓 Hybrid AI Question Generator for Children</h1>
        <p class="animated-subtitle">
            Generate age-appropriate questions from History & Geography textbooks using advanced AI
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Feature highlights with icons in styled cards
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown("""
        <div class="glass-card" style="padding: 20px; text-align: center;">
            <div style="font-size: 2.5rem;">📝</div>
            <strong>10 Question Types</strong>
            <p style="font-size: 0.8rem; color: #666;">MCQ, Recall, Comprehension & more</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="glass-card" style="padding: 20px; text-align: center;">
            <div style="font-size: 2.5rem;">👶</div>
            <strong>Age-Appropriate</strong>
            <p style="font-size: 0.8rem; color: #666;">Designed for 7-9 years</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="glass-card" style="padding: 20px; text-align: center;">
            <div style="font-size: 2.5rem;">🖼️</div>
            <strong>Multi-Modal</strong>
            <p style="font-size: 0.8rem; color: #666;">Questions with images</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="glass-card" style="padding: 20px; text-align: center;">
            <div style="font-size: 2.5rem;">✅</div>
            <strong>Evaluation</strong>
            <p style="font-size: 0.8rem; color: #666;">Instant feedback</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col5:
        st.markdown("""
        <div class="glass-card" style="padding: 20px; text-align: center;">
            <div style="font-size: 2.5rem;">📚</div>
            <strong>Batch Mode</strong>
            <p style="font-size: 0.8rem; color: #666;">Generate multiple questions</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Quick stats in metric cards
    stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
    
    with stats_col1:
        st.metric("📄 Text Chunks", "1,220")
    with stats_col2:
        st.metric("🖼️ Images", "8,963")
    with stats_col3:
        st.metric("📖 Topics", "10")
    with stats_col4:
        st.metric("❓ Question Types", "10")
    
    st.markdown("<hr>", unsafe_allow_html=True)

    # Available options
    question_types = [
        "mcq", "recall", "comprehension", "application",
        "fill_blanks", "true_false", "matching", "ordering",
        "image_labeling", "visual_reasoning"
    ]

    difficulties = ["easy", "medium", "hard"]

    topics = [
        "History of Mauritius",
        "Geography of Mauritius",
        "Colonial History",
        "Independence Movement",
        "Natural Resources",
        "Climate and Weather",
        "Population and Culture",
        "Economy and Trade",
        "Tourism in Mauritius",
        "Environmental Conservation"
    ]

    # Create tabs with better visual styling
    st.markdown("### ✨ Get Started")
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Generate Single Question",
        "📚 Batch Generation",
        "🖼️ Image-Question Pairing",
        "✅ Evaluate Answers",
        "⚙️ Settings & Info"
    ])

    with tab1:
        create_single_question_tab(topics, question_types, difficulties)

    with tab2:
        create_batch_tab(topics, question_types, difficulties)

    with tab3:
        create_image_pairing_tab(topics)

    with tab4:
        create_evaluation_tab(question_types)

    with tab5:
        create_settings_tab()

def create_single_question_tab(topics, question_types, difficulties):
    """Create the single question generation tab"""
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">📝 Question Parameters</h3>
        """, unsafe_allow_html=True)
        
        topic = st.selectbox(
            "Topic",
            topics,
            index=topics.index("History of Mauritius"),
            key="single_topic"
        )

        question_type = st.selectbox(
            "Question Type",
            question_types,
            index=question_types.index("mcq"),
            key="single_qtype"
        )

        difficulty = st.selectbox(
            "Difficulty",
            difficulties,
            index=difficulties.index("medium"),
            key="single_difficulty"
        )

        include_images = st.checkbox("Include Images (if available)", value=True, key="single_images")

        if st.button("🎯 Generate Question", type="primary", key="generate_single"):
            generate_single_question(topic, question_type, difficulty, include_images)
            
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if st.session_state.single_question_result:
            st.markdown("""
            <div class="glass-card">
                <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">📄 Generated Question</h3>
            """, unsafe_allow_html=True)
            
            # Display question in readable format
            question_data = st.session_state.single_question_result
            if isinstance(question_data, dict) and 'error' not in question_data:
                # Check if there are images to display with the answer
                has_images = question_data.get('images') and len(question_data.get('images', [])) > 0
                
                # If there are images, display them alongside the answer using columns
                if has_images:
                    # Create columns: one for question/answer, one for image(s)
                    col_q, col_img = st.columns([2, 1])
                    
                    with col_q:
                        st.markdown("**Question:**")
                        st.write(question_data.get('question', 'N/A'))

                        st.markdown("**Answer:**")
                        st.write(question_data.get('answer', 'N/A'))

                        st.markdown("**Type:**")
                        st.write(question_data.get('type', 'N/A'))

                        st.markdown("**Difficulty:**")
                        st.write(question_data.get('difficulty', 'N/A'))

                        if question_data.get('options'):
                            st.markdown("**Options:**")
                            for i, option in enumerate(question_data['options'], 1):
                                st.write(f"{i}. {option}")

                        if question_data.get('citations'):
                            st.markdown("**Source Citations:**")
                            for citation in question_data['citations']:
                                st.write(f"- {citation.get('type', 'N/A')}: {citation.get('content', 'N/A')[:100]}...")
                    
                    with col_img:
                        st.markdown("**📷 Image:**")
                        images = question_data.get('images', [])
                        for idx, img_info in enumerate(images):
                            img_path = img_info.get('path', '')
                            if img_path and os.path.exists(img_path):
                                # Display the image
                                st.image(
                                    img_path,
                                    caption=img_info.get('context_text', f'Image {idx+1}'),
                                    use_column_width=True
                                )
                                # Display image details
                                st.caption(f"**Page:** {img_info.get('page', 'N/A')}")
                                if img_info.get('similarity_score'):
                                    st.caption(f"**Relevance:** {img_info.get('similarity_score', 0):.2%}")
                else:
                    # No images - display as before
                    st.markdown("**Question:**")
                    st.write(question_data.get('question', 'N/A'))

                    st.markdown("**Answer:**")
                    st.write(question_data.get('answer', 'N/A'))

                    st.markdown("**Type:**")
                    st.write(question_data.get('type', 'N/A'))

                    st.markdown("**Difficulty:**")
                    st.write(question_data.get('difficulty', 'N/A'))

                    if question_data.get('options'):
                        st.markdown("**Options:**")
                        for i, option in enumerate(question_data['options'], 1):
                            st.write(f"{i}. {option}")

                    if question_data.get('citations'):
                        st.markdown("**Source Citations:**")
                        for citation in question_data['citations']:
                            st.write(f"- {citation.get('type', 'N/A')}: {citation.get('content', 'N/A')[:100]}...")
            else:
                st.json(question_data)

            if st.session_state.single_question_images:
                st.markdown("---")
                st.markdown("### 📷 Related Images")
                
                # Get image details from session state if available
                question_data = st.session_state.single_question_result
                image_details = []
                if question_data and question_data.get('images'):
                    image_details = question_data['images']
                
                # Display images in an expandable gallery
                with st.expander("View Image Gallery", expanded=True):
                    # Create a 3-column grid for better image display
                    cols = st.columns(3)
                    
                    for i, img_path in enumerate(st.session_state.single_question_images):
                        with cols[i % 3]:
                            # Get image details if available
                            img_info = image_details[i] if i < len(image_details) else {}
                            
                            # Create a container for each image with better styling
                            with st.container():
                                # Display image with zoom functionality using st.image
                                st.image(
                                    img_path, 
                                    caption=f"Image {i+1}", 
                                    use_column_width=True
                                )
                                
                                # Display metadata in a more compact way
                                if img_info:
                                    with st.expander("📋 Image Details", expanded=False):
                                        st.caption(f"**Page:** {img_info.get('page', 'N/A')}")
                                        st.caption(f"**Source:** {img_info.get('source', 'N/A')}")
                                        if img_info.get('similarity_score'):
                                            st.caption(f"**Relevance:** {img_info.get('similarity_score', 0):.2%}")
                                        if img_info.get('context_text'):
                                            with st.expander("📝 Context"):
                                                st.text(img_info.get('context_text', '')[:200] + "...")
                                        
                                        # Display image file info
                                        st.caption(f"**File:** {os.path.basename(img_path)}")
                                        
                                        # Add a fullscreen option using columns
                                        col_img1, col_img2 = st.columns(2)
                                        with col_img1:
                                            st.download_button(
                                                label="⬇️ Download",
                                                data=open(img_path, "rb").read(),
                                                file_name=os.path.basename(img_path),
                                                mime="image/jpeg",
                                                key=f"download_img_{i}"
                                            )
                                        with col_img2:
                                            # Create a larger preview button
                                            if st.button(f"🔍 Zoom {i+1}", key=f"zoom_{i}"):
                                                st.image(img_path, caption=f"Image {i+1} - Full View", use_column_width=True)

                # Alternative: Simple list view with larger images
                st.markdown("---")
                if st.checkbox("Show as List View", key="list_view_toggle"):
                    for i, img_path in enumerate(st.session_state.single_question_images):
                        img_info = image_details[i] if i < len(image_details) else {}
                        st.markdown(f"**Image {i+1}**")
                        st.image(img_path, use_column_width=True)
                        if img_info:
                            st.caption(f"📄 Page {img_info.get('page', 'N/A')} | Source: {img_info.get('source', 'N/A')}")
                        st.markdown("---")
            
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 50px;">
                <p style="font-size: 1.2rem; color: #636e72;">
                    👈 Configure your question parameters and click "Generate Question" to get started
                </p>
            </div>
            """, unsafe_allow_html=True)

def create_batch_tab(topics, question_types, difficulties):
    """Create the batch generation tab"""
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">📚 Batch Parameters</h3>
        """, unsafe_allow_html=True)
        
        selected_topics = st.multiselect(
            "Topics",
            topics,
            default=["History of Mauritius", "Geography of Mauritius"],
            key="batch_topics"
        )

        selected_question_types = st.multiselect(
            "Question Types",
            question_types,
            default=["mcq", "recall", "comprehension"],
            key="batch_qtypes"
        )

        selected_difficulties = st.multiselect(
            "Difficulties",
            difficulties,
            default=["easy", "medium"],
            key="batch_difficulties"
        )

        batch_size = st.slider(
            "Number of Questions",
            min_value=5,
            max_value=50,
            value=10,
            step=5,
            key="batch_size"
        )

        if st.button("📚 Generate Batch", type="primary", key="generate_batch"):
            generate_batch_questions(selected_topics, selected_question_types, selected_difficulties, batch_size)
            
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if st.session_state.batch_result:
            st.markdown("""
            <div class="glass-card">
                <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">📋 Generated Questions</h3>
            """, unsafe_allow_html=True)
            
            # Display questions in readable format
            for i, question_data in enumerate(st.session_state.batch_result, 1):
                with st.expander(f"Question {i}"):
                    if isinstance(question_data, dict) and 'error' not in question_data:
                        st.markdown("**Question:**")
                        st.write(question_data.get('question', 'N/A'))

                        st.markdown("**Answer:**")
                        st.write(question_data.get('answer', 'N/A'))

                        st.markdown("**Type:**")
                        st.write(question_data.get('type', 'N/A'))

                        st.markdown("**Difficulty:**")
                        st.write(question_data.get('difficulty', 'N/A'))

                        if question_data.get('options'):
                            st.markdown("**Options:**")
                            for j, option in enumerate(question_data['options'], 1):
                                st.write(f"{j}. {option}")

                        if question_data.get('citations'):
                            st.markdown("**Source Citations:**")
                            for citation in question_data['citations']:
                                st.write(f"- {citation.get('type', 'N/A')}: {citation.get('content', 'N/A')[:100]}...")
                    else:
                        st.json(question_data)

            if st.session_state.batch_filename:
                with open(st.session_state.batch_filename, 'r') as f:
                    data = f.read()
                st.download_button(
                    label="📥 Download as JSON",
                    data=data,
                    file_name=st.session_state.batch_filename,
                    mime="application/json",
                    key="download_batch"
                )
            
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 50px;">
                <p style="font-size: 1.2rem; color: #636e72;">
                    👈 Configure your batch parameters and click "Generate Batch" to get started
                </p>
            </div>
            """, unsafe_allow_html=True)

def create_evaluation_tab(question_types):
    """Create the answer evaluation tab"""
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Answer Evaluation")

        question_text = st.text_area(
            "Question",
            placeholder="Enter the question text",
            height=100,
            key="eval_question"
        )

        question_type_eval = st.selectbox(
            "Question Type",
            question_types,
            key="eval_qtype"
        )

        correct_answer = st.text_input(
            "Correct Answer",
            placeholder="Enter the correct answer",
            key="eval_correct"
        )

        user_answer = st.text_area(
            "User's Answer",
            placeholder="Enter the student's answer",
            height=80,
            key="eval_user"
        )

        if st.button("✅ Evaluate Answer", type="secondary", key="evaluate_answer"):
            evaluate_answer(question_text, question_type_eval, correct_answer, user_answer)

    with col2:
        if st.session_state.evaluation_result:
            st.subheader("Evaluation Result")
            st.json(st.session_state.evaluation_result)

            if st.session_state.evaluation_feedback:
                st.subheader("Feedback Message")
                st.text_area(
                    "Feedback",
                    value=st.session_state.evaluation_feedback,
                    height=100,
                    disabled=True,
                    key="feedback_display"
                )

def create_image_pairing_tab(topics):
    """Create the Image-Question Pairing tab"""
    col1, col2 = st.columns([1, 2])
    
    # Initialize session state for image pairing results
    if 'pairing_result' not in st.session_state:
        st.session_state.pairing_result = None
    if 'pairing_questions' not in st.session_state:
        st.session_state.pairing_questions = None

    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">🖼️ Image-Question Pairing</h3>
            <p style="color: #666; margin-bottom: 20px;">
                Generate multi-modal questions with semantic image-text pairing and relevance scoring using CLIP.
            </p>
        """, unsafe_allow_html=True)
        
        # Topic selection
        pairing_topic = st.selectbox(
            "Topic",
            topics,
            index=topics.index("Geography of Mauritius"),
            key="pairing_topic"
        )
        
        # Question type selection
        pairing_type = st.selectbox(
            "Question Type",
            ["image_essential", "visual_reasoning", "image_enhanced", "image_labeling", "all"],
            index=4,
            key="pairing_type"
        )
        
        # Number of questions
        num_questions = st.slider(
            "Number of Questions",
            min_value=1,
            max_value=10,
            value=4,
            key="pairing_num"
        )
        
        # Search query for images
        search_query = st.text_input(
            "Search Query (optional)",
            placeholder="e.g., Mauritius map districts",
            key="pairing_query"
        )
        
        if st.button("🔗 Generate with Image Pairing", type="primary", key="generate_pairing"):
            generate_image_pairing_questions(pairing_topic, pairing_type, num_questions, search_query)
            
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if st.session_state.pairing_questions:
            st.markdown("""
            <div class="glass-card">
                <h3 style="font-family: 'Fredoka', sans-serif; color: #2d3436; margin-bottom: 20px;">📋 Generated Multi-Modal Questions</h3>
            """, unsafe_allow_html=True)
            
            # Display questions
            for i, q in enumerate(st.session_state.pairing_questions, 1):
                qtype = q.get('type', 'unknown')
                
                # Color-code by question type
                type_colors = {
                    'image_essential': '#667eea',
                    'visual_reasoning': '#fa709a',
                    'image_enhanced': '#11998e',
                    'image_labeling': '#feca57'
                }
                color = type_colors.get(qtype, '#666')
                
                with st.expander(f"Q{i}: {qtype.replace('_', ' ').title()}"):
                    st.markdown(f"**Question:** {q.get('question', 'N/A')}")
                    st.markdown(f"**Answer:** {q.get('answer', 'N/A')}")
                    
                    # Show relevance scores if available
                    if q.get('relevance_scores'):
                        scores = q.get('relevance_scores', [])
                        best = q.get('best_match_score', 0)
                        st.markdown(f"**Relevance Score:** {best:.2%}")
                        if best >= 0.8:
                            st.success("🟢 Image Essential - Must have image to answer")
                        elif best >= 0.6:
                            st.info("🟡 Highly Relevant - Image strongly recommended")
                        else:
                            st.warning("🟠 Somewhat Relevant - Image optional")
                    
                    # Display images if available
                    images_to_display = []
                    
                    # Check for image_data (for image_essential and image_labeling)
                    if q.get('image_data'):
                        img_data = q.get('image_data')
                        if isinstance(img_data, dict):
                            images_to_display.append(img_data)
                    
                    # Check for images list (for visual_reasoning and image_enhanced)
                    if q.get('images'):
                        images_list = q.get('images')
                        if isinstance(images_list, list):
                            images_to_display.extend(images_list)
                    
                    # Display the images
                    if images_to_display:
                        st.markdown("---")
                        st.markdown("**🖼️ Related Images:**")
                        
                        for idx, img_info in enumerate(images_to_display):
                            if isinstance(img_info, dict):
                                # Get image_id and image_ext to construct path
                                image_id = img_info.get('image_id', '')
                                image_ext = img_info.get('image_ext', 'jpeg')
                                
                                if image_id:
                                    # Construct the image path
                                    img_path = os.path.join('data', 'extracted_images', f"{image_id}.{image_ext}")
                                    
                                    # Check if image file exists
                                    if os.path.exists(img_path):
                                        # Display the image
                                        st.image(
                                            img_path,
                                            caption=img_info.get('title', img_info.get('description', f'Image {idx+1}')),
                                            use_column_width=True
                                        )
                                        
                                        # Display image details
                                        col1, col2, col3 = st.columns(3)
                                        with col1:
                                            st.caption(f"📄 **Page:** {img_info.get('page', 'N/A')}")
                                        with col2:
                                            st.caption(f"📁 **Source:** {img_info.get('source', 'N/A')}")
                                        with col3:
                                            if img_info.get('relevance_score'):
                                                st.caption(f"🎯 **Relevance:** {img_info.get('relevance_score', 0):.2%}")
                                        
                                        # Show context text if available
                                        if img_info.get('context_text'):
                                            with st.expander("📝 Context Text"):
                                                st.text(img_info.get('context_text', ''))
                                    else:
                                        # Image file doesn't exist, show placeholder with info
                                        st.warning(f"🖼️ Image not found: {image_id}")
                                        st.caption(f"Image ID: {image_id}")
                                        if img_info.get('title'):
                                            st.caption(f"Title: {img_info.get('title')}")
                                        if img_info.get('description'):
                                            st.caption(f"Description: {img_info.get('description')}")
                                else:
                                    # No image_id, show available info
                                    st.info("ℹ️ Image metadata available but no image file path")
                                    if img_info.get('title'):
                                        st.caption(f"Title: {img_info.get('title')}")
                                    if img_info.get('description'):
                                        st.caption(f"Description: {img_info.get('description')}")
                    else:
                        # No images available
                        st.info("ℹ️ No images available for this question")
                    
                    # Show if image is required
                    if q.get('requires_image'):
                        st.markdown("**📷 Requires Image:** Yes")
                    else:
                        st.markdown("**📷 Requires Image:** No (decorative)")
            
            # Download button
            if st.session_state.pairing_questions:
                import json
                timestamp = int(time.time())
                filename = f"multi_modal_questions_{timestamp}.json"
                with open(filename, 'w') as f:
                    json.dump(st.session_state.pairing_questions, f, indent=2)
                
                with open(filename, 'r') as f:
                    data = f.read()
                st.download_button(
                    label="📥 Download Questions JSON",
                    data=data,
                    file_name=filename,
                    mime="application/json",
                    key="download_pairing"
                )
            
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="glass-card" style="text-align: center; padding: 50px;">
                <p style="font-size: 1.2rem; color: #636e72;">
                    👈 Configure your parameters and click "Generate with Image Pairing" to get started
                </p>
                <p style="font-size: 0.9rem; color: #999; margin-top: 20px;">
                    This feature uses CLIP for semantic image-text similarity and relevance scoring.
                </p>
            </div>
            """, unsafe_allow_html=True)


def create_settings_tab():
    """Create the settings and information tab"""
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("📊 System Information")

        st.markdown("""
        **Current Status:**
        - Data Processing: ✅ Complete (1,220 text chunks, 8,963 images)
        - Embeddings: 🔄 Running
        - RAG Pipeline: ✅ Ready
        - Question Generation: ✅ Ready
        - Image-Question Pairing: ✅ Ready

        **Question Types Available:**
        1. MCQ (Multiple Choice Questions)
        2. Recall Questions
        3. Comprehension Questions
        4. Application Questions
        5. Fill in the Blanks
        6. True/False Questions
        7. Matching Questions
        8. Ordering Questions
        9. Image Labeling
        10. Visual Reasoning
        11. Image-Essential (NEW)
        12. Image-Enhanced (NEW)

        **Age Group:** 7-9 years
        **Content Source:** Mauritius History & Geography Textbooks
        """)

        if st.button("🔄 Refresh Status", key="refresh_status"):
            get_system_status()

    with col2:
        if st.session_state.system_status:
            st.subheader("System Status")
            st.json(st.session_state.system_status)

def generate_single_question(topic: str, question_type: str, difficulty: str, include_images: bool):
    """Generate a single question"""
    try:
        st.info("Generating question... This may take a few moments.")

        # Pass rag_pipeline to generator if available
        if rag_pipeline:
            generator.rag_pipeline = rag_pipeline

        question_data = generator.generate_question(
            topic=topic,
            question_type=question_type,
            difficulty=difficulty,
            include_images=include_images
        )

        # Extract image paths from the new images field in question_data
        image_paths = []
        
        # First, check for the new images field in question_data
        if question_data.get('images'):
            for img in question_data['images']:
                img_path = img.get('path', '')
                if img_path and os.path.exists(img_path):
                    image_paths.append(img_path)
        
        # Also check citations for backward compatibility
        if not image_paths and question_data.get('citations'):
            for citation in question_data['citations']:
                if citation.get('type') == 'image':
                    img_path = os.path.join('data', 'extracted_images',
                                          f"{citation.get('image_id', '')}.{citation.get('ext', 'jpg')}")
                    if os.path.exists(img_path):
                        image_paths.append(img_path)

        st.session_state.single_question_result = question_data
        st.session_state.single_question_images = image_paths
        st.success("Question generated successfully!")

    except Exception as e:
        st.session_state.single_question_result = {"error": f"Failed to generate question: {str(e)}"}
        st.session_state.single_question_images = []
        st.error(f"Failed to generate question: {str(e)}")
        st.error("Please check that all models are properly loaded and try again.")

def generate_batch_questions(topics: List[str], question_types: List[str],
                           difficulties: List[str], batch_size: int):
    """Generate batch questions"""
    try:
        questions = generator.generate_batch(
            topics=topics,
            question_types=question_types,
            difficulties=difficulties,
            batch_size=batch_size
        )

        # Save to temporary file for download
        timestamp = int(time.time())
        filename = f"generated_questions_{timestamp}.json"
        generator.save_questions(questions, filename)

        st.session_state.batch_result = questions
        st.session_state.batch_filename = filename
        st.success(f"Generated {len(questions)} questions successfully!")

    except Exception as e:
        st.session_state.batch_result = [{"error": f"Failed to generate batch: {str(e)}"}]
        st.session_state.batch_filename = ""
        st.error(f"Failed to generate batch: {str(e)}")

def evaluate_answer(question: str, q_type: str, correct_answer: str, user_answer: str):
    """Evaluate a user's answer"""
    try:
        question_data = {
            'question': question,
            'type': q_type,
            'answer': correct_answer
        }

        evaluation = generator.evaluate_answer(question_data, user_answer)

        st.session_state.evaluation_result = evaluation
        st.session_state.evaluation_feedback = evaluation.get('feedback_message', '')
        st.success("Answer evaluated successfully!")

    except Exception as e:
        st.session_state.evaluation_result = {"error": f"Failed to evaluate answer: {str(e)}"}
        st.session_state.evaluation_feedback = "Evaluation failed"
        st.error(f"Failed to evaluate answer: {str(e)}")

def generate_image_pairing_questions(topic: str, question_type: str, num_questions: int, search_query: str):
    """Generate multi-modal questions with image pairing"""
    try:
        st.info("Generating multi-modal questions with image pairing... This may take a few moments.")
        
        if question_image_pairing is None:
            st.error("Question-Image Pairing module not initialized")
            return
        
        # Use search query if provided, otherwise use topic
        query = search_query if search_query else topic
        
        # Find relevant images for the topic
        relevant_images = question_image_pairing.find_similar_images(query, top_k=10)
        
        if question_type == "all":
            # Generate all types of questions
            questions = question_image_pairing.generate_multi_modal_questions(topic, num_questions)
        else:
            # Generate specific type
            questions = []
            for _ in range(num_questions):
                if question_type == 'image_essential':
                    img_data = relevant_images[0] if relevant_images else None
                    q = question_image_pairing.generate_image_essential_question(topic, image_data=img_data)
                elif question_type == 'visual_reasoning':
                    imgs = relevant_images[:2] if relevant_images else []
                    q = question_image_pairing.generate_visual_reasoning_topic_question(topic, imgs)
                elif question_type == 'image_labeling':
                    img_data = relevant_images[0] if relevant_images else None
                    labels = question_image_pairing._get_labels_for_topic(topic)
                    q = question_image_pairing.generate_image_labeling_question(topic, img_data, labels)
                elif question_type == 'image_enhanced':
                    q = question_image_pairing.generate_image_enhanced_question(topic, 
                        {'question': f'Question about {topic}', 'answer': ''}, relevant_images)
                else:
                    q = question_image_pairing.generate_image_essential_question(topic, image_data=relevant_images[0] if relevant_images else None)
                
                # Add relevance scores if images are available
                if q.get('images') or q.get('image_data'):
                    images_to_check = q.get('images', []) + ([q.get('image_data')] if q.get('image_data') else [])
                    scores = []
                    for img in images_to_check:
                        if img:
                            score = question_image_pairing.compute_relevance_score(q['question'], img)
                            scores.append(score)
                    q['relevance_scores'] = scores
                    q['best_match_score'] = max(scores) if scores else 0.0
                
                questions.append(q)
        
        st.session_state.pairing_questions = questions
        st.session_state.pairing_result = {
            'topic': topic,
            'question_type': question_type,
            'num_questions': len(questions),
            'relevant_images': len(relevant_images)
        }
        st.success(f"Generated {len(questions)} multi-modal questions successfully!")
        
    except Exception as e:
        st.session_state.pairing_questions = []
        st.session_state.pairing_result = {"error": f"Failed to generate questions: {str(e)}"}
        st.error(f"Failed to generate questions: {str(e)}")

def get_system_status():
    """Get current system status"""
    status = {
        "data_extraction": "✅ Complete (1,220 text chunks, 8,963 images)",
        "embeddings_generation": "🔄 Running" if not os.path.exists("models/text_index.faiss") else "✅ Complete",
        "rag_pipeline": "✅ Ready" if rag_pipeline else "❌ Not initialized",
        "question_generator": "✅ Ready" if generator else "❌ Not initialized",
        "ui_status": "✅ Active",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    st.session_state.system_status = status
    st.success("Status refreshed!")

if __name__ == "__main__":
    main()
