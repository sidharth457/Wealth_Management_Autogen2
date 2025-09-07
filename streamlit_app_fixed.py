"""
Streamlit App for Multi-Agent Wealth Management System
Deployment-ready version with robust import handling
"""

import streamlit as st
import pandas as pd
import json
import time
import os
import sys
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Robust import handling for deployment environments
def safe_import():
    """Safely import modules with fallback for deployment environments"""
    
    # Add current directory and common paths to Python path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    paths_to_add = [
        current_dir,
        os.path.join(current_dir, '..'),
        os.getcwd(),
        '/mount/src/wealth_management',  # Streamlit Cloud path
        '/app',  # Common Docker path
    ]
    
    for path in paths_to_add:
        if os.path.exists(path) and path not in sys.path:
            sys.path.insert(0, path)
    
    # Try to import OrchestrationAgent
    orchestration_available = False
    orchestration_agent = None
    
    try:
        from autogen_agents.orchestration_agent import OrchestrationAgent
        orchestration_available = True
        orchestration_agent = OrchestrationAgent
    except (ImportError, ModuleNotFoundError):
        orchestration_available = False
        orchestration_agent = None
    
    # Try to import config
    try:
        import config
        data_file = getattr(config, 'DATA_FILE', 'Agent1_fixed (1).csv')
    except (ImportError, ModuleNotFoundError):
        data_file = 'Agent1_fixed (1).csv'
        config = None
    
    # Try to import GeminiClient
    try:
        from gemini_client import GeminiClient
        gemini_client = GeminiClient
    except (ImportError, ModuleNotFoundError):
        gemini_client = None
    
    return orchestration_available, orchestration_agent, config, gemini_client, data_file

# Initialize imports
ORCHESTRATION_AVAILABLE, OrchestrationAgent, config, GeminiClient, DATA_FILE = safe_import()

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Wealth Management",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_client_data():
    """Load the client data from CSV"""
    try:
        csv_file = DATA_FILE
        if not os.path.exists(csv_file):
            st.error(f"CSV file not found: {csv_file}")
            return None
        
        df = pd.read_csv(csv_file)
        
        # Extract client profile information
        client_profile = {
            "name": df.iloc[0].get("profile__name", "Demo Client"),
            "age": df.iloc[0].get("profile__age", "35"),
            "marital_status": df.iloc[0].get("profile__marital_status", "Married"),
            "income": df.iloc[0].get("employment__salary_gross_annual", 150000),
            "location": f"{df.iloc[0].get('profile__residency__city', 'San Francisco')}, {df.iloc[0].get('profile__residency__state', 'CA')}"
        }
        
        return df, client_profile
    except Exception as e:
        st.error(f"Error loading CSV data: {str(e)}")
        # Return demo data
        demo_profile = {
            "name": "Demo Client",
            "age": "35",
            "marital_status": "Married", 
            "income": 150000,
            "location": "San Francisco, CA"
        }
        return None, demo_profile

def display_client_profile(client_profile):
    """Display client profile information"""
    st.markdown("### 👤 Client Profile")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Name", client_profile["name"])
    with col2:
        st.metric("Age", client_profile["age"])
    with col3:
        st.metric("Marital Status", client_profile["marital_status"])
    with col4:
        st.metric("Location", client_profile["location"])
    
    if client_profile["income"]:
        st.metric("Annual Income", f"${client_profile['income']:,}")

def display_financial_charts():
    """Display financial analysis charts"""
    st.markdown("### 📊 Financial Analysis")
    
    # Create columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 💰 Investment Allocation")
        investment_data = {
            "Category": ["401k", "Taxable", "Roth IRA", "529 Plan", "HSA"],
            "Amount": [118000, 51500, 29500, 7800, 6800],
        }
        
        df_investment = pd.DataFrame(investment_data)
        fig_investment = px.pie(df_investment, values="Amount", names="Category", 
                              title="Investment Allocation",
                              color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'])
        fig_investment.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_investment, use_container_width=True)
    
    with col2:
        st.markdown("##### 🎯 Financial Goal Progress")
        goal_data = {
            "Goals": ["Emergency Fund", "Retirement", "Kitchen Renovation", "College Fund", "Annual Travel"],
            "Progress": [73.6, 6.6, 0.0, 5.2, 100.0]
        }
        
        df_goals = pd.DataFrame(goal_data)
        fig_goals = px.bar(df_goals, x="Progress", y="Goals", 
                          orientation='h', title="Goal Progress (%)",
                          color="Progress", color_continuous_scale="Viridis")
        st.plotly_chart(fig_goals, use_container_width=True)
    
    # Net Worth Chart
    st.markdown("##### 📊 Net Worth Breakdown")
    waterfall_data = {
        "Category": ["Total Assets", "Mortgage", "Auto Loan", "Student Loan", "Net Worth"],
        "Amount": [1017000, -588000, -21000, -12000, 398000],
    }
    
    df_waterfall = pd.DataFrame(waterfall_data)
    colors = ['green' if x > 0 else 'red' for x in df_waterfall['Amount']]
    fig_waterfall = px.bar(df_waterfall, x="Category", y="Amount", 
                          title="Net Worth Analysis",
                          color=colors, color_discrete_map={"green": "#2ca02c", "red": "#d62728"})
    st.plotly_chart(fig_waterfall, use_container_width=True)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">💰 Multi-Agent Wealth Management System</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 System Status")
        
        # Check AutoGen availability
        if ORCHESTRATION_AVAILABLE:
            st.success("✅ AutoGen Agents: Available")
        else:
            st.warning("⚠️ AutoGen Agents: Demo Mode")
            st.info("Running with sample data")
        
        # Check environment
        try:
            from dotenv import load_dotenv
            load_dotenv()
            
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key and api_key != "your_gemini_api_key_here":
                st.success("✅ Gemini API Key: Configured")
            else:
                st.warning("⚠️ Gemini API Key: Demo Mode")
        except Exception:
            st.warning("⚠️ Environment: Demo Mode")
        
        st.markdown("### 📊 Data Source")
        if os.path.exists(DATA_FILE):
            st.success(f"✅ CSV File: Found")
            file_size = os.path.getsize(DATA_FILE) / 1024
            st.info(f"Size: {file_size:.1f} KB")
        else:
            st.warning("⚠️ CSV File: Using Demo Data")
    
    # Main content
    try:
        # Load client data
        data_result = load_client_data()
        
        if data_result[0] is not None:
            df, client_profile = data_result
            # Display client profile
            display_client_profile(client_profile)
            
            # Data preview
            with st.expander("📋 Raw Data Preview"):
                st.dataframe(df.head(10))
                st.info(f"Total rows: {len(df)}")
        else:
            _, client_profile = data_result
            display_client_profile(client_profile)
            st.info("Running with demo client profile")
        
        # Analysis section
        st.markdown("---")
        display_financial_charts()
        
        # Analysis status
        st.markdown("### 🔍 Analysis Status")
        if ORCHESTRATION_AVAILABLE:
            st.info("🚀 Ready for real-time analysis with AutoGen agents")
            if st.button("Start Analysis", type="primary"):
                st.success("Analysis would start here with full agent orchestration")
        else:
            st.info("📊 Demo mode - showing sample financial analysis")
            st.markdown("""
            **Available Features in Demo Mode:**
            - Client profile display
            - Sample financial charts
            - Investment allocation visualization
            - Goal progress tracking
            - Net worth analysis
            
            **For Full Features:**
            - Ensure all dependencies are installed
            - Configure API keys
            - Run in proper environment
            """)
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Running in minimal demo mode")

if __name__ == "__main__":
    main()
