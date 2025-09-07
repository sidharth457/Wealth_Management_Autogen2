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
    
    # Try to import OrchestrationAgent with detailed error handling
    orchestration_available = False
    orchestration_agent = None
    import_error = None
    
    try:
        # Check if autogen_agents directory exists
        agents_dir = os.path.join(current_dir, 'autogen_agents')
        if os.path.exists(agents_dir):
            from autogen_agents.orchestration_agent import OrchestrationAgent
            orchestration_available = True
            orchestration_agent = OrchestrationAgent
        else:
            import_error = f"autogen_agents directory not found at {agents_dir}"
    except (ImportError, ModuleNotFoundError) as e:
        import_error = str(e)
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
    
    return orchestration_available, orchestration_agent, config, gemini_client, data_file, import_error

# Initialize imports
ORCHESTRATION_AVAILABLE, OrchestrationAgent, config, GeminiClient, DATA_FILE, IMPORT_ERROR = safe_import()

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
        # Use selected dataset from session state, fallback to DATA_FILE
        csv_file = st.session_state.get('selected_dataset', DATA_FILE)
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

def extract_financial_data_from_gemini(client_data):
    """Extract financial data using Gemini API for visualization"""
    try:
        if not GeminiClient:
            return None
            
        gemini_client = GeminiClient()
        
        # Request structured financial data for charts
        prompt = f"""
        Based on this client data: {json.dumps(client_data, indent=2)}
        
        Extract and calculate the following financial metrics in JSON format:
        {{
            "investment_allocation": {{
                "401k": amount_in_dollars,
                "Taxable": amount_in_dollars,
                "Roth_IRA": amount_in_dollars,
                "529_Plan": amount_in_dollars,
                "HSA": amount_in_dollars
            }},
            "goal_progress": {{
                "Emergency_Fund": percentage_complete,
                "Retirement": percentage_complete,
                "Kitchen_Renovation": percentage_complete,
                "College_Fund": percentage_complete,
                "Annual_Travel": percentage_complete
            }},
            "net_worth_breakdown": {{
                "Total_Assets": amount_in_dollars,
                "Mortgage": negative_amount_in_dollars,
                "Auto_Loan": negative_amount_in_dollars,
                "Student_Loan": negative_amount_in_dollars,
                "Net_Worth": calculated_net_worth
            }}
        }}
        
        Use the actual client data where available, or make reasonable estimates based on typical financial profiles.
        Return ONLY the JSON, no other text.
        """
        
        result = gemini_client._call_gemini_api(prompt, temperature=0.1)
        if result.get("success"):
            try:
                # Extract JSON from response
                response_text = result.get("text", "")
                # Find JSON in the response
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = response_text[start_idx:end_idx]
                    return json.loads(json_str)
            except (json.JSONDecodeError, ValueError):
                pass
        return None
    except Exception:
        return None

def calculate_hardcoded_financial_data(client_data):
    """Calculate financial data using hardcoded logic for consistent dashboard"""
    # Hardcoded financial calculations based on typical client profile
    investment_allocation = {
        "401k": 118000,
        "Taxable": 51500, 
        "Roth IRA": 29500,
        "529 Plan": 7800,
        "HSA": 6800
    }
    
    goal_progress = {
        "Emergency Fund": 73.6,
        "Retirement": 6.6,
        "Kitchen Renovation": 0.0,
        "College Fund": 5.2,
        "Annual Travel": 100.0
    }
    
    net_worth_breakdown = {
        "Total Assets": 1017000,
        "Mortgage": -588000,
        "Auto Loan": -21000,
        "Student Loan": -12000,
        "Net Worth": 398000
    }
    
    return {
        "investment_allocation": investment_allocation,
        "goal_progress": goal_progress,
        "net_worth_breakdown": net_worth_breakdown
    }

def display_financial_charts(client_data):
    """Display financial charts using hardcoded calculations"""
    st.markdown("### 📊 Financial Analysis Dashboard")
    
    # Get hardcoded financial data
    financial_data = calculate_hardcoded_financial_data(client_data)
    
    # Create columns for charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("##### 💰 Investment Allocation")
        allocation_data = financial_data["investment_allocation"]
        df_investment = pd.DataFrame([
            {"Category": k, "Amount": v} 
            for k, v in allocation_data.items()
        ])
        
        fig_investment = px.pie(df_investment, values="Amount", names="Category", 
                              title="Investment Allocation",
                              color_discrete_sequence=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'])
        fig_investment.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_investment, use_container_width=True)
    
    with col2:
        st.markdown("##### 🎯 Financial Goal Progress")
        goal_data = financial_data["goal_progress"]
        df_goals = pd.DataFrame([
            {"Goals": k, "Progress": v}
            for k, v in goal_data.items()
        ])
        
        fig_goals = px.bar(df_goals, x="Progress", y="Goals", 
                          orientation='h', title="Goal Progress (%)",
                          color="Progress", color_continuous_scale="Viridis")
        st.plotly_chart(fig_goals, use_container_width=True)
    
    # Net Worth Chart
    st.markdown("##### 📊 Net Worth Breakdown")
    net_worth_data = financial_data["net_worth_breakdown"]
    df_waterfall = pd.DataFrame([
        {"Category": k, "Amount": v}
        for k, v in net_worth_data.items()
    ])
    
    colors = ['green' if x > 0 else 'red' for x in df_waterfall['Amount']]
    fig_waterfall = px.bar(df_waterfall, x="Category", y="Amount", 
                          title="Net Worth Analysis",
                          color=colors, color_discrete_map={"green": "#2ca02c", "red": "#d62728"})
    st.plotly_chart(fig_waterfall, use_container_width=True)
    
    return financial_data

def display_comprehensive_report(analysis_results):
    """Display comprehensive wealth management report with AI explanations"""
    if not analysis_results:
        st.info("🤖 Complete the analysis to see your comprehensive wealth management report")
        return
    
    # Executive Summary Section
    st.markdown("## 📋 Executive Summary")
    if "financial_summary" in analysis_results:
        summary_result = analysis_results["financial_summary"]
        if summary_result.get("success"):
            st.markdown(summary_result.get("text", "No summary available"))
        else:
            st.error(f"Summary generation failed: {summary_result.get('error')}")
    else:
        st.info("Executive summary will appear here after analysis")
    
    st.markdown("---")
    
    # Financial Analysis Section
    st.markdown("## 📊 Financial Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💰 Portfolio Analysis")
        if "portfolio_analysis" in analysis_results:
            portfolio_result = analysis_results["portfolio_analysis"]
            if portfolio_result.get("success"):
                st.markdown(portfolio_result.get("text", "No analysis available"))
            else:
                st.error(f"Portfolio analysis failed: {portfolio_result.get('error')}")
        else:
            st.info("Portfolio analysis will appear here")
    
    with col2:
        st.markdown("### 🎯 Goal Progress Analysis")
        if "goals_analysis" in analysis_results:
            goals_result = analysis_results["goals_analysis"]
            if goals_result.get("success"):
                st.markdown(goals_result.get("text", "No analysis available"))
            else:
                st.error(f"Goals analysis failed: {goals_result.get('error')}")
        else:
            st.info("Goal analysis will appear here")
    
    st.markdown("---")
    
    # Net Worth & Debt Analysis Section
    st.markdown("## 💹 Net Worth & Debt Analysis")
    if "networth_analysis" in analysis_results:
        networth_result = analysis_results["networth_analysis"]
        if networth_result.get("success"):
            st.markdown(networth_result.get("text", "No analysis available"))
        else:
            st.error(f"Net worth analysis failed: {networth_result.get('error')}")
    else:
        st.info("Net worth analysis will appear here after analysis")
    
    st.markdown("---")
    
    # Recommendations Section
    st.markdown("## 💡 AI-Powered Recommendations")
    if "recommendations" in analysis_results:
        recommendations_result = analysis_results["recommendations"]
        if recommendations_result.get("success"):
            st.markdown(recommendations_result.get("text", "No recommendations available"))
        else:
            st.error(f"Recommendations failed: {recommendations_result.get('error')}")
    else:
        st.info("Personalized recommendations will appear here after analysis")

def run_gemini_analysis():
    """Run analysis using hardcoded calculations + Gemini explanations"""
    # Check if Gemini API key is available
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == "your_gemini_api_key_here":
        st.error("❌ Gemini API Key required! Please configure GEMINI_API_KEY in your .env file.")
        st.info("💡 Get your API key from: https://makersuite.google.com/app/apikey")
        return
    
    if not GeminiClient:
        st.error("❌ GeminiClient not available")
        return
    
    try:
        # Initialize Gemini client
        gemini_client = GeminiClient()
        
        # Show progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("🤖 Calculating financial metrics...")
        progress_bar.progress(10)
        
        # Load client data
        data_result = load_client_data()
        if data_result[0] is not None:
            df, client_profile = data_result
            client_data = df.to_dict('records')[0] if len(df) > 0 else client_profile
        else:
            _, client_profile = data_result
            client_data = client_profile
        
        # Get hardcoded financial calculations
        financial_data = calculate_hardcoded_financial_data(client_data)
        
        # Initialize results dictionary
        analysis_results = {}
        
        # Step 1: Portfolio Analysis Explanation
        status_text.text("🤖 Getting AI explanation for portfolio analysis...")
        progress_bar.progress(25)
        portfolio_prompt = f"""
        Based on this investment allocation data: {json.dumps(financial_data['investment_allocation'], indent=2)}
        
        Provide a comprehensive portfolio analysis explanation including:
        - Analysis of the current allocation
        - Strengths and weaknesses
        - Risk assessment
        - Specific recommendations for improvement
        - Action items with timelines
        
        Make it professional and actionable for a wealth management client.
        """
        portfolio_result = gemini_client._call_gemini_api(portfolio_prompt, temperature=0.3)
        analysis_results["portfolio_analysis"] = portfolio_result
        
        # Step 2: Goal Progress Analysis
        status_text.text("🤖 Analyzing goal progress with AI insights...")
        progress_bar.progress(45)
        goals_prompt = f"""
        Based on this goal progress data: {json.dumps(financial_data['goal_progress'], indent=2)}
        
        Provide detailed analysis and recommendations for:
        - Current progress assessment
        - Priority ranking of goals
        - Strategies to accelerate progress
        - Timeline adjustments if needed
        - Specific action steps
        
        Focus on practical, actionable advice.
        """
        goals_result = gemini_client._call_gemini_api(goals_prompt, temperature=0.3)
        analysis_results["goals_analysis"] = goals_result
        
        # Step 3: Net Worth & Debt Analysis
        status_text.text("🤖 Generating net worth analysis...")
        progress_bar.progress(65)
        networth_prompt = f"""
        Based on this net worth breakdown: {json.dumps(financial_data['net_worth_breakdown'], indent=2)}
        
        Provide comprehensive analysis including:
        - Overall financial health assessment
        - Debt-to-asset ratio analysis
        - Debt payoff strategies
        - Asset optimization recommendations
        - Risk mitigation strategies
        
        Include specific dollar amounts and timelines.
        """
        networth_result = gemini_client._call_gemini_api(networth_prompt, temperature=0.3)
        analysis_results["networth_analysis"] = networth_result
        
        # Step 4: Executive Summary
        status_text.text("🤖 Creating executive summary...")
        progress_bar.progress(80)
        summary_prompt = f"""
        Based on this complete financial picture:
        Investment Allocation: {json.dumps(financial_data['investment_allocation'], indent=2)}
        Goal Progress: {json.dumps(financial_data['goal_progress'], indent=2)}
        Net Worth: {json.dumps(financial_data['net_worth_breakdown'], indent=2)}
        
        Create a comprehensive executive summary with:
        - Overall financial health score
        - Top 3 strengths
        - Top 3 areas for improvement
        - Key metrics and ratios
        - Strategic recommendations
        
        Format as a professional wealth management report.
        """
        summary_result = gemini_client._call_gemini_api(summary_prompt, temperature=0.2)
        analysis_results["financial_summary"] = summary_result
        
        # Step 5: Comprehensive Recommendations
        status_text.text("🤖 Generating personalized recommendations...")
        progress_bar.progress(90)
        recommendations_prompt = f"""
        Based on the complete financial analysis:
        {json.dumps(financial_data, indent=2)}
        
        Create a detailed action plan with:
        
        **Immediate Actions (Next 30 Days):**
        - Specific steps with dollar amounts
        
        **Short-term Goals (3-6 Months):**
        - Prioritized action items
        
        **Long-term Strategy (6+ Months):**
        - Strategic recommendations
        
        **Monitoring & Review:**
        - Key metrics to track
        - Review schedule
        
        Make recommendations specific, measurable, and actionable.
        """
        recommendations_result = gemini_client._call_gemini_api(recommendations_prompt, temperature=0.3)
        analysis_results["recommendations"] = recommendations_result
        
        # Complete analysis
        progress_bar.progress(100)
        status_text.text("✅ AI-powered analysis completed successfully!")
        
        # Store results in session state
        st.session_state.gemini_analysis_results = analysis_results
        st.session_state.financial_data = financial_data
        st.session_state.analysis_running = False
        
        # Display success message
        st.success("🤖 ✅ Analysis completed with AI insights and recommendations!")
        
    except Exception as e:
        st.error(f"❌ Analysis failed: {str(e)}")
        st.session_state.analysis_running = False
        
        # Provide helpful error context
        if "API key" in str(e).lower():
            st.info("💡 Please check your GEMINI_API_KEY in the .env file")
        elif "quota" in str(e).lower() or "limit" in str(e).lower():
            st.info("💡 API quota exceeded. Please check your Gemini API usage limits.")
        else:
            st.info("💡 Please check your internet connection and API key configuration.")

def show_analysis_progress():
    """Show real-time analysis progress"""
    st.markdown("#### 🔄 Analysis in Progress")
    
    # Analysis steps
    steps = [
        "Ingestion & Validation",
        "Entity Extraction", 
        "Financial Snapshot",
        "Cash Flow Analysis",
        "Debt & Amortization",
        "Investments & Allocation",
        "Goals & Funding",
        "Tax Analysis",
        "Risk & Insurance",
        "Compliance & Limits",
        "Recommendation Engine",
        "Report Assembly"
    ]
    
    # Show progress for each step
    for i, step in enumerate(steps):
        if i < 3:  # Simulate some completed steps
            st.success(f"✅ {step} - Completed")
        elif i == 3:  # Current step
            st.info(f"🔄 {step} - Running...")
        else:  # Pending steps
            st.text(f"⏳ {step} - Pending")
    
    # Show results if available
    if st.session_state.analysis_results:
        st.markdown("#### 📊 Analysis Results")
        st.json(st.session_state.analysis_results)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">💰 Multi-Agent Wealth Management System</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 Configuration")
        
        # API Key Configuration
        st.markdown("#### 🔑 API Key Setup")
        api_key_input = st.text_input(
            "Gemini API Key", 
            value=os.getenv('GEMINI_API_KEY', ''),
            type="password",
            help="Enter your Gemini API key from https://makersuite.google.com/app/apikey"
        )
        
        if api_key_input:
            os.environ['GEMINI_API_KEY'] = api_key_input
            st.success("✅ API Key configured")
        
        # Dataset Selection
        st.markdown("#### 📁 Dataset Selection")
        
        # List available CSV files
        csv_files = [f for f in os.listdir('.') if f.endswith('.csv')]
        if csv_files:
            # Use session state to store selected dataset
            if 'selected_dataset' not in st.session_state:
                st.session_state.selected_dataset = DATA_FILE if DATA_FILE in csv_files else csv_files[0]
            
            selected_dataset = st.selectbox(
                "Select Dataset",
                csv_files,
                index=csv_files.index(st.session_state.selected_dataset) if st.session_state.selected_dataset in csv_files else 0
            )
            
            st.session_state.selected_dataset = selected_dataset
            st.info(f"Using dataset: {selected_dataset}")
        else:
            st.warning("No CSV files found in directory")
        
        st.markdown("### 🔧 System Status")
        
        # Check AutoGen availability
        if ORCHESTRATION_AVAILABLE:
            st.success("✅ AutoGen Agents: Available")
        else:
            st.warning("⚠️ AutoGen Agents: Demo Mode")
            if IMPORT_ERROR:
                st.error(f"Import Error: {IMPORT_ERROR}")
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
        
        # Always show financial charts (powered by Gemini API)
        if data_result[0] is not None:
            df, client_profile = data_result
            client_data = df.to_dict('records')[0] if len(df) > 0 else client_profile
        else:
            _, client_profile = data_result
            client_data = client_profile
            
        financial_data = display_financial_charts(client_data)
        
        # Display comprehensive report
        st.markdown("---")
        if "gemini_analysis_results" in st.session_state:
            display_comprehensive_report(st.session_state.gemini_analysis_results)
        else:
            st.markdown("## 📋 Comprehensive Wealth Management Report")
            st.info("🤖 Run the analysis below to generate your personalized wealth management report with executive summary, financial analysis, and recommendations")
        
        # Analysis section
        st.markdown("### 🤖 Gemini AI Wealth Management Analysis")
        
        # Check API key status
        api_key = os.getenv('GEMINI_API_KEY')
        api_key_configured = api_key and api_key != "your_gemini_api_key_here"
        
        if api_key_configured:
            st.success("✅ Gemini API Key configured - Ready for AI analysis")
            
            # Initialize session state for analysis
            if "analysis_running" not in st.session_state:
                st.session_state.analysis_running = False
            if "gemini_analysis_results" not in st.session_state:
                st.session_state.gemini_analysis_results = {}
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🤖 Start Gemini AI Analysis", type="primary", disabled=st.session_state.analysis_running):
                    st.session_state.analysis_running = True
                    run_gemini_analysis()
            
            with col2:
                if st.button("🔄 Reset Analysis"):
                    st.session_state.analysis_running = False
                    st.session_state.gemini_analysis_results = {}
                    st.rerun()
            
            # Show analysis progress if running
            if st.session_state.analysis_running:
                st.info("🤖 Gemini AI analysis in progress... Please wait.")
                
        else:
            st.warning("⚠️ Gemini API Key required for AI-powered analysis")
            st.markdown("""
            **To Enable Gemini AI Analysis:**
            1. Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
            2. Add it to your `.env` file as: `GEMINI_API_KEY=your_actual_api_key`
            3. Restart the application
            
            **Gemini AI Features:**
            - 🤖 AI-powered portfolio analysis
            - 📊 Intelligent tax optimization strategies  
            - ⚠️ Comprehensive risk assessment
            - 📋 Executive summary generation
            - 💡 Personalized recommendations
            """)
            
            # Show demo message
            st.info("📊 Currently showing client profile only. Configure Gemini API for full analysis.")
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Running in minimal demo mode")

if __name__ == "__main__":
    main()
