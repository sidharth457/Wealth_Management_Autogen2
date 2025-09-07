"""
Gemini Analysis Agent using AutoGen Framework
Purpose: Leverage Gemini API for advanced financial calculations and summaries
Outputs: AI-powered analysis, calculations, and insights
"""

import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gemini_client import GeminiClient
import config

class GeminiAnalysisAgent(ConversableAgent):
    """Agent that uses Gemini API for advanced financial analysis"""
    
    def __init__(self, name: str = "GeminiAnalysisAgent"):
        """Initialize the Gemini Analysis Agent"""
        super().__init__(
            name=name,
            system_message=config.AGENT_CONFIGS["gemini_analysis"]["system_message"],
            llm_config=config.AGENT_CONFIGS["gemini_analysis"]["llm_config"]
        )
        
        # Initialize Gemini client
        try:
            self.gemini_client = GeminiClient()
            self.logger = logging.getLogger(__name__)
            self.logger.info("Gemini Analysis Agent initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini client: {e}")
            self.gemini_client = None
    
    def analyze_with_gemini(self, data: Dict[str, Any], analysis_type: str) -> Dict[str, Any]:
        """Perform analysis using Gemini API"""
        if not self.gemini_client:
            return {"success": False, "error": "Gemini client not available"}
        
        try:
            self.logger.info(f"Starting Gemini analysis for type: {analysis_type}")
            
            if analysis_type == "portfolio":
                result = self.gemini_client.analyze_investment_portfolio(data)
            elif analysis_type == "tax":
                result = self.gemini_client.generate_tax_optimization_plan(data)
            elif analysis_type == "risk":
                result = self.gemini_client.create_risk_assessment(data)
            elif analysis_type == "action_plan":
                result = self.gemini_client.generate_action_plan(data)
            elif analysis_type == "summary":
                result = self.gemini_client.generate_financial_summary(data, "comprehensive")
            else:
                # For custom calculations
                result = self.gemini_client.calculate_financial_metrics(data, [analysis_type])
            
            self.logger.info(f"Gemini analysis completed for {analysis_type}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error in Gemini analysis: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def batch_analyze(self, data: Dict[str, Any], analysis_types: List[str]) -> Dict[str, Any]:
        """Perform multiple types of analysis in batch"""
        if not self.gemini_client:
            return {"success": False, "error": "Gemini client not available"}
        
        try:
            self.logger.info(f"Starting batch analysis for types: {analysis_types}")
            results = self.gemini_client.batch_process_analysis(data, analysis_types)
            self.logger.info("Batch analysis completed successfully")
            return results
            
        except Exception as e:
            self.logger.error(f"Error in batch analysis: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def generate_comprehensive_report(self, all_analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a comprehensive report using Gemini"""
        if not self.gemini_client:
            return {"success": False, "error": "Gemini client not available"}
        
        try:
            self.logger.info("Generating comprehensive report with Gemini")
            
            # Create executive summary
            executive_summary = self.gemini_client.generate_financial_summary(
                all_analysis_data, "executive"
            )
            
            # Generate action plan
            action_plan = self.gemini_client.generate_action_plan(all_analysis_data)
            
            # Create key insights
            key_insights = self.gemini_client.generate_financial_summary(
                all_analysis_data, "key_insights"
            )
            
            report = {
                "executive_summary": executive_summary.get("summary", ""),
                "action_plan": action_plan.get("data", {}),
                "key_insights": key_insights.get("summary", ""),
                "generated_by": "Gemini AI",
                "timestamp": self._get_timestamp()
            }
            
            self.logger.info("Comprehensive report generated successfully")
            return {"success": True, "report": report}
            
        except Exception as e:
            self.logger.error(f"Error generating comprehensive report: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def calculate_advanced_metrics(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate advanced financial metrics using Gemini"""
        if not self.gemini_client:
            return {"success": False, "error": "Gemini client not available"}
        
        try:
            self.logger.info("Calculating advanced financial metrics with Gemini")
            
            # Define advanced metrics to calculate
            advanced_metrics = [
                "risk_adjusted_return",
                "portfolio_efficiency_ratio",
                "tax_efficiency_score",
                "debt_optimization_ratio",
                "goal_funding_efficiency",
                "overall_financial_health_score"
            ]
            
            result = self.gemini_client.calculate_financial_metrics(
                financial_data, advanced_metrics
            )
            
            self.logger.info("Advanced metrics calculated successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Error calculating advanced metrics: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def generate_personalized_recommendations(self, client_profile: Dict[str, Any], 
                                           analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate personalized recommendations using Gemini"""
        if not self.gemini_client:
            return {"success": False, "error": "Gemini client not available"}
        
        try:
            self.logger.info("Generating personalized recommendations with Gemini")
            
            # Combine client profile and analysis results
            combined_data = {
                "client_profile": client_profile,
                "analysis_results": analysis_results
            }
            
            # Generate recommendations
            recommendations = self.gemini_client.generate_action_plan(combined_data)
            
            # Generate implementation timeline
            timeline_data = {
                "recommendations": recommendations.get("data", {}),
                "client_goals": client_profile.get("goals", {}),
                "current_financial_situation": analysis_results
            }
            
            timeline = self.gemini_client.generate_financial_summary(
                timeline_data, "implementation_timeline"
            )
            
            result = {
                "recommendations": recommendations.get("data", {}),
                "implementation_timeline": timeline.get("summary", ""),
                "priority_levels": self._extract_priorities(recommendations),
                "estimated_impact": self._estimate_impact(recommendations)
            }
            
            self.logger.info("Personalized recommendations generated successfully")
            return {"success": True, "recommendations": result}
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _extract_priorities(self, recommendations: Dict[str, Any]) -> Dict[str, str]:
        """Extract priority levels from recommendations"""
        try:
            # This is a simplified extraction - in practice, Gemini would provide structured priorities
            return {
                "high": "Immediate action required",
                "medium": "Action within 3-6 months",
                "low": "Long-term planning"
            }
        except Exception as e:
            self.logger.warning(f"Could not extract priorities: {e}")
            return {}
    
    def _estimate_impact(self, recommendations: Dict[str, Any]) -> Dict[str, str]:
        """Estimate financial impact of recommendations"""
        try:
            # Simplified impact estimation
            return {
                "short_term": "3-6 months: Immediate debt reduction and cash flow improvement",
                "medium_term": "6-18 months: Portfolio optimization and tax savings",
                "long_term": "18+ months: Goal achievement and wealth building"
            }
        except Exception as e:
            self.logger.warning(f"Could not estimate impact: {e}")
            return {}
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def process_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming messages and route to appropriate Gemini analysis"""
        try:
            message_type = message.get("type", "unknown")
            data = message.get("data", {})
            
            self.logger.info(f"Processing message type: {message_type}")
            
            if message_type == "portfolio_analysis":
                return self.analyze_with_gemini(data, "portfolio")
            elif message_type == "tax_analysis":
                return self.analyze_with_gemini(data, "tax")
            elif message_type == "risk_assessment":
                return self.analyze_with_gemini(data, "risk")
            elif message_type == "action_plan":
                return self.analyze_with_gemini(data, "action_plan")
            elif message_type == "batch_analysis":
                analysis_types = message.get("analysis_types", [])
                return self.batch_analyze(data, analysis_types)
            elif message_type == "comprehensive_report":
                return self.generate_comprehensive_report(data)
            elif message_type == "advanced_metrics":
                return self.calculate_advanced_metrics(data)
            elif message_type == "personalized_recommendations":
                client_profile = message.get("client_profile", {})
                return self.generate_personalized_recommendations(client_profile, data)
            else:
                return {"success": False, "error": f"Unknown message type: {message_type}"}
                
        except Exception as e:
            self.logger.error(f"Error processing message: {str(e)}")
            return {"success": False, "error": str(e)}
