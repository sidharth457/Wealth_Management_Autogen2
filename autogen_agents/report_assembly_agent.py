"""
Report Assembly Agent using AutoGen Framework
Purpose: Compile comprehensive executive report.
Outputs: executive_report, summary_dashboard
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportAssemblyAgent(ConversableAgent):
    def __init__(self, all_analysis_results: Dict[str, Any]):
        super().__init__(
            name="ReportAssemblyAgent",
            system_message=config.AGENT_CONFIGS["report_assembly"]["system_message"],
            llm_config=config.AGENT_CONFIGS["report_assembly"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.all_analysis_results = all_analysis_results
        self.executive_report = {}

    def assemble_executive_report(self) -> Dict[str, Any]:
        """Assemble comprehensive executive financial report"""
        try:
            logger.info("Starting executive report assembly...")
            
            # Extract key metrics
            key_metrics = self._extract_key_metrics()
            
            # Generate executive summary
            executive_summary = self._generate_executive_summary()
            
            # Compile financial analysis sections
            financial_analysis = self._compile_financial_analysis()
            
            # Compile recommendations section
            recommendations_section = self._compile_recommendations()
            
            # Generate action plan
            action_plan = self._generate_action_plan()
            
            # Build executive report
            self.executive_report = {
                "report_metadata": {
                    "generated_date": "2025-01-27",
                    "client_name": "Alex Parker Family",
                    "report_type": "Comprehensive Financial Analysis",
                    "version": "1.0"
                },
                "executive_summary": executive_summary,
                "key_metrics": key_metrics,
                "financial_analysis": financial_analysis,
                "recommendations": recommendations_section,
                "action_plan": action_plan,
                "appendix": self._generate_appendix()
            }
            
            logger.info("Executive report assembly completed successfully")
            return self.executive_report
            
        except Exception as e:
            logger.error(f"Error during executive report assembly: {str(e)}")
            raise

    def _extract_key_metrics(self) -> Dict[str, Any]:
        """Extract key financial metrics from all analyses"""
        financial_snapshot = self.all_analysis_results.get('financial_snapshot', {})
        cash_flow = self.all_analysis_results.get('cash_flow', {})
        debt_analysis = self.all_analysis_results.get('debt_amortization', {})
        investments = self.all_analysis_results.get('investments_allocation', {})
        
        return {
            "net_worth": financial_snapshot.get('snapshot', {}).get('net_worth_excluding_home', 0),
            "net_worth_including_home": financial_snapshot.get('snapshot', {}).get('net_worth_including_home', 0),
            "monthly_surplus": cash_flow.get('cash_flow_analysis', {}).get('net_monthly_cashflow', 0),
            "total_debt": debt_analysis.get('overall_metrics', {}).get('total_debt', 0),
            "investment_portfolio": investments.get('overall_metrics', {}).get('total_investments', 0),
            "emergency_fund_adequacy": self._calculate_emergency_fund_adequacy(),
            "debt_to_income_ratio": financial_snapshot.get('metrics', {}).get('debt_to_income_ratio', 0),
            "savings_rate": financial_snapshot.get('metrics', {}).get('savings_rate', 0)
        }

    def _calculate_emergency_fund_adequacy(self) -> float:
        """Calculate emergency fund adequacy percentage"""
        cash_flow = self.all_analysis_results.get('cash_flow', {})
        monthly_expenses = cash_flow.get('cash_flow_analysis', {}).get('monthly_expenses', {}).get('total', 0)
        target_emergency_fund = monthly_expenses * config.ANALYSIS_PARAMS["emergency_fund_months"]
        
        # Get current emergency fund from accounts
        entities = self.all_analysis_results.get('entity_extraction', {}).get('entities', {})
        accounts = entities.get('accounts', [])
        current_emergency_fund = sum(
            acc.get('accounts__balance', 0) for acc in accounts 
            if acc.get('accounts__type') in ['checking', 'savings', 'high_yield_savings']
        )
        
        if target_emergency_fund > 0:
            return min(current_emergency_fund / target_emergency_fund, 1.0)
        return 0.0

    def _generate_executive_summary(self) -> Dict[str, Any]:
        """Generate executive summary section"""
        key_metrics = self._extract_key_metrics()
        
        # Determine overall financial health
        financial_health_score = self._calculate_financial_health_score()
        
        # Generate summary insights
        insights = []
        if key_metrics['debt_to_income_ratio'] > 0.43:
            insights.append("Debt-to-income ratio exceeds recommended threshold")
        if key_metrics['emergency_fund_adequacy'] < 0.5:
            insights.append("Emergency fund needs immediate attention")
        if key_metrics['savings_rate'] < 0.20:
            insights.append("Savings rate below recommended 20% target")
        
        return {
            "financial_health_score": financial_health_score,
            "key_insights": insights,
            "overview": f"The Alex Parker Family has a net worth of ${key_metrics['net_worth']:,.0f} with a monthly surplus of ${key_metrics['monthly_surplus']:,.0f}.",
            "priority_areas": self._identify_priority_areas()
        }

    def _calculate_financial_health_score(self) -> float:
        """Calculate overall financial health score (0-100)"""
        score = 0
        
        # Emergency fund (25 points)
        emergency_adequacy = self._extract_key_metrics()['emergency_fund_adequacy']
        score += emergency_adequacy * 25
        
        # Debt management (25 points)
        debt_ratio = self._extract_key_metrics()['debt_to_income_ratio']
        if debt_ratio <= 0.28:
            score += 25
        elif debt_ratio <= 0.36:
            score += 20
        elif debt_ratio <= 0.43:
            score += 15
        else:
            score += 5
        
        # Savings rate (25 points)
        savings_rate = self._extract_key_metrics()['savings_rate']
        if savings_rate >= 0.20:
            score += 25
        elif savings_rate >= 0.15:
            score += 20
        elif savings_rate >= 0.10:
            score += 15
        else:
            score += 5
        
        # Investment allocation (25 points)
        investments = self.all_analysis_results.get('investments_allocation', {})
        if investments.get('overall_metrics', {}).get('equity_allocation', 0) >= 0.60:
            score += 25
        elif investments.get('overall_metrics', {}).get('equity_allocation', 0) >= 0.40:
            score += 20
        else:
            score += 10
        
        return min(score, 100)

    def _identify_priority_areas(self) -> List[str]:
        """Identify priority areas for attention"""
        priorities = []
        
        key_metrics = self._extract_key_metrics()
        
        if key_metrics['emergency_fund_adequacy'] < 0.5:
            priorities.append("Emergency Fund")
        
        if key_metrics['debt_to_income_ratio'] > 0.43:
            priorities.append("Debt Management")
        
        if key_metrics['savings_rate'] < 0.20:
            priorities.append("Savings Rate")
        
        # Check for compliance violations
        compliance = self.all_analysis_results.get('compliance_limits', {})
        if compliance.get('violations_count', 0) > 0:
            priorities.append("Regulatory Compliance")
        
        return priorities

    def _compile_financial_analysis(self) -> Dict[str, Any]:
        """Compile comprehensive financial analysis section"""
        return {
            "net_worth_analysis": self._compile_net_worth_analysis(),
            "cash_flow_analysis": self._compile_cash_flow_analysis(),
            "debt_analysis": self._compile_debt_analysis(),
            "investment_analysis": self._compile_investment_analysis(),
            "risk_analysis": self._compile_risk_analysis(),
            "tax_analysis": self._compile_tax_analysis()
        }

    def _compile_net_worth_analysis(self) -> Dict[str, Any]:
        """Compile net worth analysis"""
        financial_snapshot = self.all_analysis_results.get('financial_snapshot', {})
        snapshot = financial_snapshot.get('snapshot', {})
        
        return {
            "total_assets": snapshot.get('assets', {}).get('total', 0),
            "total_liabilities": snapshot.get('liabilities', {}).get('total', 0),
            "net_worth_excluding_home": snapshot.get('net_worth_excluding_home', 0),
            "net_worth_including_home": snapshot.get('net_worth_including_home', 0),
            "home_equity": snapshot.get('home_equity', 0),
            "liquid_assets": snapshot.get('assets', {}).get('liquid', 0),
            "investment_assets": snapshot.get('assets', {}).get('investments', 0)
        }

    def _compile_cash_flow_analysis(self) -> Dict[str, Any]:
        """Compile cash flow analysis"""
        cash_flow = self.all_analysis_results.get('cash_flow', {})
        cash_flow_analysis = cash_flow.get('cash_flow_analysis', {})
        
        return {
            "monthly_income": cash_flow_analysis.get('monthly_income', {}).get('total', 0),
            "monthly_expenses": cash_flow_analysis.get('monthly_expenses', {}).get('total', 0),
            "net_monthly_cashflow": cash_flow_analysis.get('net_monthly_cashflow', 0),
            "savings_rate": cash_flow_analysis.get('savings_rate', 0),
            "expense_breakdown": cash_flow_analysis.get('monthly_expenses', {})
        }

    def _compile_debt_analysis(self) -> Dict[str, Any]:
        """Compile debt analysis"""
        debt_analysis = self.all_analysis_results.get('debt_amortization', {})
        overall_metrics = debt_analysis.get('overall_metrics', {})
        
        return {
            "total_debt": overall_metrics.get('total_debt', 0),
            "total_monthly_payments": overall_metrics.get('total_monthly_payments', 0),
            "weighted_average_interest_rate": overall_metrics.get('weighted_average_interest_rate', 0),
            "number_of_liabilities": overall_metrics.get('number_of_liabilities', 0),
            "debt_by_type": overall_metrics.get('debt_by_type', {}),
            "payoff_priorities": debt_analysis.get('payoff_priorities', [])[:5]
        }

    def _compile_investment_analysis(self) -> Dict[str, Any]:
        """Compile investment analysis"""
        investments = self.all_analysis_results.get('investments_allocation', {})
        overall_metrics = investments.get('overall_metrics', {})
        
        return {
            "total_investments": overall_metrics.get('total_investments', 0),
            "equity_allocation": overall_metrics.get('equity_allocation', 0),
            "fixed_income_allocation": overall_metrics.get('fixed_income_allocation', 0),
            "tax_efficiency_score": overall_metrics.get('tax_efficiency_score', 0),
            "portfolio_by_account": investments.get('portfolio_by_account', {}),
            "portfolio_by_asset_class": investments.get('portfolio_by_asset_class', {}),
            "rebalancing_actions": investments.get('rebalance_suggestions', {}).get('rebalancing_actions', [])
        }

    def _compile_risk_analysis(self) -> Dict[str, Any]:
        """Compile risk analysis"""
        risk_analysis = self.all_analysis_results.get('risk_insurance', {})
        
        return {
            "overall_risk_score": risk_analysis.get('overall_risk_score', 0),
            "protection_adequacy_score": risk_analysis.get('protection_adequacy_score', 0),
            "life_insurance_adequacy": risk_analysis.get('life_insurance_analysis', {}).get('adequacy_status', 'unknown'),
            "emergency_fund_adequacy": risk_analysis.get('emergency_fund_analysis', {}).get('adequacy_status', 'unknown'),
            "disability_insurance_adequacy": risk_analysis.get('disability_insurance_analysis', {}).get('adequacy_status', 'unknown'),
            "risk_gaps": risk_analysis.get('risk_gaps', [])
        }

    def _compile_tax_analysis(self) -> Dict[str, Any]:
        """Compile tax analysis"""
        tax_analysis = self.all_analysis_results.get('tax_analysis', {})
        
        return {
            "tax_efficiency_score": tax_analysis.get('tax_efficiency_score', 0),
            "annual_tax_savings": tax_analysis.get('overall_tax_savings', {}).get('annual_tax_savings', 0),
            "retirement_optimization": tax_analysis.get('retirement_optimization', {}),
            "hsa_optimization": tax_analysis.get('hsa_optimization', {}),
            "roth_ira_opportunities": tax_analysis.get('roth_ira_analysis', {})
        }

    def _compile_recommendations(self) -> Dict[str, Any]:
        """Compile recommendations section"""
        recommendations = self.all_analysis_results.get('recommendation_engine', {})
        
        return {
            "overall_score": recommendations.get('overall_score', 0),
            "total_recommendations": len(recommendations.get('prioritized_recommendations', [])),
            "high_priority_recommendations": [
                r for r in recommendations.get('prioritized_recommendations', []) 
                if r.get('priority') == 'high'
            ][:5],
            "medium_priority_recommendations": [
                r for r in recommendations.get('prioritized_recommendations', []) 
                if r.get('priority') == 'medium'
            ][:5],
            "action_plan": recommendations.get('action_plan', {})
        }

    def _generate_action_plan(self) -> Dict[str, Any]:
        """Generate actionable plan"""
        recommendations = self.all_analysis_results.get('recommendation_engine', {})
        action_plan = recommendations.get('action_plan', {})
        
        return {
            "immediate_actions": action_plan.get('immediate_actions', []),
            "short_term_actions": action_plan.get('short_term_actions', []),
            "medium_term_actions": action_plan.get('medium_term_actions', []),
            "long_term_actions": action_plan.get('long_term_actions', []),
            "total_estimated_savings": action_plan.get('total_estimated_savings', 0),
            "implementation_priority": action_plan.get('implementation_priority', '')
        }

    def _generate_appendix(self) -> Dict[str, Any]:
        """Generate report appendix"""
        return {
            "methodology": "Analysis based on standard financial planning principles and regulatory guidelines",
            "assumptions": "All calculations assume current market conditions and tax rates as of 2025",
            "data_sources": "Client-provided financial data and standard market benchmarks",
            "disclaimer": "This report is for informational purposes and should not be considered as financial advice"
        }

    def get_executive_report_summary(self) -> str:
        """Return a human-readable executive report summary"""
        summary = f"""
        EXECUTIVE FINANCIAL REPORT
        ==========================
        
        CLIENT: {self.executive_report.get('report_metadata', {}).get('client_name', 'N/A')}
        DATE: {self.executive_report.get('report_metadata', {}).get('generated_date', 'N/A')}
        
        EXECUTIVE SUMMARY:
        Financial Health Score: {self.executive_report.get('executive_summary', {}).get('financial_health_score', 0):.0f}/100
        
        KEY METRICS:
        Net Worth (Excluding Home): ${self.executive_report.get('key_metrics', {}).get('net_worth', 0):,.2f}
        Net Worth (Including Home): ${self.executive_report.get('key_metrics', {}).get('net_worth_including_home', 0):,.2f}
        Monthly Surplus: ${self.executive_report.get('key_metrics', {}).get('monthly_surplus', 0):,.2f}
        Total Debt: ${self.executive_report.get('key_metrics', {}).get('total_debt', 0):,.2f}
        Investment Portfolio: ${self.executive_report.get('key_metrics', {}).get('investment_portfolio', 0):,.2f}
        Emergency Fund Adequacy: {self.executive_report.get('key_metrics', {}).get('emergency_fund_adequacy', 0):.1%}
        Debt-to-Income Ratio: {self.executive_report.get('key_metrics', {}).get('debt_to_income_ratio', 0):.1%}
        Savings Rate: {self.executive_report.get('key_metrics', {}).get('savings_rate', 0):.1%}
        
        PRIORITY AREAS:
        """
        
        priority_areas = self.executive_report.get('executive_summary', {}).get('priority_areas', [])
        for area in priority_areas:
            summary += f"  • {area}\n"
        
        summary += f"""
        
        RECOMMENDATIONS:
        Total Recommendations: {self.executive_report.get('recommendations', {}).get('total_recommendations', 0)}
        Overall Score: {self.executive_report.get('recommendations', {}).get('overall_score', 0):.0f}/100
        
        ESTIMATED ANNUAL SAVINGS: ${self.executive_report.get('action_plan', {}).get('total_estimated_savings', 0):,.2f}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load all analysis results from JSON
    results_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/complete_analysis_results.json"
    
    with open(results_path, "r") as f:
        all_analysis_results = json.load(f)
    
    agent = ReportAssemblyAgent(all_analysis_results)
    executive_report = agent.assemble_executive_report()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/executive_report.json", "w") as f:
        json.dump(executive_report, f, indent=2)
    
    print(agent.get_executive_report_summary())
    print(f"Executive report saved to {config.OUTPUT_DIR}/executive_report.json")
