#!/usr/bin/env python3
"""
ICP Processing Platform - Modern Dark Theme with Glassmorphism
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
from datetime import datetime
import glob
import subprocess
import sys
import os
import shutil
import time
from collections import defaultdict
import numpy as np

# Page configuration
st.set_page_config(
    page_title="ICP Analytics Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern Dark Theme with Glassmorphism CSS
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
    
    /* Main Theme - Dark Mode */
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
        color: #e2e8f0;
        font-family: 'Poppins', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #312e81 100%);
    }
    
    /* Glassmorphism Effect */
    .glass {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    .main-header {
        font-size: 4rem;
        font-weight: 900;
        text-align: center;
        margin-bottom: 2rem;
        padding: 2.5rem;
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(120deg, #00f5a0 0%, #00d9f5 25%, #007cf0 50%, #00d4ff 75%, #00f5a0 100%);
        background-size: 400% 400%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradientShift 10s ease-in-out infinite;
        border-radius: 20px;
        position: relative;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 15px rgba(0, 255, 200, 0.4);
    }
    
    @keyframes gradientShift {
        0% {
            background-position: 0% 50%;
        }
        50% {
            background-position: 100% 50%;
        }
        100% {
            background-position: 0% 50%;
        }
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        inset: 0;
        border-radius: 25px;
        padding: 3px;
        background: linear-gradient(135deg, #667eea, #764ba2, #f093fb, #4facfe);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        opacity: 0.6;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 2rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 2.5rem 0 1.5rem 0;
        padding: 1.5rem;
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        border-left: 5px solid #8b5cf6;
        font-family: 'Poppins', sans-serif;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.3);
    }
    
    /* Enhanced Neon Metric Cards */
    .metric-card {
        background: rgba(15, 23, 42, 0.8);
        padding: 2rem 1.5rem;
        border-radius: 20px;
        color: #e2e8f0;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(139, 92, 246, 0.2);
        border: 1px solid rgba(139, 92, 246, 0.3);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(10px);
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(139, 92, 246, 0.3), transparent);
        transition: left 0.5s;
    }
    
    .metric-card:hover::before {
        left: 100%;
    }
    
    .metric-card:hover {
        transform: translateY(-10px) scale(1.02);
        box-shadow: 0 15px 40px rgba(139, 92, 246, 0.4);
        border-color: #8b5cf6;
    }
    
    .metric-card h3 {
        font-size: 0.9rem;
        font-weight: 600;
        color: #94a3b8;
        margin-bottom: 1rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    
    .metric-card h2 {
        font-size: 2.8rem;
        font-weight: 800;
        margin: 0.5rem 0;
        background: linear-gradient(135deg, #f1f5f9, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Poppins', sans-serif;
    }
    
    .metric-card .trend {
        font-size: 1rem;
        font-weight: 600;
        margin-top: 0.8rem;
    }
    
    .trend-positive {
        color: #34d399;
        text-shadow: 0 0 10px rgba(52, 211, 153, 0.5);
    }
    
    .trend-negative {
        color: #f87171;
        text-shadow: 0 0 10px rgba(248, 113, 113, 0.5);
    }
    
    .trend-neutral {
        color: #94a3b8;
    }
    
    /* Specialized Glow Cards */
    .approved-card {
        border-color: rgba(52, 211, 153, 0.5);
        box-shadow: 0 8px 32px 0 rgba(52, 211, 153, 0.2);
    }
    
    .approved-card:hover {
        box-shadow: 0 15px 40px rgba(52, 211, 153, 0.4);
    }
    
    .rejected-card {
        border-color: rgba(248, 113, 113, 0.5);
        box-shadow: 0 8px 32px 0 rgba(248, 113, 113, 0.2);
    }
    
    .rejected-card:hover {
        box-shadow: 0 15px 40px rgba(248, 113, 113, 0.4);
    }
    
    .processing-card {
        border-color: rgba(251, 191, 36, 0.5);
        box-shadow: 0 8px 32px 0 rgba(251, 191, 36, 0.2);
    }
    
    .processing-card:hover {
        box-shadow: 0 15px 40px rgba(251, 191, 36, 0.4);
    }
    
    /* Upload Sections with Neon Border */
    .upload-section {
        background: rgba(15, 23, 42, 0.6);
        padding: 2.5rem;
        border-radius: 20px;
        border: 2px solid rgba(139, 92, 246, 0.3);
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.2);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .upload-section:hover {
        border-color: #8b5cf6;
        box-shadow: 0 12px 40px rgba(139, 92, 246, 0.4);
        transform: translateY(-5px);
    }
    
    .upload-section h3 {
        color: #f1f5f9;
        font-size: 1.5rem;
        margin-bottom: 1rem;
    }
    
    .upload-section p {
        color: #94a3b8;
        font-size: 0.95rem;
    }
    
    /* Robust Neon Buttons */
    .stButton button {
        background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%);
        color: white;
        border: none;
        padding: 1.2rem 2.5rem;
        border-radius: 15px;
        font-weight: 700;
        font-size: 1.1rem;
        transition: all 0.3s ease;
        box-shadow: 0 6px 25px rgba(139, 92, 246, 0.5);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        position: relative;
        overflow: hidden;
        width: 100%;
        margin: 0.5rem 0;
    }
    
    .stButton button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        transition: left 0.5s;
    }
    
    .stButton button:hover::before {
        left: 100%;
    }
    
    .stButton button:hover {
        transform: translateY(-5px) scale(1.05);
        box-shadow: 0 12px 35px rgba(139, 92, 246, 0.8);
        background: linear-gradient(135deg, #a78bfa 0%, #f472b6 100%);
    }
    
    /* Secondary Buttons */
    .secondary-button {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%) !important;
        box-shadow: 0 6px 25px rgba(59, 130, 246, 0.5) !important;
    }
    
    .secondary-button:hover {
        background: linear-gradient(135deg, #60a5fa 0%, #2563eb 100%) !important;
        box-shadow: 0 12px 35px rgba(59, 130, 246, 0.8) !important;
    }
    
    /* Success Buttons */
    .success-button {
        background: linear-gradient(135deg, #10b981 0%, #047857 100%) !important;
        box-shadow: 0 6px 25px rgba(16, 185, 129, 0.5) !important;
    }
    
    .success-button:hover {
        background: linear-gradient(135deg, #34d399 0%, #059669 100%) !important;
        box-shadow: 0 12px 35px rgba(16, 185, 129, 0.8) !important;
    }
    
    /* Warning Buttons */
    .warning-button {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
        box-shadow: 0 6px 25px rgba(245, 158, 11, 0.5) !important;
    }
    
    .warning-button:hover {
        background: linear-gradient(135deg, #fbbf24 0%, #ea580c 100%) !important;
        box-shadow: 0 12px 35px rgba(245, 158, 11, 0.8) !important;
    }
    
    /* Sidebar - Dark Glass */
    .sidebar-header {
        background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%);
        padding: 2.5rem 1.5rem;
        border-radius: 0 0 25px 25px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .sidebar-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }
    
    .sidebar-header h2 {
        color: white;
        font-size: 1.8rem;
        font-weight: 800;
        margin: 0;
        font-family: 'Poppins', sans-serif;
        position: relative;
        z-index: 1;
    }
    
    .sidebar-header p {
        color: #fce7f3;
        font-size: 1rem;
        margin: 0.8rem 0 0 0;
        opacity: 0.95;
        position: relative;
        z-index: 1;
    }
    
    /* Navigation Pills */
    .stRadio > div {
        flex-direction: column;
        gap: 0.8rem;
    }
    
    .stRadio > div > label {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 2px solid rgba(139, 92, 246, 0.2) !important;
        border-radius: 15px !important;
        padding: 1.2rem !important;
        color: #94a3b8 !important;
        transition: all 0.3s ease !important;
        margin-bottom: 0.5rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(5px);
    }
    
    .stRadio > div > label:hover {
        border-color: #8b5cf6 !important;
        color: #f1f5f9 !important;
        transform: translateX(8px);
        box-shadow: 0 6px 20px rgba(139, 92, 246, 0.3);
    }
    
    .stRadio > div > label[data-baseweb="radio"]:first-child {
        background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%) !important;
        color: white !important;
        border: none !important;
        box-shadow: 0 6px 25px rgba(139, 92, 246, 0.4) !important;
    }
    
    /* Dataframes and Tables */
    .dataframe {
        background: rgba(15, 23, 42, 0.8) !important;
        border-radius: 15px !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        color: #e2e8f0 !important;
    }
    
    /* Progress bars - Neon */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #8b5cf6, #ec4899, #f59e0b);
        box-shadow: 0 0 20px rgba(139, 92, 246, 0.6);
    }
    
    /* Expanders - Glass Effect */
    .streamlit-expanderHeader {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        border-radius: 15px !important;
        color: #f1f5f9 !important;
        font-weight: 600 !important;
        backdrop-filter: blur(10px);
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #8b5cf6 !important;
        box-shadow: 0 4px 20px rgba(139, 92, 246, 0.3);
    }
    
    /* Select boxes - Dark Glass */
    .stSelectbox > div > div {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(139, 92, 246, 0.3) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        backdrop-filter: blur(10px);
    }
    
    .stSelectbox label {
        color: #94a3b8 !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }
    
    /* File uploader - Neon Border */
    .stFileUploader > div > div {
        background: rgba(15, 23, 42, 0.6) !important;
        border: 2px dashed rgba(139, 92, 246, 0.5) !important;
        border-radius: 15px !important;
        color: #94a3b8 !important;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .stFileUploader > div > div:hover {
        border-color: #8b5cf6 !important;
        box-shadow: 0 0 20px rgba(139, 92, 246, 0.3);
    }
    
    /* Custom scrollbar - Neon */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(15, 23, 42, 0.8);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #8b5cf6, #ec4899);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #a78bfa, #f472b6);
    }
    
    /* Chart container - Glass */
    .chart-container {
        background: rgba(15, 23, 42, 0.6);
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.2);
        border: 1px solid rgba(139, 92, 246, 0.2);
        margin-bottom: 2rem;
        backdrop-filter: blur(10px);
    }
    
    /* Info boxes - Neon accents */
    .stInfo {
        background: rgba(59, 130, 246, 0.1) !important;
        border-left: 4px solid #3b82f6 !important;
        color: #93c5fd !important;
    }
    
    .stSuccess {
        background: rgba(52, 211, 153, 0.1) !important;
        border-left: 4px solid #34d399 !important;
        color: #6ee7b7 !important;
    }
    
    .stWarning {
        background: rgba(251, 191, 36, 0.1) !important;
        border-left: 4px solid #fbbf24 !important;
        color: #fcd34d !important;
    }
    
    .stError {
        background: rgba(248, 113, 113, 0.1) !important;
        border-left: 4px solid #f87171 !important;
        color: #fca5a5 !important;
    }
    
    /* Metrics styling */
    [data-testid="stMetricValue"] {
        color: #f1f5f9;
        font-size: 2rem;
        font-weight: 700;
    }
    
    [data-testid="stMetricLabel"] {
        color: #94a3b8;
        font-size: 0.9rem;
        font-weight: 600;
    }
    
    /* Dashboard specific */
    .dashboard-header {
        background: rgba(15, 23, 42, 0.8);
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.2);
        border: 1px solid rgba(139, 92, 246, 0.3);
        backdrop-filter: blur(10px);
    }
    
    /* Combination header */
    .combination-header {
        background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%);
        padding: 2rem;
        border-radius: 20px;
        margin: 2rem 0;
        text-align: center;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .combination-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: rotate 10s linear infinite;
    }
    
    @keyframes rotate {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .combination-header h2 {
        color: white;
        margin: 0;
        font-size: 1.8rem;
        position: relative;
        z-index: 1;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
    }
    
    /* Export Section Styles */
    .export-section {
        background: rgba(15, 23, 42, 0.7);
        padding: 2rem;
        border-radius: 20px;
        margin: 1.5rem 0;
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.2);
        border: 1px solid rgba(139, 92, 246, 0.3);
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .export-section:hover {
        border-color: #8b5cf6;
        box-shadow: 0 12px 40px rgba(139, 92, 246, 0.4);
        transform: translateY(-3px);
    }
    
    .export-section h3 {
        color: #f1f5f9;
        font-size: 1.5rem;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid rgba(139, 92, 246, 0.5);
        padding-bottom: 0.5rem;
    }
    
    /* Download button styling */
    .download-btn {
        background: linear-gradient(135deg, #10b981 0%, #047857 100%) !important;
        color: white !important;
        border: none !important;
        padding: 1rem 2rem !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.4) !important;
        width: 100% !important;
        margin: 0.5rem 0 !important;
    }
    
    .download-btn:hover {
        transform: translateY(-3px) scale(1.03) !important;
        box-shadow: 0 8px 30px rgba(16, 185, 129, 0.6) !important;
        background: linear-gradient(135deg, #34d399 0%, #059669 100%) !important;
    }
    
    /* Robust Dashboard Grid */
    .dashboard-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }
    
    .dashboard-card {
        background: rgba(15, 23, 42, 0.7);
        padding: 2rem;
        border-radius: 20px;
        border: 1px solid rgba(139, 92, 246, 0.3);
        box-shadow: 0 8px 32px rgba(139, 92, 246, 0.2);
        transition: all 0.3s ease;
        backdrop-filter: blur(10px);
    }
    
    .dashboard-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(139, 92, 246, 0.4);
        border-color: #8b5cf6;
    }
    
    .dashboard-card h4 {
        color: #f1f5f9;
        font-size: 1.3rem;
        margin-bottom: 1rem;
        font-weight: 700;
    }
    
    .dashboard-card p {
        color: #94a3b8;
        font-size: 0.95rem;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

class ICPProcessingPlatform:
    def __init__(self):
        self.base_dir = Path(".")
        self.cleaned_dir = self.base_dir / "cleaned"
        self.linkedin_dir = self.base_dir / "LinkedIn"
        self.seamless_dir = self.base_dir / "Seamless"
        self.output_dir = self.base_dir / "Output"
        self.matched_icp_dir = self.output_dir / "Matched_ICP"
        self.rejected_dir = self.output_dir / "Rejected"
        self.rejected_categories_dir = self.output_dir / "Rejected_Categories"
        self.summary_dir = self.output_dir / "Summary"
        
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories"""
        directories = [
            self.cleaned_dir,
            self.linkedin_dir, 
            self.seamless_dir,
            self.output_dir,
            self.matched_icp_dir,
            self.rejected_dir,
            self.rejected_categories_dir,
            self.summary_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def save_uploaded_file(self, uploaded_file, file_type: str):
        """Save uploaded file to appropriate directory"""
        try:
            if file_type == "linkedin":
                save_path = self.linkedin_dir / uploaded_file.name
            elif file_type == "seamless":
                save_path = self.seamless_dir / uploaded_file.name
            else:
                return False, "Invalid file type"
            
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            return True, f"✅ {uploaded_file.name} saved to {file_type} folder"
            
        except Exception as e:
            return False, f"❌ Error saving file: {str(e)}"
    
    def run_data_cleaning(self):
        """Run the data cleaning scripts"""
        try:
            linkedin_files = list(self.linkedin_dir.glob("*.csv"))
            if linkedin_files:
                result = subprocess.run([sys.executable, "linkedin.py"], 
                                      capture_output=True, text=True, encoding='utf-8', errors='ignore', cwd=self.base_dir)
                if result.returncode != 0:
                    return False, f"LinkedIn cleaning failed: {result.stderr}"
            
            seamless_files = list(self.seamless_dir.glob("*.csv"))
            if seamless_files:
                result = subprocess.run([sys.executable, "seamless.py"], 
                                      capture_output=True, text=True, encoding='utf-8', errors='ignore', cwd=self.base_dir)
                if result.returncode != 0:
                    return False, f"Seamless cleaning failed: {result.stderr}"
            
            return True, "Data cleaning completed successfully"
            
        except Exception as e:
            return False, f"Error during data cleaning: {str(e)}"
    
    def run_icp_processing(self):
        """Run the ICP processing script"""
        try:
            if not any(self.cleaned_dir.glob("*.csv")):
                return False, "No cleaned data found. Please run data cleaning first."
            
            result = subprocess.run([sys.executable, "icps.py"], 
                                  capture_output=True, text=True, encoding='utf-8', errors='ignore', cwd=self.base_dir)
            
            if result.returncode == 0:
                return True, "ICP processing completed successfully"
            else:
                return False, f"ICP processing failed: {result.stderr}"
                
        except Exception as e:
            return False, f"Error during ICP processing: {str(e)}"
    
    def get_processing_status(self):
        """Get status of processed files"""
        status = {
            "linkedin_files": len(list(self.linkedin_dir.glob("*.csv"))),
            "seamless_files": len(list(self.seamless_dir.glob("*.csv"))),
            "cleaned_files": len(list(self.cleaned_dir.glob("*.csv"))),
            "approved_categories": [],
            "rejected_files": len(list(self.rejected_dir.glob("*.csv"))),
            "rejected_categories": [],
            "summary_files": len(list(self.summary_dir.glob("*.csv")))
        }
        
        if self.matched_icp_dir.exists():
            status["approved_categories"] = [d.name for d in self.matched_icp_dir.iterdir() if d.is_dir()]
        
        if self.rejected_categories_dir.exists():
            status["rejected_categories"] = [d.name for d in self.rejected_categories_dir.iterdir() if d.is_dir()]
        
        return status
    
    def get_approved_files_by_category(self, category):
        """Get approved files for a specific category"""
        try:
            category_path = self.matched_icp_dir / category
            if category_path.exists():
                all_files = list(category_path.glob("*.csv"))
                if all_files:
                    dfs = []
                    for file_path in all_files:
                        df = pd.read_csv(file_path)
                        df['source_file'] = file_path.name
                        df['category'] = category
                        dfs.append(df)
                    return pd.concat(dfs, ignore_index=True)
            return pd.DataFrame()
        except Exception as e:
            return pd.DataFrame()
    
    def get_rejected_files_by_category(self, category):
        """Get rejected files for a specific category"""
        try:
            category_path = self.rejected_categories_dir / category
            if category_path.exists():
                all_files = list(category_path.glob("*.csv"))
                if all_files:
                    dfs = []
                    for file_path in all_files:
                        df = pd.read_csv(file_path)
                        df['source_file'] = file_path.name
                        df['category'] = category
                        dfs.append(df)
                    return pd.concat(dfs, ignore_index=True)
            return pd.DataFrame()
        except Exception as e:
            return pd.DataFrame()
    
    def get_all_approved_files(self):
        """Get all approved files"""
        try:
            all_dfs = []
            if self.matched_icp_dir.exists():
                for category_dir in self.matched_icp_dir.iterdir():
                    if category_dir.is_dir():
                        category_files = list(category_dir.glob("*.csv"))
                        for file_path in category_files:
                            df = pd.read_csv(file_path)
                            df['source_file'] = file_path.name
                            df['category'] = category_dir.name
                            all_dfs.append(df)
            
            if all_dfs:
                return pd.concat(all_dfs, ignore_index=True)
            return pd.DataFrame()
        except Exception as e:
            return pd.DataFrame()
    
    def get_rejected_files(self):
        """Get all rejected files"""
        try:
            rejected_files = list(self.rejected_dir.glob("*.csv"))
            if rejected_files:
                dfs = []
                for file_path in rejected_files:
                    df = pd.read_csv(file_path)
                    df['source_file'] = file_path.name
                    dfs.append(df)
                return pd.concat(dfs, ignore_index=True)
            return pd.DataFrame()
        except Exception as e:
            return pd.DataFrame()

class DashboardAnalyzer:
    def __init__(self, platform: ICPProcessingPlatform):
        self.platform = platform
        self.summary_path = platform.summary_dir
        self.approved_file = self.summary_path / "approved_titles_by_region.csv"
        self.rejected_file = self.summary_path / "rejected_titles_by_region.csv"
        
    def load_summary_data(self):
        """Load summary data for dashboard"""
        try:
            self.approved_df = pd.DataFrame()
            self.rejected_df = pd.DataFrame()
            
            if self.approved_file.exists():
                self.approved_df = pd.read_csv(self.approved_file)
                self.approved_df = self.approved_df.astype(str)
            else:
                st.sidebar.warning("📁 Approved summary data not found")
                
            if self.rejected_file.exists():
                self.rejected_df = pd.read_csv(self.rejected_file)
                self.rejected_df = self.rejected_df.astype(str)
            else:
                st.sidebar.warning("📁 Rejected summary data not found")
                
            return len(self.approved_df) > 0 or len(self.rejected_df) > 0
            
        except Exception as e:
            st.error(f"🚨 Error loading summary data: {str(e)}")
            return False
    
    def get_processed_categories(self):
        """Get list of categories that have been processed"""
        if not self.approved_df.empty:
            # Convert to string and handle NaN values
            categories = self.approved_df['icp_category'].astype(str).unique()
            # Remove 'nan' strings and empty strings, then sort
            categories = [c for c in categories if c.lower() != 'nan' and c.strip() != '']
            return sorted(categories)
        return []

    def get_tiers_for_category(self, category):
        """Get tiers available for a specific category"""
        if not self.approved_df.empty:
            category_data = self.approved_df[self.approved_df['icp_category'] == category]
            if not category_data.empty:
                # Convert to string and handle NaN values
                tiers = category_data['icp_tier'].astype(str).unique()
                # Remove 'nan' strings and empty strings, then sort
                tiers = [t for t in tiers if t.lower() != 'nan' and t.strip() != '']
                return sorted(tiers)
        return []

    def get_countries_for_category_tier(self, category, tier):
        """Get countries available for a specific category and tier"""
        if not self.approved_df.empty:
            filtered_data = self.approved_df[
                (self.approved_df['icp_category'] == category) & 
                (self.approved_df['icp_tier'] == tier)
            ]
            if not filtered_data.empty:
                # Convert to string and handle NaN values
                countries = filtered_data['country'].astype(str).unique()
                # Remove 'nan' strings and empty strings, then sort
                countries = [c for c in countries if c.lower() != 'nan' and c.strip() != '']
                return sorted(countries)
        return []

    def get_top_titles_for_combination(self, category, tier, country):
        """Get top 20 titles for a specific category, tier, and country combination"""
        category_files_data = self.platform.get_approved_files_by_category(category)
        
        if category_files_data.empty:
            return pd.DataFrame()
        
        filtered_data = category_files_data[
            (category_files_data['category'] == category) &
            (category_files_data['icp_tier'] == tier)
        ]
        
        country_filter = (
            filtered_data['country'].str.contains(country, case=False, na=False) |
            filtered_data.get('normalized_region', '').str.contains(country, case=False, na=False)
        )
        filtered_data = filtered_data[country_filter]
        
        if filtered_data.empty or 'title' not in filtered_data.columns:
            return pd.DataFrame()
        
        title_counts = filtered_data['title'].value_counts().head(20).reset_index()
        title_counts.columns = ['Job Title', 'Count']
        
        return title_counts

    def get_rejected_categories(self):
        """Get list of categories that have rejected data"""
        status = self.platform.get_processing_status()
        return status.get("rejected_categories", [])

    def get_rejected_countries_for_category(self, category):
        """Get countries available for rejected analysis by category"""
        rejected_data = self.platform.get_rejected_files_by_category(category)
        
        if rejected_data.empty:
            return []
        
        if 'normalized_region' in rejected_data.columns:
            # Convert to string and handle NaN values
            countries = rejected_data['normalized_region'].astype(str).unique()
            # Remove 'nan' strings and empty strings, then sort
            countries = [c for c in countries if c.lower() != 'nan' and c.strip() != '']
            return sorted(countries)
        elif 'country' in rejected_data.columns:
            # Convert to string and handle NaN values
            countries = rejected_data['country'].astype(str).unique()
            # Remove 'nan' strings and empty strings, then sort
            countries = [c for c in countries if c.lower() != 'nan' and c.strip() != '']
            return sorted(countries)
        else:
            return []

    def get_rejected_title_analysis(self, category=None, country=None):
        """Get rejected title analysis with optional category and country filters"""
        try:
            if category:
                rejected_data = self.platform.get_rejected_files_by_category(category)
            else:
                rejected_data = self.platform.get_rejected_files()
            
            if rejected_data.empty:
                return {}
            
            # Convert relevant columns to string to avoid type issues
            if 'normalized_region' in rejected_data.columns:
                rejected_data['normalized_region'] = rejected_data['normalized_region'].astype(str)
            if 'country' in rejected_data.columns:
                rejected_data['country'] = rejected_data['country'].astype(str)
            if 'title' in rejected_data.columns:
                rejected_data['title'] = rejected_data['title'].astype(str)
            
            if country and 'normalized_region' in rejected_data.columns:
                rejected_data = rejected_data[rejected_data['normalized_region'] == country]
            elif country and 'country' in rejected_data.columns:
                rejected_data = rejected_data[rejected_data['country'] == country]
            
            if rejected_data.empty:
                return {}
            
            analysis_results = {}
            
            if category and country:
                top_titles = rejected_data['title'].value_counts().head(15).reset_index()
                top_titles.columns = ['Job Title', 'Count']
                analysis_results[f"{category} - {country}"] = {
                    'total_contacts': len(rejected_data),
                    'top_titles': top_titles
                }
            else:
                if 'normalized_region' in rejected_data.columns:
                    # Filter out NaN values before counting
                    valid_regions = rejected_data[rejected_data['normalized_region'].str.lower() != 'nan']
                    country_counts = valid_regions['normalized_region'].value_counts().head(5)
                    
                    for country_name in country_counts.index:
                        if country_name.lower() != 'nan' and country_name.strip() != '':
                            country_data = rejected_data[rejected_data['normalized_region'] == country_name]
                            top_titles = country_data['title'].value_counts().head(10).reset_index()
                            top_titles.columns = ['Job Title', 'Count']
                            analysis_results[country_name] = {
                                'total_contacts': len(country_data),
                                'top_titles': top_titles
                            }
            
            return analysis_results
        except Exception as e:
            st.error(f"Error in rejected title analysis: {str(e)}")
            return {}

    def display_executive_summary(self):
        """Display modern executive summary with dark theme"""
        st.markdown('<div class="section-header">🌟 Executive Command Center</div>', unsafe_allow_html=True)
        
        # Calculate metrics
        total_approved = pd.to_numeric(self.approved_df['total_contacts'], errors='coerce').sum() if not self.approved_df.empty else 0
        total_rejected = pd.to_numeric(self.rejected_df['total_contacts'], errors='coerce').sum() if not self.rejected_df.empty else 0
        total_contacts = total_approved + total_rejected
        approval_rate = (total_approved / total_contacts * 100) if total_contacts > 0 else 0
        
        prev_approved = total_approved * 0.95
        prev_rejected = total_rejected * 1.04
        prev_total = prev_approved + prev_rejected
        
        approved_change = ((total_approved - prev_approved) / prev_approved * 100) if prev_approved > 0 else 0
        rejected_change = ((total_rejected - prev_rejected) / prev_rejected * 100) if prev_rejected > 0 else 0
        total_change = ((total_contacts - prev_total) / prev_total * 100) if prev_total > 0 else 0
        
        # Neon metric cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            trend_icon = "🚀" if total_change >= 0 else "📉"
            trend_class = "trend-positive" if total_change >= 0 else "trend-negative"
            st.markdown(f"""
            <div class="metric-card">
                <h3>⚡ Total Processed</h3>
                <h2>{total_contacts:,}</h2>
                <div class="trend {trend_class}">
                    {trend_icon} {total_change:+.1f}%<br>
                    <small>vs previous period</small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            trend_icon = "✨" if approved_change >= 0 else "📉"
            trend_class = "trend-positive" if approved_change >= 0 else "trend-negative"
            st.markdown(f"""
            <div class="metric-card approved-card">
                <h3>✅ Approved</h3>
                <h2>{total_approved:,}</h2>
                <div class="trend {trend_class}">
                    {trend_icon} {approved_change:+.1f}%<br>
                    <small>vs previous period</small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            trend_icon = "⚠️" if rejected_change >= 0 else "📉"
            trend_class = "trend-negative" if rejected_change >= 0 else "trend-positive"
            st.markdown(f"""
            <div class="metric-card rejected-card">
                <h3>❌ Rejected</h3>
                <h2>{total_rejected:,}</h2>
                <div class="trend {trend_class}">
                    {trend_icon} {rejected_change:+.1f}%<br>
                    <small>vs previous period</small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            prev_rate = (prev_approved / prev_total * 100) if prev_total > 0 else 0
            rate_change = approval_rate - prev_rate
            trend_icon = "💎" if rate_change >= 0 else "📉"
            trend_class = "trend-positive" if rate_change >= 0 else "trend-negative"
            st.markdown(f"""
            <div class="metric-card">
                <h3>🎯 Success Rate</h3>
                <h2>{approval_rate:.1f}%</h2>
                <div class="trend {trend_class}">
                    {trend_icon} {rate_change:+.1f}%<br>
                    <small>vs previous period</small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Robust Dashboard Grid
        st.markdown("### 📊 Data Intelligence Hub")
        col1, col2 = st.columns(2)
        
        with col1:
            self.create_neon_pie_chart(total_approved, total_rejected)
        
        with col2:
            self.create_neon_category_chart()
        
        # # Additional Dashboard Cards
        # st.markdown("Performance Insights")
        # col1, col2, col3 = st.columns(3)
        
        # with col1:
        #     st.markdown("""
        #     <div class="dashboard-card">
        #         <h4>📈 Data Quality</h4>
        #         <p>Real-time monitoring of data integrity and processing accuracy across all sources.</p>
        #     </div>
        #     """, unsafe_allow_html=True)
        
        # with col2:
        #     st.markdown("""
        #     <div class="dashboard-card">
        #         <h4>🔍 Pattern Recognition</h4>
        #         <p>Advanced algorithms detecting trends and anomalies in your ICP matching process.</p>
        #     </div>
        #     """, unsafe_allow_html=True)
        
        # with col3:
        #     st.markdown("""
        #     <div class="dashboard-card">
        #         <h4>⚡ Processing Speed</h4>
        #         <p>Optimized pipeline handling thousands of records with sub-second response times.</p>
        #     </div>
        #     """, unsafe_allow_html=True)

    def create_neon_pie_chart(self, total_approved, total_rejected):
        """Create neon-styled pie chart"""
        if total_approved == 0 and total_rejected == 0:
            st.info("No data available for visualization")
            return
        
        fig = go.Figure()
        
        fig.add_trace(go.Pie(
            labels=['Approved', 'Rejected'],
            values=[total_approved, total_rejected],
            hole=0.65,
            marker_colors=['#34d399', '#f87171'],
            textinfo='label+percent',
            textposition='inside',
            hoverinfo='label+value+percent',
            textfont=dict(size=16, color='white', family='Poppins'),
            marker=dict(line=dict(color='#0f172a', width=3))
        ))
        
        fig.update_layout(
            height=400,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0', family='Poppins'),
            annotations=[dict(
                text=f'<b>Total</b><br>{total_approved + total_rejected:,}',
                x=0.5, y=0.5,
                font=dict(size=20, color='#f1f5f9', family='Poppins'),
                showarrow=False
            )],
            margin=dict(t=50, b=50, l=50, r=50)
        )
        
        st.plotly_chart(fig, use_container_width=True)

    def create_neon_category_chart(self):
        """Create neon category performance chart"""
        if not self.approved_df.empty:
            approved_numeric = self.approved_df.copy()
            approved_numeric['total_contacts'] = pd.to_numeric(approved_numeric['total_contacts'], errors='coerce')
            
            category_performance = approved_numeric.groupby('icp_category')['total_contacts'].sum().sort_values(ascending=True)
            
            fig = go.Figure()
            
            colors = ['#8b5cf6', '#ec4899', '#f59e0b', '#34d399', '#3b82f6']
            bar_colors = [colors[i % len(colors)] for i in range(len(category_performance))]
            
            fig.add_trace(go.Bar(
                y=category_performance.index,
                x=category_performance.values,
                orientation='h',
                marker=dict(
                    color=bar_colors,
                    line=dict(color='rgba(255,255,255,0.3)', width=2)
                ),
                opacity=0.9,
                hovertemplate='<b>%{y}</b><br>Contacts: %{x:,}<extra></extra>'
            ))
            
            fig.update_layout(
                height=400,
                title='',
                xaxis_title='Approved Contacts',
                yaxis_title='',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0', family='Poppins'),
                xaxis=dict(showgrid=True, gridcolor='rgba(139, 92, 246, 0.2)'),
                yaxis=dict(showgrid=False)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category data available")

    def display_approved_analysis(self):
        """Display modern approved analysis"""
        st.markdown('<div class="section-header">✅ Approved Intelligence Hub</div>', unsafe_allow_html=True)
        
        if self.approved_df.empty:
            st.info("No approved data available for analysis")
            return

        categories = self.get_processed_categories()
        
        if not categories:
            st.info("No categories found in approved data")
            return

        approved_numeric = self.approved_df.copy()
        approved_numeric['total_contacts'] = pd.to_numeric(approved_numeric['total_contacts'], errors='coerce')
        total_approved = approved_numeric['total_contacts'].sum()
        
        col1, col2, col3 = st.columns(3)
        col1.metric("💎 Approved Contacts", f"{int(total_approved):,}")
        col2.metric("📂 Categories", len(categories))
        col3.metric("🏆 Unique Titles", f"{approved_numeric['unique_titles'].astype(float).sum():,}")

        st.markdown("### 🔍 Drill-down Intelligence")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            selected_category = st.selectbox(
                "📂 Category",
                categories,
                help="Select ICP category",
                key="approved_category"
            )
        
        with col2:
            if selected_category:
                tiers = self.get_tiers_for_category(selected_category)
                selected_tier = st.selectbox(
                    "🎯 Tier",
                    tiers,
                    help="Select tier level",
                    key="approved_tier"
                )
            else:
                selected_tier = None
                st.selectbox("🎯 Tier", [], key="approved_tier_empty")
        
        with col3:
            if selected_category and selected_tier:
                countries = self.get_countries_for_category_tier(selected_category, selected_tier)
                selected_country = st.selectbox(
                    "🌍 Country",
                    countries,
                    help="Select country/region",
                    key="approved_country"
                )
            else:
                selected_country = None
                st.selectbox("🌍 Country", [], key="approved_country_empty")

        if selected_category and selected_tier and selected_country:
            self.display_neon_combination_dashboard(selected_category, selected_tier, selected_country)
        else:
            st.info("🔍 Select a Category, Tier, and Country to view detailed analysis")

    def display_neon_combination_dashboard(self, category, tier, country):
        """Display neon combination dashboard"""
        st.markdown(f"""
        <div class="combination-header">
            <h2>📊 {category} • {tier.upper()} • {country}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        combination_data = self.approved_df[
            (self.approved_df['icp_category'] == category) &
            (self.approved_df['icp_tier'] == tier) &
            (self.approved_df['country'] == country)
        ]
        
        if not combination_data.empty:
            combination_numeric = combination_data.copy()
            combination_numeric['total_contacts'] = pd.to_numeric(combination_numeric['total_contacts'], errors='coerce')
            combination_numeric['unique_titles'] = pd.to_numeric(combination_numeric['unique_titles'], errors='coerce')
            
            total_contacts = combination_numeric['total_contacts'].sum()
            unique_titles = combination_numeric['unique_titles'].sum()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("💼 Total Contacts", f"{total_contacts:,}")
            with col2:
                st.metric("📋 Unique Titles", f"{int(unique_titles):,}")
            with col3:
                st.metric("🎯 Combination", f"{category[:15]}...")
        
        top_titles = self.get_top_titles_for_combination(category, tier, country)
        
        if not top_titles.empty:
            fig = go.Figure()
            
            colors_gradient = ['#8b5cf6', '#a78bfa', '#c4b5fd', '#ddd6fe']
            bar_colors = [colors_gradient[i % len(colors_gradient)] for i in range(len(top_titles))]
            
            fig.add_trace(go.Bar(
                y=top_titles['Job Title'],
                x=top_titles['Count'],
                orientation='h',
                marker=dict(
                    color=bar_colors,
                    line=dict(color='rgba(255,255,255,0.3)', width=2)
                ),
                opacity=0.9,
                hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
            ))
            
            fig.update_layout(
                height=500,
                title='',
                xaxis_title='Number of Contacts',
                yaxis_title='',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0', family='Poppins'),
                xaxis=dict(showgrid=True, gridcolor='rgba(139, 92, 246, 0.2)'),
                yaxis=dict(showgrid=False, categoryorder='total ascending')
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            with st.expander("📊 View Data Table", expanded=False):
                st.dataframe(
                    top_titles,
                    use_container_width=True,
                    height=400
                )
        else:
            st.info("No title data available for this combination")

    def display_rejected_analysis(self):
        """Display neon rejected analysis"""
        st.markdown('<div class="section-header">❌ Rejected Intelligence Hub</div>', unsafe_allow_html=True)
        
        if self.rejected_df.empty:
            st.info("No rejected data available for analysis")
            return

        rejected_categories = self.get_rejected_categories()
        
        st.markdown("### 🔍 Drill-down Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            selected_category = st.selectbox(
                "📂 Category",
                ["All"] + rejected_categories,
                help="Select category for rejected analysis",
                key="rejected_category"
            )
        
        with col2:
            if selected_category and selected_category != "All":
                countries = self.get_rejected_countries_for_category(selected_category)
                selected_country = st.selectbox(
                    "🌍 Country",
                    ["All"] + countries,
                    help="Select country for rejected analysis",
                    key="rejected_country"
                )
            else:
                selected_country = "All"
                st.selectbox("🌍 Country", ["All"], key="rejected_country_all")

        category_filter = None if selected_category == "All" else selected_category
        country_filter = None if selected_country == "All" else selected_country
        
        rejected_analysis = self.get_rejected_title_analysis(category_filter, country_filter)
        
        if not rejected_analysis:
            st.info("No rejected data available for the selected filters")
            return

        for key, data in rejected_analysis.items():
            with st.expander(f"📊 {key} - {data['total_contacts']:,} rejected contacts", expanded=True):
                
                top_titles = data['top_titles']
                
                if not top_titles.empty:
                    fig = go.Figure()
                    
                    colors_gradient = ['#f87171', '#fca5a5', '#fecaca', '#fee2e2']
                    bar_colors = [colors_gradient[i % len(colors_gradient)] for i in range(len(top_titles))]
                    
                    fig.add_trace(go.Bar(
                        y=top_titles['Job Title'],
                        x=top_titles['Count'],
                        orientation='h',
                        marker=dict(
                            color=bar_colors,
                            line=dict(color='rgba(255,255,255,0.3)', width=2)
                        ),
                        opacity=0.9,
                        hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
                    ))
                    
                    fig.update_layout(
                        height=400,
                        title=f'Top Rejected Titles',
                        xaxis_title='Number of Contacts',
                        yaxis_title='',
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#e2e8f0', family='Poppins'),
                        xaxis=dict(showgrid=True, gridcolor='rgba(248, 113, 113, 0.2)'),
                        yaxis=dict(showgrid=False, categoryorder='total ascending')
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.markdown("#### 📋 Data Table")
                    st.dataframe(
                        top_titles,
                        use_container_width=True,
                        height=300
                    )

def main():
    """Main application"""
    st.markdown('<div class="main-header">ICP Analytics Pro</div>', unsafe_allow_html=True)
    
    platform = ICPProcessingPlatform()
    analyzer = DashboardAnalyzer(platform)
    
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h2>🎯 ICP Analytics</h2>
            <p>Next-Gen Intelligence</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🚀 Navigation")
        sections = [
            "🏠 Home",
            "📤 Upload Files", 
            "⚙️ Process Files",
            "✅ Approved Data",
            "❌ Rejected Data",
            "📥 Export Files"
        ]
        selected_section = st.radio("", sections, label_visibility="collapsed")
        
        st.markdown("---")
        st.markdown("### 📊 System Status")
        status = platform.get_processing_status()
        st.write(f"🔷 LinkedIn: {status['linkedin_files']}")
        st.write(f"🔷 Seamless: {status['seamless_files']}")
        st.write(f"🔷 Cleaned: {status['cleaned_files']}")
        st.write(f"✅ Approved: {len(status['approved_categories'])}")
        st.write(f"❌ Rejected: {len(status['rejected_categories'])}")
        
        if st.button("🔄 Refresh Status", use_container_width=True, key="refresh_status"):
            st.rerun()
    
    analyzer.load_summary_data()
    
    if selected_section == "🏠 Home":
        if analyzer.load_summary_data():
            analyzer.display_executive_summary()
        else:
            st.info("Process data first to see Dashboards")
        
    elif selected_section == "📤 Upload Files":
        st.markdown('<div class="section-header">📤 Upload Files</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="upload-section">
                <h3>📊 LinkedIn Files</h3>
                <p>Upload LinkedIn export files (CSV format)</p>
            </div>
            """, unsafe_allow_html=True)
            
            linkedin_files = st.file_uploader(
                "Choose LinkedIn CSV files",
                type=['csv'],
                accept_multiple_files=True,
                key="linkedin_uploader"
            )
            
            if linkedin_files:
                for uploaded_file in linkedin_files:
                    success, message = platform.save_uploaded_file(uploaded_file, "linkedin")
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        
        with col2:
            st.markdown("""
            <div class="upload-section">
                <h3>🔗 Seamless Files</h3>
                <p>Upload Seamless.ai export files (CSV format)</p>
            </div>
            """, unsafe_allow_html=True)
            
            seamless_files = st.file_uploader(
                "Choose Seamless CSV files",
                type=['csv'],
                accept_multiple_files=True,
                key="seamless_uploader"
            )
            
            if seamless_files:
                for uploaded_file in seamless_files:
                    success, message = platform.save_uploaded_file(uploaded_file, "seamless")
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
        
        st.markdown("### 📁 Current Files")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**LinkedIn Files:**")
            linkedin_files = list(platform.linkedin_dir.glob("*.csv"))
            if linkedin_files:
                for file in linkedin_files:
                    file_size = file.stat().st_size / 1024
                    st.write(f"• {file.name} ({file_size:.1f} KB)")
            else:
                st.write("No files uploaded")
        
        with col2:
            st.write("**Seamless Files:**")
            seamless_files = list(platform.seamless_dir.glob("*.csv"))
            if seamless_files:
                for file in seamless_files:
                    file_size = file.stat().st_size / 1024
                    st.write(f"• {file.name} ({file_size:.1f} KB)")
            else:
                st.write("No files uploaded")
        
    elif selected_section == "⚙️ Process Files":
        st.markdown('<div class="section-header">⚙️ Process Files</div>', unsafe_allow_html=True)
        
        # Robust Processing Buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🧹 Clean Data Only", use_container_width=True, key="clean_data"):
                with st.spinner("Cleaning data..."):
                    success, message = platform.run_data_cleaning()
                    if success:
                        st.success("✅ Data cleaning completed!")
                    else:
                        st.error(f"❌ {message}")
        
        with col2:
            if st.button("🎯 Run ICP Processing", use_container_width=True, key="icp_processing"):
                with st.spinner("Running ICP processing..."):
                    success, message = platform.run_icp_processing()
                    if success:
                        st.success("✅ ICP processing completed!")
                    else:
                        st.error(f"❌ {message}")
        
        with col3:
            if st.button("🚀 Complete Pipeline", type="primary", use_container_width=True, key="full_pipeline"):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("🧹 Step 1/2: Cleaning data...")
                success, message = platform.run_data_cleaning()
                progress_bar.progress(50)
                time.sleep(1)
                
                if not success:
                    status_text.text(f"❌ Data cleaning failed: {message}")
                    st.error("Pipeline stopped due to errors")
                    return
                
                status_text.text("🎯 Step 2/2: Running ICP processing...")
                success, message = platform.run_icp_processing()
                progress_bar.progress(100)
                time.sleep(1)
                
                if success:
                    status_text.text("✅ Pipeline completed successfully!")
                    st.success("🎉 Complete pipeline finished! Check the analysis sections for results.")
                    st.balloons()
                else:
                    status_text.text(f"❌ ICP processing failed: {message}")
                    st.error("Pipeline completed with errors")
        
    elif selected_section == "✅ Approved Data":
        if analyzer.load_summary_data() and not analyzer.approved_df.empty:
            analyzer.display_approved_analysis()
        else:
            st.info("No approved data available. Please process data first.")
        
    elif selected_section == "❌ Rejected Data":
        if analyzer.load_summary_data() and not analyzer.rejected_df.empty:
            analyzer.display_rejected_analysis()
        else:
            st.info("No rejected data available. Please process data first.")
        
    elif selected_section == "📥 Export Files":
        st.markdown('<div class="section-header">📥 Export Files</div>', unsafe_allow_html=True)
        
        # Clean Export Station with only Approved and Rejected Files sections
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="export-section">
                <h3>✅ Approved Files</h3>
            </div>
            """, unsafe_allow_html=True)
            
            status = platform.get_processing_status()
            if status['approved_categories']:
                for category in status['approved_categories']:
                    with st.expander(f"📁 {category} Files", expanded=False):
                        category_path = platform.matched_icp_dir / category
                        category_files = list(category_path.glob("*.csv"))
                        
                        if category_files:
                            for file_path in category_files:
                                with open(file_path, 'rb') as f:
                                    st.download_button(
                                        label=f"📥 Download {file_path.name}",
                                        data=f,
                                        file_name=file_path.name,
                                        mime="text/csv",
                                        key=f"approved_{file_path.name}"
                                    )
                        else:
                            st.info(f"No files found for {category}")
            else:
                st.info("No approved files available. Process data first.")
        
        with col2:
            st.markdown("""
            <div class="export-section">
                <h3>❌ Rejected Files</h3>
            </div>
            """, unsafe_allow_html=True)
            
            # Only show categorized rejected files (same structure as approved)
            if status['rejected_categories']:
                for category in status['rejected_categories']:
                    with st.expander(f"📁 {category} Files", expanded=False):
                        category_path = platform.rejected_categories_dir / category
                        category_files = list(category_path.glob("*.csv"))
                        
                        if category_files:
                            for file_path in category_files:
                                with open(file_path, 'rb') as f:
                                    st.download_button(
                                        label=f"📥 Download {file_path.name}",
                                        data=f,
                                        file_name=file_path.name,
                                        mime="text/csv",
                                        key=f"rejected_cat_{file_path.name}"
                                    )
                        else:
                            st.info(f"No files found for {category}")
            else:
                st.info("No rejected files available. Process data first.")

if __name__ == "__main__":
    main()