"""
ICP Processing Platform - Modern Clean Theme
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

# Modern Clean Theme CSS
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Main Theme - Clean Dark */
    .main {
        background: #0f1116;
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: #0f1116;
    }
    
    /* Clean Header - Adjusted positioning */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        text-align: center;
        margin-bottom: 1.5rem;  /* Increased to push metrics down */
        padding: 0.5rem;
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        border-radius: 12px;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #ffffff;
        margin: 0.5rem 0 0.25rem 0;
        padding: 0.25rem 0;
        border-bottom: 2px solid #334155;
        font-family: 'Inter', sans-serif;
    }
    
    /* Clean Metric Cards - SPECIFIC ADJUSTMENTS FOR EXECUTIVE DASHBOARD */
    .metric-card {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        color: #e2e8f0;
        text-align: center;
        border: 1px solid #334155;
        transition: all 0.3s ease;
        margin: 0.75rem 0;  /* Added vertical margin to center them */
    }
    
    /* Specific targeting for the executive dashboard metrics */
    .element-container:has(.metric-card) {
        margin-top: 1.5rem !important;
        margin-bottom: 1.5rem !important;
    }
    
    /* Target the specific container that holds the 4 metric columns */
    .row-widget.stColumns {
        margin: 2rem 0 !important;  /* This centers the 4 blocks vertically */
        padding: 1rem 0 !important;
    }
    
    .metric-card:hover {
        border-color: #6366f1;
        transform: translateY(-2px);
    }
    
    .metric-card h3 {
        font-size: 0.85rem;
        font-weight: 500;
        color: #94a3b8;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    .metric-card h2 {
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
        color: #f1f5f9;
        font-family: 'Inter', sans-serif;
    }
    
    .trend-positive {
        color: #10b981;
    }
    
    .trend-negative {
        color: #ef4444;
    }
    
    /* Clean Buttons */
    .stButton button {
        background: #3b82f6;
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 500;
        font-size: 0.9rem;
        transition: all 0.3s ease;
        width: 100%;
        margin: 0.25rem 0;
    }
    
    .stButton button:hover {
        background: #2563eb;
        transform: translateY(-1px);
    }
    
    /* Primary Button */
    .primary-button {
        background: #6366f1 !important;
    }
    
    .primary-button:hover {
        background: #4f46e5 !important;
    }
    
    /* Success Button */
    .success-button {
        background: #10b981 !important;
    }
    
    .success-button:hover {
        background: #059669 !important;
    }
    
    /* Sidebar - Clean */
    .sidebar-header {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        padding: 1.5rem;
        border-radius: 0 0 12px 12px;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    .sidebar-header h2 {
        color: white;
        font-size: 1.3rem;
        font-weight: 600;
        margin: 0;
        font-family: 'Inter', sans-serif;
    }
    
    /* Navigation Pills */
    .stRadio > div {
        flex-direction: column;
        gap: 0.5rem;
    }
    
    .stRadio > div > label {
        background: #1e293b !important;
        border: 1px solid #334155 !important;
        border-radius: 8px !important;
        padding: 0.75rem !important;
        color: #94a3b8 !important;
        transition: all 0.3s ease !important;
        margin-bottom: 0.25rem !important;
        font-weight: 500 !important;
    }
    
    .stRadio > div > label:hover {
        border-color: #6366f1 !important;
        color: #f1f5f9 !important;
    }
    
    .stRadio > div > label[data-baseweb="radio"]:first-child {
        background: #6366f1 !important;
        color: white !important;
        border: none !important;
    }
    
    /* Upload Sections */
    .upload-section {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #334155;
        margin: 1rem 0;
        transition: all 0.3s ease;
    }
    
    .upload-section:hover {
        border-color: #6366f1;
    }
    
    /* Dataframes */
    .dataframe {
        background: #1e293b !important;
        border-radius: 8px !important;
        border: 1px solid #334155 !important;
        color: #e2e8f0 !important;
    }
    
    /* Progress bars */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
    }
    
    /* Chart container */
    .chart-container {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #334155;
        margin-bottom: 1.5rem;
    }
    
    /* Horizontal Navigation */
    .horizontal-nav {
        background: #1e293b;
        padding: 0.75rem 1rem;
        border-radius: 12px;
        margin-bottom: 0.5rem;
        border: 1px solid #334155;
        display: flex;
        gap: 0.5rem;
    }
    
    .nav-button {
        background: transparent;
        border: none;
        color: #94a3b8;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        cursor: pointer;
        transition: all 0.3s ease;
        font-weight: 500;
        flex: 1;
        text-align: center;
    }
    
    .nav-button:hover {
        background: #334155;
        color: #f1f5f9;
    }
    
    .nav-button.active {
        background: #6366f1;
        color: white;
    }
    
    /* Status items */
    .status-item {
        background: #1e293b;
        padding: 0.75rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #334155;
        font-size: 0.9rem;
    }
    
    /* Combination header */
    .combination-header {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        text-align: center;
        border: 1px solid #334155;
    }
    
    .combination-header h2 {
        color: white;
        margin: 0;
        font-size: 1.3rem;
    }
    
    /* Export sections */
    .export-section {
        background: #1e293b;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border: 1px solid #334155;
    }
    
    /* Dashboard grid */
    .dashboard-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1e293b;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #6366f1;
        border-radius: 3px;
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
    
    def reset_all_data(self):
        """Reset all data by clearing all directories"""
        try:
            directories_to_clear = [
                self.linkedin_dir,
                self.seamless_dir,
                self.cleaned_dir,
                self.output_dir
            ]
            
            for directory in directories_to_clear:
                if directory.exists():
                    # Remove all files and subdirectories
                    for item in directory.iterdir():
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
            
            # Recreate directories
            self._create_directories()
            
            return True, "✅ All data has been reset successfully"
            
        except Exception as e:
            return False, f"❌ Error resetting data: {str(e)}"
    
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

    def get_top_titles_for_combination(self, category, tier, country, limit=20):
        """Get top titles for a specific category, tier, and country combination"""
        category_files_data = self.platform.get_approved_files_by_category(category)
        
        if category_files_data.empty:
            return pd.DataFrame()
        
        # Apply filters
        filtered_data = category_files_data[
            (category_files_data['category'] == category) &
            (category_files_data['icp_tier'] == tier)
        ]
        
        # Apply country filter (check both country and normalized_region columns)
        country_filter = (
            filtered_data['country'].str.contains(country, case=False, na=False) |
            filtered_data.get('normalized_region', '').str.contains(country, case=False, na=False)
        )
        filtered_data = filtered_data[country_filter]
        
        if filtered_data.empty or 'title' not in filtered_data.columns:
            return pd.DataFrame()
        
        # Get top titles with limit - THIS ENSURES ONLY TOP 20 FOR CHART
        title_counts = filtered_data['title'].value_counts().head(limit).reset_index()
        title_counts.columns = ['Job Title', 'Count']
        
        return title_counts

    def get_all_titles_for_combination(self, category, tier, country):
        """Get ALL titles for a specific category, tier, and country combination"""
        return self.get_top_titles_for_combination(category, tier, country, limit=None)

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

    def get_rejected_title_analysis(self, category=None, country=None, limit=20):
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
                if limit:
                    top_titles = rejected_data['title'].value_counts().head(limit).reset_index()
                else:
                    top_titles = rejected_data['title'].value_counts().reset_index()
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
                            if limit:
                                top_titles = country_data['title'].value_counts().head(limit).reset_index()
                            else:
                                top_titles = country_data['title'].value_counts().reset_index()
                            top_titles.columns = ['Job Title', 'Count']
                            analysis_results[country_name] = {
                                'total_contacts': len(country_data),
                                'top_titles': top_titles
                            }
            
            return analysis_results
        except Exception as e:
            st.error(f"Error in rejected title analysis: {str(e)}")
            return {}

    def get_all_rejected_titles(self, category=None, country=None):
        """Get ALL rejected titles without limit"""
        return self.get_rejected_title_analysis(category, country, limit=None)

    def display_executive_summary(self):
        """Display modern executive summary"""
        st.markdown('<div class="section-header">📊 Executive Dashboard</div>', unsafe_allow_html=True)
        
        # Calculate metrics
        total_approved = pd.to_numeric(self.approved_df['total_contacts'], errors='coerce').sum() if not self.approved_df.empty else 0
        total_rejected = pd.to_numeric(self.rejected_df['total_contacts'], errors='coerce').sum() if not self.rejected_df.empty else 0
        total_contacts = total_approved + total_rejected
        approval_rate = (total_approved / total_contacts * 100) if total_contacts > 0 else 0
        
        # Clean metric cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Total Processed</h3>
                <h2>{total_contacts:,}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Approved</h3>
                <h2>{total_approved:,}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Rejected</h3>
                <h2>{total_rejected:,}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <h3>Success Rate</h3>
                <h2>{approval_rate:.1f}%</h2>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Data Overview - Single Pie Chart
        st.markdown("### 📈 Data Overview")
        self.create_data_overview_pie_chart(total_approved, total_rejected)
        
        # Category Charts
        col1, col2 = st.columns(2)
        
        with col1:
            self.create_clean_approved_category_chart()
        
        with col2:
            self.create_clean_rejected_category_chart()

    def create_data_overview_pie_chart(self, total_approved, total_rejected):
        """Create single data overview pie chart"""
        if total_approved == 0 and total_rejected == 0:
            st.info("No data available for visualization")
            return
        
        fig = go.Figure()
        
        fig.add_trace(go.Pie(
            labels=['Approved', 'Rejected'],
            values=[total_approved, total_rejected],
            hole=0.5,
            marker_colors=['#10b981', '#ef4444'],
            textinfo='label+percent+value',
            textposition='inside',
            hoverinfo='label+value+percent',
            textfont=dict(size=14, color='white', family='Inter'),
            marker=dict(line=dict(color='#1e293b', width=2))
        ))
        
        fig.update_layout(
            height=400,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0', family='Inter'),
            annotations=[dict(
                text=f'Total<br>{total_approved + total_rejected:,}',
                x=0.5, y=0.5,
                font=dict(size=16, color='#f1f5f9', family='Inter'),
                showarrow=False
            )],
            margin=dict(t=30, b=30, l=30, r=30)
        )
        
        st.plotly_chart(fig, use_container_width=True)

    def create_clean_approved_category_chart(self):
        """Create clean category performance chart for approved data"""
        if not self.approved_df.empty:
            approved_numeric = self.approved_df.copy()
            approved_numeric['total_contacts'] = pd.to_numeric(approved_numeric['total_contacts'], errors='coerce')
            
            category_performance = approved_numeric.groupby('icp_category')['total_contacts'].sum().sort_values(ascending=True)
            
            fig = go.Figure()
            
            colors = ['#6366f1', '#8b5cf6', '#ec4899', '#10b981', '#3b82f6']
            bar_colors = [colors[i % len(colors)] for i in range(len(category_performance))]
            
            fig.add_trace(go.Bar(
                y=category_performance.index,
                x=category_performance.values,
                orientation='h',
                marker=dict(color=bar_colors),
                opacity=0.8,
                hovertemplate='<b>%{y}</b><br>Contacts: %{x:,}<extra></extra>'
            ))
            
            fig.update_layout(
                height=400,
                title='Approved by Category',
                xaxis_title='Approved Contacts',
                yaxis_title='',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0', family='Inter'),
                xaxis=dict(showgrid=True, gridcolor='#334155'),
                yaxis=dict(showgrid=False)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No approved category data available")

    def create_clean_rejected_category_chart(self):
        """Create clean category performance chart for rejected data"""
        status = self.platform.get_processing_status()
        rejected_categories = status.get("rejected_categories", [])
        
        if not rejected_categories:
            st.info("No rejected category data available")
            return
        
        # Calculate rejected counts by category
        rejected_by_category = {}
        for category in rejected_categories:
            category_data = self.platform.get_rejected_files_by_category(category)
            rejected_by_category[category] = len(category_data) if not category_data.empty else 0
        
        if not any(rejected_by_category.values()):
            st.info("No rejected data available by category")
            return
        
        # Sort categories by count
        sorted_categories = sorted(rejected_by_category.items(), key=lambda x: x[1])
        categories = [item[0] for item in sorted_categories]
        counts = [item[1] for item in sorted_categories]
        
        fig = go.Figure()
        
        colors = ['#ef4444', '#f87171', '#fca5a5', '#fecaca', '#fee2e2']
        bar_colors = [colors[i % len(colors)] for i in range(len(categories))]
        
        fig.add_trace(go.Bar(
            y=categories,
            x=counts,
            orientation='h',
            marker=dict(color=bar_colors),
            opacity=0.8,
            hovertemplate='<b>%{y}</b><br>Rejected: %{x:,}<extra></extra>'
        ))
        
        fig.update_layout(
            height=400,
            title='Rejected by Category',
            xaxis_title='Rejected Contacts',
            yaxis_title='',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0', family='Inter'),
            xaxis=dict(showgrid=True, gridcolor='#334155'),
            yaxis=dict(showgrid=False)
        )
        
        st.plotly_chart(fig, use_container_width=True)


    def display_approved_analysis(self):
        """Display approved analysis with simplified tier dashboard"""
        st.markdown('<div class="section-header">✅ Approved Analysis</div>', unsafe_allow_html=True)
        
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
        
        # Summary Metrics
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Approved Contacts", f"{int(total_approved):,}")
        col2.metric("Categories", len(categories))
        col3.metric("Unique Titles", f"{approved_numeric['unique_titles'].astype(float).sum():,}")
        col4.metric("Country Coverage", f"{approved_numeric['country'].nunique():,}")
    
        # SIMPLIFIED DASHBOARD SECTION
        st.markdown("---")
        st.markdown("### 📊 Tier Distribution Dashboard")
        
        # Simple Category Selector
        selected_category = st.selectbox(
            "Select Category",
            ["All Categories"] + categories,
            help="Choose a category to view tier distribution",
            key="simple_dashboard_category"
        )
        
        # Filter data based on category selection
        if selected_category == "All Categories":
            dashboard_data = approved_numeric
            title_suffix = "All Categories"
        else:
            dashboard_data = approved_numeric[approved_numeric['icp_category'] == selected_category]
            title_suffix = selected_category
        
        # Display tier distribution
        self.display_simple_tier_distribution(dashboard_data, title_suffix)
        
        # EXISTING DRILL-DOWN ANALYSIS
        st.markdown("---")
        st.markdown("### 🔍 Drill-down Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            selected_drill_category = st.selectbox(
                "Category",
                categories,
                help="Select ICP category",
                key="approved_category"
            )
        
        with col2:
            if selected_drill_category:
                tiers = self.get_tiers_for_category(selected_drill_category)
                selected_tier = st.selectbox(
                    "Tier",
                    tiers,
                    help="Select tier level",
                    key="approved_tier"
                )
            else:
                selected_tier = None
                st.selectbox("Tier", [], key="approved_tier_empty")
        
        with col3:
            if selected_drill_category and selected_tier:
                countries = self.get_countries_for_category_tier(selected_drill_category, selected_tier)
                selected_country = st.selectbox(
                    "Country",
                    countries,
                    help="Select country/region",
                    key="approved_country"
                )
            else:
                selected_country = None
                st.selectbox("Country", [], key="approved_country_empty")
    
        if selected_drill_category and selected_tier and selected_country:
            self.display_combination_dashboard(selected_drill_category, selected_tier, selected_country)
        else:
            st.info("Select a Category, Tier, and Country to view detailed analysis")
    
    def display_simple_tier_distribution(self, data, title_suffix):
        """Display simple tier distribution bar chart"""
        if data.empty:
            st.info("No data available for the selected category")
            return
        
        # Calculate tier totals
        tier_totals = data.groupby('icp_tier')['total_contacts'].sum().sort_values(ascending=False)
        
        if tier_totals.empty:
            st.info("No tier data available")
            return
        
        # Create simple bar chart
        fig = go.Figure()
        
        # Color scheme based on number of tiers
        colors = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6']
        
        fig.add_trace(go.Bar(
            x=tier_totals.index,
            y=tier_totals.values,
            marker_color=colors[:len(tier_totals)],
            opacity=0.8,
            hovertemplate='<b>%{x}</b><br>Contacts: %{y:,}<extra></extra>',
            text=tier_totals.values,
            texttemplate='%{text:,}',
            textposition='auto'
        ))
        
        total_contacts = tier_totals.sum()
        
        fig.update_layout(
            height=400,
            title=f"Approved Contacts by Tier - {title_suffix}<br><sub>Total: {total_contacts:,} contacts</sub>",
            xaxis_title="Tier",
            yaxis_title="Approved Contacts",
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#e2e8f0', family='Inter'),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='#334155'),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show tier breakdown as metrics
        st.markdown("#### Tier Breakdown")
        cols = st.columns(len(tier_totals))
        
        for i, (tier, count) in enumerate(tier_totals.items()):
            with cols[i]:
                percentage = (count / total_contacts * 100) if total_contacts > 0 else 0
                st.metric(
                    label=f"Tier {tier}",
                    value=f"{int(count):,}",
                    delta=f"{percentage:.1f}%"
                )    


    def display_combination_dashboard(self, category, tier, country):
        """Display combination dashboard"""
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
                st.metric("Total Contacts", f"{total_contacts:,}")
            with col2:
                st.metric("Unique Titles", f"{int(unique_titles):,}")
            with col3:
                st.metric("Combination", f"{category[:15]}...")
        
        # Show top 20 titles in chart - THIS IS NOW CORRECTLY LIMITED TO 20
        top_titles = self.get_top_titles_for_combination(category, tier, country, limit=20)
        
        if not top_titles.empty:
            # Create the bar chart with top 20 titles
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                y=top_titles['Job Title'],
                x=top_titles['Count'],
                orientation='h',
                marker=dict(color='#6366f1', opacity=0.8),
                hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
            ))
            
            fig.update_layout(
                height=500,
                title='Top 20 Job Titles',  # Added title to clarify
                xaxis_title='Number of Contacts',
                yaxis_title='',
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#e2e8f0', family='Inter'),
                xaxis=dict(showgrid=True, gridcolor='#334155'),
                yaxis=dict(showgrid=False, categoryorder='total ascending')
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Show ALL titles in the data table (collapsed by default)
            all_titles = self.get_all_titles_for_combination(category, tier, country)
            with st.expander("📋 View Complete Data Table", expanded=False):
                st.dataframe(
                    all_titles,
                    use_container_width=True,
                    height=400
                )
        else:
            st.info("No title data available for this combination")

    def display_rejected_analysis(self):
        """Display rejected analysis"""
        st.markdown('<div class="section-header">❌ Rejected Analysis</div>', unsafe_allow_html=True)
        
        if self.rejected_df.empty:
            st.info("No rejected data available for analysis")
            return

        rejected_categories = self.get_rejected_categories()
        
        st.markdown("### 🔍 Drill-down Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            selected_category = st.selectbox(
                "Category",
                ["All"] + rejected_categories,
                help="Select category for rejected analysis",
                key="rejected_category"
            )
        
        with col2:
            if selected_category and selected_category != "All":
                countries = self.get_rejected_countries_for_category(selected_category)
                selected_country = st.selectbox(
                    "Country",
                    ["All"] + countries,
                    help="Select country for rejected analysis",
                    key="rejected_country"
                )
            else:
                selected_country = "All"
                st.selectbox("Country", ["All"], key="rejected_country_all")

        category_filter = None if selected_category == "All" else selected_category
        country_filter = None if selected_country == "All" else selected_country
        
        # Show top 20 in charts
        rejected_analysis = self.get_rejected_title_analysis(category_filter, country_filter, limit=20)
        
        if not rejected_analysis:
            st.info("No rejected data available for the selected filters")
            return

        for key, data in rejected_analysis.items():
            with st.expander(f"📊 {key} - {data['total_contacts']:,} rejected contacts", expanded=True):
                
                top_titles = data['top_titles']
                
                if not top_titles.empty:
                    fig = go.Figure()
                    
                    fig.add_trace(go.Bar(
                        y=top_titles['Job Title'],
                        x=top_titles['Count'],
                        orientation='h',
                        marker=dict(color='#ef4444', opacity=0.7),
                        hovertemplate='<b>%{y}</b><br>Count: %{x}<extra></extra>'
                    ))
                    
                    fig.update_layout(
                        height=500,
                        title=f'Top 20 Rejected Titles',
                        xaxis_title='Number of Contacts',
                        yaxis_title='',
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='#e2e8f0', family='Inter'),
                        xaxis=dict(showgrid=True, gridcolor='#334155'),
                        yaxis=dict(showgrid=False, categoryorder='total ascending')
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Show ALL titles in the data table (collapsed by default)
                    all_rejected_titles = self.get_all_rejected_titles(category_filter, country_filter)
                    if key in all_rejected_titles:
                        with st.expander("📋 View Complete Data Table", expanded=False):
                            st.dataframe(
                                all_rejected_titles[key]['top_titles'],
                                use_container_width=True,
                                height=400
                            )

def main():
    """Main application"""
    # Initialize session state for navigation
    if 'current_section' not in st.session_state:
        st.session_state.current_section = "home"
    
    st.markdown('<div class="main-header">ICP Analytics Pro</div>', unsafe_allow_html=True)
    
    platform = ICPProcessingPlatform()
    analyzer = DashboardAnalyzer(platform)
    
    # Horizontal Navigation Bar with proper session state handling
    st.markdown('<div class="horizontal-nav">', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        if st.button("🏠 Dashboard", use_container_width=True, type="primary" if st.session_state.current_section == "home" else "secondary"):
            st.session_state.current_section = "home"
            st.rerun()
    
    with col2:
        if st.button("📤 Upload & Process", use_container_width=True, type="primary" if st.session_state.current_section == "upload_process" else "secondary"):
            st.session_state.current_section = "upload_process"
            st.rerun()
    
    with col3:
        if st.button("✅ Approved Data", use_container_width=True, type="primary" if st.session_state.current_section == "approved" else "secondary"):
            st.session_state.current_section = "approved"
            st.rerun()
    
    with col4:
        if st.button("❌ Rejected Data", use_container_width=True, type="primary" if st.session_state.current_section == "rejected" else "secondary"):
            st.session_state.current_section = "rejected"
            st.rerun()
    
    with col5:
        if st.button("📥 Export Files", use_container_width=True, type="primary" if st.session_state.current_section == "export" else "secondary"):
            st.session_state.current_section = "export"
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Left Sidebar with System Status
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h2>🎯 ICP Analytics</h2>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### System Status")
        status = platform.get_processing_status()
        
        st.markdown('<div class="status-item">📊 LinkedIn Files: {}</div>'.format(status['linkedin_files']), unsafe_allow_html=True)
        st.markdown('<div class="status-item">🔗 Seamless Files: {}</div>'.format(status['seamless_files']), unsafe_allow_html=True)
        st.markdown('<div class="status-item">🧹 Cleaned Files: {}</div>'.format(status['cleaned_files']), unsafe_allow_html=True)
        st.markdown('<div class="status-item">✅ Approved Categories: {}</div>'.format(len(status['approved_categories'])), unsafe_allow_html=True)
        st.markdown('<div class="status-item">❌ Rejected Categories: {}</div>'.format(len(status['rejected_categories'])), unsafe_allow_html=True)
        
        # Reset Everything Button Functionality
        if st.button("🔄 Reset Everything", use_container_width=True, key="reset_everything"):
            success, message = platform.reset_all_data()
            if success:
                st.success(message)
                # Clear session state and rerun to reset the UI
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
            else:
                st.error(message)
    
    analyzer.load_summary_data()
    
    # Display the appropriate section based on session state
    if st.session_state.current_section == "home":
        if analyzer.load_summary_data():
            analyzer.display_executive_summary()
        else:
            st.info("Process data first to see Dashboards")
        
    elif st.session_state.current_section == "upload_process":
        st.markdown('<div class="section-header">📤 Upload & Process</div>', unsafe_allow_html=True)
        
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
        
        st.markdown("### Current Files")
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
        
        # Complete Pipeline Button
        st.markdown("---")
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
                # Removed balloons animation
            else:
                status_text.text(f"❌ ICP processing failed: {message}")
                st.error("Pipeline completed with errors")
        
    elif st.session_state.current_section == "approved":
        if analyzer.load_summary_data() and not analyzer.approved_df.empty:
            analyzer.display_approved_analysis()
        else:
            st.info("No approved data available. Please process data first.")
        
    elif st.session_state.current_section == "rejected":
        if analyzer.load_summary_data() and not analyzer.rejected_df.empty:
            analyzer.display_rejected_analysis()
        else:
            st.info("No rejected data available. Please process data first.")
        
    elif st.session_state.current_section == "export":
        st.markdown('<div class="section-header">📥 Export Files</div>', unsafe_allow_html=True)
        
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
