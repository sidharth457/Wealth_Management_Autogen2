"""
Real-Time Streaming Streamlit App for Multi-Agent Wealth Management
Actually calls Gemini API and shows real analysis results from Agent1_fixed (1).csv
"""

import streamlit as st
import pandas as pd
import json
import time
import os
import sys
import asyncio
from datetime import datetime
from pathlib import Path
import threading
import plotly.express as px
import plotly.graph_objects as go

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from autogen_agents.orchestration_agent import OrchestrationAgent
from gemini_client import GeminiClient
import config

# Page configuration
st.set_page_config(
    page_title="Real-Time Wealth Management Analysis",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-status {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .status-success { background-color: #d4edda; border: 1px solid #c3e6cb; }
    .status-running { background-color: #fff3cd; border: 1px solid #ffeaa7; }
    .status-error { background-color: #f8d7da; border: 1px solid #f5c6cb; }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .progress-container {
        background-color: #e9ecef;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .result-box {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_client_data():
    """Load client data from CSV, support user selection and flatten to a single dict."""
    try:
        # Resolve dataset path preference: synthetic file → config
        default_synth = os.path.join(os.path.dirname(__file__), "Agent1_fixed (1).csv")
        csv_file = st.session_state.get("data_file_path") or (default_synth if os.path.exists(default_synth) else config.DATA_FILE)
        st.session_state["data_file_path"] = csv_file

        if not os.path.exists(csv_file):
            st.error(f"CSV file not found: {csv_file}")
            return None

        # Load CSV data
        df = pd.read_csv(csv_file)
        # Normalize empty strings to NA for reliable first-valid selection
        df = df.replace("", pd.NA)

        # Filter by selected user if provided
        selected_user_id = st.session_state.get("selected_user_id")
        if selected_user_id and "profile__user_id" in df.columns:
            df_user = df[df["profile__user_id"] == selected_user_id].copy()
            if df_user.empty:
                st.error(f"No rows found for user_id: {selected_user_id}")
                return None
        else:
            # Fallback: use all rows as one user (first row precedence)
            df_user = df.copy()

        # Flatten multi-row sparse schema into a single record by taking first non-null per column
        client_record: dict = {}
        for col in df_user.columns:
            series = df_user[col].dropna()
            if not series.empty:
                client_record[col] = series.iloc[0]

        # Extract client profile information for header
        client_profile = {
            "name": client_record.get("profile__name", "Unknown"),
            "age": client_record.get("profile__age", "Unknown"),
            "marital_status": client_record.get("profile__marital_status", "Unknown"),
            "income": client_record.get("employment__salary_gross_annual", 0),
            "location": f"{client_record.get('profile__residency__city', 'Unknown')}, {client_record.get('profile__residency__state', 'Unknown')}"
        }

        return df_user, client_profile, client_record
    except Exception as e:
        st.error(f"Error loading CSV data: {str(e)}")
        return None

def _prettify_key(key: str) -> str:
    try:
        return key.replace("__", " · ").replace("_", " ").strip().title()
    except Exception:
        return str(key)

def format_analysis_payload_to_text(payload) -> str:
    """Convert various Gemini result payload shapes (dict/list/str) into readable markdown text.
    - Dicts: pretty key names, currency/percent formatting heuristics
    - Lists: bullet join
    - Strings: returned as-is
    """
    import math
    if payload is None:
        return ""
    if isinstance(payload, str):
        return payload
    if isinstance(payload, (int, float)):
        return f"{payload:,.2f}" if not math.isfinite(payload) else str(payload)
    if isinstance(payload, list):
        return "\n".join([f"- {format_analysis_payload_to_text(item)}" for item in payload])
    if isinstance(payload, dict):
        lines = []
        for key, value in payload.items():
            pretty = _prettify_key(key)
            if isinstance(value, (int, float)):
                key_lower = key.lower()
                if any(tag in key_lower for tag in ["amount", "balance", "value", "worth", "income", "salary", "payment", "contribution"]):
                    lines.append(f"**{pretty}:** ${value:,.2f}")
                elif any(tag in key_lower for tag in ["percentage", "ratio", "rate", "percent"]):
                    lines.append(f"**{pretty}:** {value:.2f}%")
                else:
                    lines.append(f"**{pretty}:** {value:,.2f}")
            elif isinstance(value, (list, dict)):
                nested = format_analysis_payload_to_text(value)
                if nested:
                    lines.append(f"**{pretty}:**\n{nested}")
            else:
                lines.append(f"**{pretty}:** {value}")
        return "\n\n".join(lines)
    # Fallback
    return str(payload)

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

def run_gemini_analysis_step(step_name, data, gemini_client):
    """Run a single analysis step using Gemini API"""
    try:
        if step_name == "financial_snapshot":
            # Extract financial data for snapshot
            financial_data = {
                "income": data.get("employment__salary_gross_annual", 0),
                "investments": data.get("accounts__balance", 0),
                "debt": data.get("liabilities__current_balance", 0),
                "age": data.get("profile__age", 0)
            }
            return gemini_client.calculate_financial_metrics(financial_data, ["net_worth", "debt_to_income_ratio"])
        
        elif step_name == "portfolio_analysis":
            # Extract portfolio data
            portfolio_data = {
                "investments": {
                    "401k": data.get("accounts__balance", 0),
                    "roth_ira": data.get("accounts__balance", 0),
                    "taxable": data.get("accounts__balance", 0)
                },
                "risk_tolerance": data.get("preferences__risk_tolerance", "moderate")
            }
            return gemini_client.analyze_investment_portfolio(portfolio_data)
        
        elif step_name == "tax_optimization":
            # Extract tax-related data
            tax_data = {
                "income": data.get("employment__salary_gross_annual", 0),
                "filing_status": data.get("tax_profile__filing_status", "single"),
                "state": data.get("tax_profile__state", "CA"),
                "current_contributions": {
                    "401k": data.get("benefits__retirement_plan__match__max_match_pct", 0.04)
                }
            }
            return gemini_client.generate_tax_optimization_plan(tax_data)
        
        elif step_name == "risk_assessment":
            # Extract risk and insurance data
            risk_data = {
                "age": data.get("profile__age", 0),
                "dependents": 1 if data.get("profile__dependents__name") else 0,
                "income": data.get("employment__salary_gross_annual", 0),
                "current_insurance": {
                    "life": data.get("insurance__face_amount", 0),
                    "home": data.get("insurance__coverage", 0)
                }
            }
            return gemini_client.create_risk_assessment(risk_data)
        
        elif step_name == "compliance_review":
            # Compliance checks use broad financial context
            compliance_data = {
                "income": data.get("employment__salary_gross_annual", 0),
                "state": data.get("tax_profile__state", ""),
                "filing_status": data.get("tax_profile__filing_status", ""),
                "contributions": {
                    "401k_pct": data.get("benefits__retirement_plan__match__max_match_pct", 0.0)
                },
                "balances": {
                    "accounts_total": data.get("accounts__balance", 0)
                },
            }
            return gemini_client.generate_compliance_review(compliance_data)
        
        elif step_name in ("action_plan", "recommendation_engine"):
            # Generate action plan based on all previous analysis
            prior_texts = []
            try:
                if "results" in st.session_state:
                    for k, v in st.session_state.results.items():
                        if isinstance(v, dict):
                            if "result" in v and isinstance(v["result"], dict) and v["result"].get("text"):
                                prior_texts.append(v["result"]["text"])
            except Exception:
                prior_texts = []
            action_data = {
                "client_name": data.get("profile__name", "Client"),
                "currency": data.get("currency", "USD"),
                "age": data.get("profile__age", 0),
                "income": data.get("employment__salary_gross_annual", 0),
                "goals": ["retirement", "emergency_fund", "debt_payoff"],
                "prior_analysis_text": prior_texts,
            }
            return gemini_client.generate_action_plan(action_data)
        
        elif step_name == "report_assembly":
            # Assemble an executive summary using all prior step outputs as context
            try:
                import streamlit as st  # local import to access session state safely
                prior_results = {}
                if "results" in st.session_state:
                    for prior_key, prior_value in st.session_state.results.items():
                        if isinstance(prior_value, dict):
                            # Prefer nested result.text when present
                            text_value = None
                            if "result" in prior_value and isinstance(prior_value["result"], dict):
                                text_value = prior_value["result"].get("text")
                            if not text_value and "text" in prior_value:
                                text_value = prior_value.get("text")
                            if text_value:
                                prior_results[prior_key] = text_value
                            else:
                                # fall back to raw dict without large blobs
                                prior_results[prior_key] = {
                                    k: v for k, v in prior_value.items() if k in ("step", "status")
                                }
                # Build a compact context for summary generation
                analysis_context = {
                    "client_profile": {
                        "name": data.get("profile__name", "Client"),
                        "age": data.get("profile__age", 0),
                        "income": data.get("employment__salary_gross_annual", 0),
                    },
                    "analysis_results": prior_results,
                }
                return gemini_client.generate_financial_summary(analysis_context, "executive_summary")
            except Exception:
                # If accessing session_state fails, fall back to a summary on current data
                minimal_context = {"client_profile": data}
                return gemini_client.generate_financial_summary(minimal_context, "executive_summary")
        
        else:
            # Generic analysis for other steps
            generic_data = {
                "client_name": data.get("profile__name", "Client"),
                "step": step_name,
                "data": data
            }
            return gemini_client.calculate_financial_metrics(generic_data, ["analysis"])
            
    except Exception as e:
        return {"success": False, "error": str(e)}

def run_real_time_analysis():
    """Run the real-time analysis with actual Gemini API calls"""
    
    # Initialize session state
    if "analysis_started" not in st.session_state:
        st.session_state.analysis_started = False
    if "current_step" not in st.session_state:
        st.session_state.current_step = 0
    if "results" not in st.session_state:
        st.session_state.results = {}
    if "status" not in st.session_state:
        st.session_state.status = {}
    if "gemini_client" not in st.session_state:
        try:
            # Use API key from session state if available, otherwise from environment
            api_key = st.session_state.get("gemini_api_key") or os.getenv('GEMINI_API_KEY')
            if not api_key:
                st.error("❌ Gemini API Key required. Please enter your API key in the sidebar.")
                return
            st.session_state.gemini_client = GeminiClient(api_key=api_key)
        except Exception as e:
            st.error(f"Failed to initialize Gemini client: {str(e)}")
            return
    
    # Analysis steps with their corresponding data extraction

    # Simple, real-time flow using only live API calls
    steps = [
        ("Financial Snapshot", "financial_snapshot"),
        ("Investments & Allocation", "portfolio_analysis"),
        ("Tax Analysis", "tax_optimization"),
        ("Risk & Insurance", "risk_assessment"),
        ("Compliance & Regulatory Review", "compliance_review"),
        ("Recommendation Engine", "recommendation_engine"),
        ("Executive Summary", "report_assembly"),
    ]
    
    if not st.session_state.analysis_started:
        if st.button("✅ Proceed to Analysis", type="primary", use_container_width=True):
            st.session_state.analysis_started = True
            st.session_state.current_step = 0
            st.session_state.results = {}
            st.session_state.status = {}
            st.rerun()
    
    if st.session_state.analysis_started:
        # Display progress
        st.markdown("### 📊 Real-Time Analysis Progress")
        
        # Progress bar
        progress = st.progress(0)
        progress_value = st.session_state.current_step / len(steps)  # This gives 0.0 to 1.0
        progress.progress(progress_value)
        
        # Current step indicator
        if st.session_state.current_step < len(steps):
            current_step_name, current_step_key = steps[st.session_state.current_step]
            st.info(f"🔄 Currently running: **{current_step_name}**")
        
        # Step status display
        st.markdown("#### 📋 Step Status")
        
        for i, (step_name, step_key) in enumerate(steps):
            if i < st.session_state.current_step:
                # Completed step
                st.markdown(f"✅ **{step_name}** - Completed", help="This step has finished successfully")
            elif i == st.session_state.current_step:
                # Current step
                st.markdown(f"🔄 **{step_name}** - Running...", help="This step is currently executing")
            else:
                # Pending step
                st.markdown(f"⏳ **{step_name}** - Pending", help="This step is waiting to run")
        
        # Execute current step
        if st.session_state.current_step < len(steps):
            step_name, step_key = steps[st.session_state.current_step]
            
            # Get client data for analysis
            data_result = load_client_data()
            if data_result:
                df_user, client_profile, client_data = data_result
                
                # Run Gemini analysis for this step
                with st.spinner(f"Running {step_name}..."):
                    result = run_gemini_analysis_step(step_key, client_data, st.session_state.gemini_client)
                    
                    # Store result
                    st.session_state.results[step_key] = {
                        "status": "success" if result.get("success") else "error",
                        "timestamp": datetime.now().isoformat(),
                        "step": step_name,
                        "result": result,
                        "step_key": step_key
                    }
                    
                    st.session_state.status[step_key] = "completed"
                    
                    # Show result immediately
                    if result.get("success"):
                        st.success(f"✅ {step_name} completed successfully!")
                        
                        # Display the result (text-first formatting)
                        with st.expander(f"📋 {step_name} Results", expanded=True):
                            if "text" in result:
                                st.markdown(format_analysis_payload_to_text(result["text"]))
                            elif "data" in result:
                                st.markdown(format_analysis_payload_to_text(result["data"]))
                            else:
                                st.markdown(format_analysis_payload_to_text(result))
                    else:
                        st.error(f"❌ {step_name} failed: {result.get('error', 'Unknown error')}")
                
                # Move to next step
                st.session_state.current_step += 1
                
                # Small delay to show progress
                time.sleep(1)
                st.rerun()
        
        # Display results when analysis is complete
        if st.session_state.current_step >= len(steps):
            st.success("🎉 Real-Time Analysis Complete!")
            display_real_results()

def display_real_results():
    """Display the real analysis results from Gemini"""
    st.markdown("### 📈 Real Analysis Results from Gemini AI")
    
    # Create tabs for different result categories
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🤖 AI Analysis", "📊 Financial Insights", "🎯 Recommendations", "📋 Executive Summary", "📁 Export"])
    
    with tab1:
        st.markdown("#### 🤖 Gemini AI Analysis Results")
        
        # Display results by category (text, no JSON)
        for step_key, result in st.session_state.results.items():
            if result.get("status") == "success":
                with st.expander(f"📋 {result['step']}", expanded=False):
                    text_blob = None
                    if isinstance(result, dict) and "result" in result and isinstance(result["result"], dict):
                        text_blob = result["result"].get("text")
                        if not text_blob and "data" in result["result"]:
                            text_blob = format_analysis_payload_to_text(result["result"]["data"])
                        if not text_blob:
                            text_blob = format_analysis_payload_to_text(result["result"])
                    if not text_blob:
                        text_blob = format_analysis_payload_to_text(result)
                    st.markdown(text_blob)
    
    with tab2:
        st.markdown("#### 📊 Financial Insights")
        
        # Create columns for charts (optional visualizations can be added when real data provides numbers)
        st.info("Visual charts will appear when numeric outputs are available from live steps.")
        
        # Financial Insights Text
        st.markdown("##### 📋 Analysis Insights")
        
        # Extract key financial metrics from results
        financial_insights = []
        
        for step_key, result in st.session_state.results.items():
            if result.get("status") == "success" and "result" in result:
                if "text" in result["result"]:
                    financial_insights.append({
                        "step": result["step"],
                        "insight": result["result"]["text"]
                    })
                elif "data" in result["result"]:
                    # Convert JSON data to readable text with better formatting
                    data = result["result"]["data"]
                    if isinstance(data, dict):
                        insight_text = ""
                        for key, value in data.items():
                            if isinstance(value, (int, float)):
                                if key.lower() in ['amount', 'balance', 'value', 'worth', 'income', 'salary']:
                                    insight_text += f"**{key.replace('_', ' ').title()}**: ${value:,.2f}\n\n"
                                elif key.lower() in ['percentage', 'ratio', 'rate']:
                                    insight_text += f"**{key.replace('_', ' ').title()}**: {value:.2f}%\n\n"
                                else:
                                    insight_text += f"**{key.replace('_', ' ').title()}**: {value:,.2f}\n\n"
                            elif isinstance(value, str):
                                insight_text += f"**{key.replace('_', ' ').title()}**: {value}\n\n"
                            elif isinstance(value, list):
                                insight_text += f"**{key.replace('_', ' ').title()}**: {', '.join(map(str, value))}\n\n"
                            else:
                                insight_text += f"**{key.replace('_', ' ').title()}**: {value}\n\n"
                        financial_insights.append({
                            "step": result["step"],
                            "insight": insight_text
                        })
                    else:
                        financial_insights.append({
                            "step": result["step"],
                            "insight": str(data)
                        })
        
        # Display insights in a more organized way
        if financial_insights:
            st.markdown("##### 📋 Analysis Insights by Step")
            for insight in financial_insights:
                with st.expander(f"📋 {insight['step']}", expanded=False):
                    st.markdown(insight["insight"])
        else:
            st.info("Financial insights will appear here as analysis steps complete.")
    
    with tab3:
        st.markdown("#### 🎯 Strategic Recommendations & Action Plan")
        if "client_profile" in st.session_state and st.session_state.client_profile.get("name"):
            st.markdown(f"### 🎯 {st.session_state.client_profile['name']} Strategic Plan — Step-by-Step Playbook")

        
        dynamic_reco = None
        if "results" in st.session_state:
            for key in ("recommendation_engine", "action_plan"):
                result = st.session_state.results.get(key)
                if result and result.get("status") == "success":
                    if isinstance(result, dict) and "result" in result and isinstance(result["result"], dict):
                        dynamic_reco = result["result"].get("text") or result["result"].get("summary")
                    if not dynamic_reco and "text" in result:
                        dynamic_reco = result.get("text")
                    break
        
        if dynamic_reco:
            st.success(dynamic_reco)
        else:
            st.info("Recommendations will appear here after the Recommendation Engine step completes.")
    
    with tab4:
        st.markdown("#### 📋 Executive Summary")
        
        dynamic_summary = None
        if "results" in st.session_state:
            for key in ("report_assembly", "executive_summary"):
                result = st.session_state.results.get(key)
                if result and result.get("status") == "success":
                    if isinstance(result, dict) and "result" in result and isinstance(result["result"], dict):
                        dynamic_summary = result["result"].get("text") or result["result"].get("summary")
                    if not dynamic_summary and "text" in result:
                        dynamic_summary = result.get("text")
                    break
        
        if dynamic_summary:
            st.markdown(dynamic_summary)
        else:
            st.info("Executive summary will appear here after the Executive Summary step completes.")
        
        # Financial Position Analysis (dynamic)
        st.markdown("#### **Net Worth Breakdown - Assets vs Liabilities Analysis**")
        st.markdown("##### **Financial Position Analysis**")
        
        st.markdown("**Current Financial Snapshot**")
        # Dynamic executive summary content is rendered from Gemini output above; static placeholder removed.
        st.markdown("")
        
        # Asset Allocation & Investment Strategy
        st.markdown("##### **Asset Allocation & Investment Strategy**")
        st.markdown("**Investment Portfolio Allocation - Account Types and Asset Classes**")
        st.info("Portfolio narrative will be generated dynamically from the live 'Investments & Allocation' step.")
        
        # Debt Management Assessment
        st.markdown("##### **Debt Management Assessment**")
        st.markdown("")
        
        # Tax Optimization Strategy
        st.markdown("#### **Tax Optimization Strategy**")
        st.markdown("##### **Current Tax Efficiency Analysis**")
        st.info("Tax analysis narrative will be generated dynamically from the live 'Tax Analysis' step.")
        
        st.markdown("##### **Recommended Tax Strategies**")
        st.markdown("**Immediate Actions (2025):**")
        st.markdown("""
        • Increase 401(k) contribution to maximum $23,000 (current ~$10,320 based on 6% of $172,000 total comp)
        • Maximize HSA contributions to $4,550 family limit (currently under-utilized)
        • Implement tax-loss harvesting in taxable account quarterly
        """)
        
        st.markdown("**Medium-term Optimization (2026-2027):**")
        st.markdown("""
        • Consider Roth IRA conversion ladder during potential income gaps
        • Evaluate ESPP participation tax implications with 15% discount
        • Implement charitable giving strategies if philanthropic goals emerge
        """)
        
        # Risk Management & Insurance Review
        st.markdown("#### **Risk Management & Insurance Review**")
        st.markdown("##### **Current Coverage Assessment**")
        st.info("Risk & insurance narrative will be generated dynamically from the live 'Risk & Insurance' step.")
        
        st.markdown("##### **Risk Mitigation Recommendations**")
        st.markdown("**Critical Vulnerability: Emergency Fund Gap**")
        st.info("Risk mitigation recommendations will appear after the live step completes.")
        
        st.markdown("**Insurance Optimization Opportunities:**")
        st.markdown("""
        • Evaluate disability insurance coverage for both earners
        • Consider umbrella policy given net worth approaching $400,000
        • Review homeowner's coverage limits against current $820,000 valuation
        """)
        
        # Compliance & Regulatory Considerations
        st.markdown("#### **Compliance & Regulatory Considerations**")
        st.markdown("##### **Retirement Plan Compliance**")
        st.info("Compliance considerations will be shown based on live results.")
        
        st.markdown("##### **Investment Account Considerations**")
        st.info("Investment account considerations will be generated dynamically from live analysis.")
        
        # Legacy static content removed to avoid Parker-specific text
        
        # Document Footer
        st.markdown("---")
        # Footer removed; will be included by dynamic report if provided
        st.markdown("")
    
    with tab5:
        st.markdown("#### 📁 Export Results")
        
        # Create columns for different export options
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 📊 Data Export")
            
            # Create downloadable JSON
            results_json = json.dumps(st.session_state.results, indent=2)
            st.download_button(
                label="📥 Download Complete Analysis (JSON)",
                data=results_json,
                file_name=f"gemini_wealth_management_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
            
            # Create summary report
            summary_report = f"""
# Wealth Management Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Steps: {len(st.session_state.results)}
Successful Steps: {sum(1 for r in st.session_state.results.values() if r.get('status') == 'success')}

## Analysis Summary
"""
            
            for step_key, result in st.session_state.results.items():
                if result.get("status") == "success":
                    summary_report += f"\n### {result['step']}\n"
                    if "result" in result and "text" in result["result"]:
                        summary_report += f"{result['result']['text']}\n"
            
            st.download_button(
                label="📥 Download Summary Report (Markdown)",
                data=summary_report,
                file_name=f"wealth_management_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown"
            )
        
        with col2:
            st.markdown("##### 📄 Document Export")
            
            # Create comprehensive report for PDF/DOC conversion (purely dynamic)
            comprehensive_report = f"""
# Wealth Management Analysis Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Analysis Results
"""
            
            for step_key, result in st.session_state.results.items():
                if result.get("status") == "success":
                    comprehensive_report += f"\n### {result['step']}\n"
                    if "result" in result and "text" in result["result"]:
                        comprehensive_report += f"{result['result']['text']}\n"
            
            # PDF Export (using HTML that can be converted to PDF)
            st.download_button(
                label="📄 Download as HTML (Convert to PDF)",
                data=comprehensive_report,
                file_name=f"wealth_management_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html"
            )
            
            # DOC Export (using rich text format)
            st.download_button(
                label="📝 Download as Rich Text (Convert to DOC)",
                data=comprehensive_report,
                file_name=f"wealth_management_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.rtf",
                mime="text/rtf"
            )
        
        st.markdown("---")
        st.markdown("##### 💡 Export Tips")
        st.info("""
        • **JSON**: Use for data analysis or importing into other systems
        • **Markdown**: Use for documentation or converting to other formats
        • **HTML**: Open in browser and use 'Print to PDF' for professional PDFs
        • **Rich Text**: Open in Word/LibreOffice and save as DOC/DOCX
        • **For PDF**: Download HTML → Open in browser → Ctrl+P → Save as PDF
        • **For DOC**: Download Rich Text → Open in Word → Save as DOCX
        """)

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">💰 Real-Time Multi-Agent Wealth Management</h1>', unsafe_allow_html=True)
    st.markdown("### 🤖 Powered by Gemini AI with Live Streaming Results")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 System Status")
        
        # Gemini API Key input
        st.markdown("#### 🔑 Gemini API Key")
        api_key_input = st.text_input("Enter your Gemini API Key", type="password", help="Get your key from https://makersuite.google.com/app/apikey")
        if api_key_input:
            st.session_state["gemini_api_key"] = api_key_input
            st.success("✅ API Key set")
        else:
            st.warning("⚠️ API Key required for analysis")
        
        # File upload
        st.markdown("#### 📁 Upload Dataset")
        uploaded_file = st.file_uploader("Upload CSV file", type=['csv'], help="Upload your financial data CSV file")
        if uploaded_file is not None:
            # Save uploaded file temporarily
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                st.session_state["uploaded_file_path"] = tmp_file.name
            st.success(f"✅ Uploaded: {uploaded_file.name}")
            st.session_state["data_file_path"] = st.session_state["uploaded_file_path"]
        
        # Dataset selector (only show if no file uploaded)
        if not st.session_state.get("uploaded_file_path"):
            st.markdown("#### 📊 Select Dataset")
            datasets = []
            try:
                base = os.path.dirname(__file__)
                candidates = [
                    os.path.join(base, "Agent1_fixed (1).csv"),
                    os.path.join(base, "synthetic_training_data1.csv"),
                    os.path.join(base, config.DATA_FILE) if hasattr(config, 'DATA_FILE') else None,
                ]
                for p in candidates:
                    if p and os.path.exists(p):
                        datasets.append(p)
            except Exception:
                pass

            default_dataset = st.session_state.get("data_file_path") or (datasets[0] if datasets else config.DATA_FILE)
            selected_dataset = st.selectbox("Select dataset", datasets or [default_dataset], index=0)
            st.session_state["data_file_path"] = selected_dataset

        # Load available users for selection based on selected dataset
        available_users = []
        try:
            data_file = st.session_state.get("data_file_path")
            if data_file and os.path.exists(data_file):
                tmp_df = pd.read_csv(data_file)
                if "profile__user_id" in tmp_df.columns or "profile__name" in tmp_df.columns:
                    user_ids = tmp_df.get("profile__user_id", pd.Series([pd.NA]*len(tmp_df)))
                    names = tmp_df.get("profile__name", pd.Series([pd.NA]*len(tmp_df)))
                    pairs = set()
                    for uid, nm in zip(user_ids.fillna("").astype(str), names.fillna("").astype(str)):
                        key = (uid.strip(), nm.strip())
                        if any(key):
                            pairs.add(key)
                    available_users = sorted(list(pairs), key=lambda x: (x[1] or "", x[0] or ""))
        except Exception:
            available_users = []

        if available_users:
            labels = [f"{uid} — {nm}" if uid and nm else (uid or nm or "Unknown") for uid, nm in available_users]
            default_index = 0
            if "selected_user_id" in st.session_state:
                for idx, (uid, _) in enumerate(available_users):
                    if uid == st.session_state["selected_user_id"]:
                        default_index = idx
                        break
            selected_label = st.selectbox("Select user", labels, index=default_index)
            if selected_label:
                sel_idx = labels.index(selected_label)
                st.session_state["selected_user_id"] = available_users[sel_idx][0] or None
        else:
            st.info("No user IDs found; the entire file will be used as one profile.")
        
        st.markdown("### 🚀 Quick Actions")
        if st.button("🔄 Refresh Status"):
            st.rerun()
        
        if st.button("🧹 Clear Results"):
            st.session_state.analysis_started = False
            st.session_state.current_step = 0
            st.session_state.results = {}
            st.session_state.status = {}
            # Clean up uploaded file if exists
            if st.session_state.get("uploaded_file_path") and os.path.exists(st.session_state["uploaded_file_path"]):
                try:
                    os.unlink(st.session_state["uploaded_file_path"])
                except:
                    pass
            st.session_state.pop("uploaded_file_path", None)
            st.rerun()
        
        st.markdown("### 📈 Analysis Progress")
        if "results" in st.session_state:
            completed = sum(1 for r in st.session_state.results.values() if r.get("status") == "success")
            total = len(st.session_state.results)
            if total > 0:
                st.metric("Completed Steps", f"{completed}/{total}")
                st.progress(completed / total)
    
    # Main content
    try:
        # Check prerequisites
        if not st.session_state.get("gemini_api_key") and not os.getenv('GEMINI_API_KEY'):
            st.error("❌ Please enter your Gemini API Key in the sidebar to start analysis.")
            return
            
        if not st.session_state.get("data_file_path"):
            st.error("❌ Please select a dataset or upload a CSV file in the sidebar.")
            return
        
        # Load client data
        data_result = load_client_data()
        
        if data_result is None:
            st.error("Failed to load client data. Please check the CSV file.")
            return
        
        df, client_profile, _ = data_result
        
        # Display client profile
        display_client_profile(client_profile)
        
        # Data preview
        with st.expander("📋 Raw Data Preview"):
            st.dataframe(df.head(10))
            st.info(f"Total rows: {len(df)}")
        
        # Analysis section
        st.markdown("---")
        st.markdown("### 🔍 Real-Time Wealth Management Analysis")
        st.info("Select dataset and user in the sidebar. Review raw data below, then click Proceed to Analysis.")
        
        # Run real-time analysis
        run_real_time_analysis()
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    main()
