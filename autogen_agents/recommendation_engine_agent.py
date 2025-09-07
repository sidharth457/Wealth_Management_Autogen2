"""
Recommendation Engine Agent using AutoGen Framework
Purpose: Generate personalized financial recommendations.
Outputs: recommendations[], priority_actions
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecommendationEngineAgent(ConversableAgent):
    def __init__(self, financial_snapshot: Dict[str, Any], cash_flow: Dict[str, Any],
                 debt_analysis: Dict[str, Any], investments_result: Dict[str, Any],
                 goals_analysis: Dict[str, Any], tax_analysis: Dict[str, Any],
                 risk_analysis: Dict[str, Any], compliance_analysis: Dict[str, Any]):
        super().__init__(
            name="RecommendationEngineAgent",
            system_message=config.AGENT_CONFIGS["recommendation_engine"]["system_message"],
            llm_config=config.AGENT_CONFIGS["recommendation_engine"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.financial_snapshot = financial_snapshot
        self.cash_flow = cash_flow
        self.debt_analysis = debt_analysis
        self.investments_result = investments_result
        self.goals_analysis = goals_analysis
        self.tax_analysis = tax_analysis
        self.risk_analysis = risk_analysis
        self.compliance_analysis = compliance_analysis
        self.recommendations = {}

    def generate_recommendations(self) -> Dict[str, Any]:
        """Generate comprehensive financial recommendations"""
        try:
            logger.info("Starting recommendation generation...")
            
            # Generate debt management recommendations
            debt_recommendations = self._generate_debt_recommendations()
            
            # Generate investment recommendations
            investment_recommendations = self._generate_investment_recommendations()
            
            # Generate tax optimization recommendations
            tax_recommendations = self._generate_tax_recommendations()
            
            # Generate risk management recommendations
            risk_recommendations = self._generate_risk_recommendations()
            
            # Prioritize all recommendations
            prioritized_recommendations = self._prioritize_recommendations([
                debt_recommendations, investment_recommendations, tax_recommendations, risk_recommendations
            ])
            
            # Build recommendations
            self.recommendations = {
                "debt_recommendations": debt_recommendations,
                "investment_recommendations": investment_recommendations,
                "tax_recommendations": tax_recommendations,
                "risk_recommendations": risk_recommendations,
                "prioritized_recommendations": prioritized_recommendations,
                "overall_score": self._calculate_overall_recommendation_score()
            }
            
            logger.info("Recommendation generation completed successfully")
            return self.recommendations
            
        except Exception as e:
            logger.error(f"Error during recommendation generation: {str(e)}")
            raise

    def _generate_debt_recommendations(self) -> List[Dict[str, Any]]:
        """Generate debt management recommendations"""
        recommendations = []
        
        # Get debt analysis results
        debt_summary = self.debt_analysis.get('debt_summary', [])
        
        # High-interest debt recommendations
        high_interest_debts = [d for d in debt_summary if d.get('interest_rate_apr', 0) > 0.15]
        if high_interest_debts:
            recommendations.append({
                "category": "debt_management",
                "priority": "high",
                "title": "Prioritize High-Interest Debt Payoff",
                "description": f"Focus on eliminating {len(high_interest_debts)} high-interest debts (15%+)",
                "action": "Allocate additional monthly surplus to highest priority debts",
                "expected_impact": "Reduce interest burden and accelerate debt freedom",
                "timeline": "Immediate",
                "estimated_savings": sum(d.get('interest_burden', 0) for d in high_interest_debts)
            })
        
        return recommendations

    def _generate_investment_recommendations(self) -> List[Dict[str, Any]]:
        """Generate investment recommendations"""
        recommendations = []
        
        # Get investment analysis results
        rebalance_suggestions = self.investments_result.get('rebalance_suggestions', {})
        
        # Rebalancing recommendations
        rebalancing_actions = rebalance_suggestions.get('rebalancing_actions', [])
        for action in rebalancing_actions:
            recommendations.append({
                "category": "investment",
                "priority": action.get('priority', 'medium'),
                "title": f"Portfolio Rebalancing: {action.get('action', '')}",
                "description": f"Asset class: {action.get('asset_class', '')}",
                "action": action.get('action', ''),
                "expected_impact": "Maintain target asset allocation and reduce risk",
                "timeline": "30 days",
                "estimated_savings": 0
            })
        
        return recommendations

    def _generate_tax_recommendations(self) -> List[Dict[str, Any]]:
        """Generate tax optimization recommendations"""
        recommendations = []
        
        # Get tax analysis results
        retirement_opt = self.tax_analysis.get('retirement_optimization', {})
        
        # 401(k) optimization
        alex_401k = retirement_opt.get('alex_401k_analysis', {})
        if alex_401k.get('remaining_contribution', 0) > 0:
            recommendations.append({
                "category": "tax_optimization",
                "priority": "high",
                "title": "Maximize Alex's 401(k) Contributions",
                "description": f"Remaining contribution opportunity: ${alex_401k.get('remaining_contribution', 0):,.2f}",
                "action": "Increase 401(k) contributions to maximum",
                "expected_impact": f"Annual tax savings: ${alex_401k.get('tax_savings', 0):,.2f}",
                "timeline": "Next pay period",
                "estimated_savings": alex_401k.get('tax_savings', 0)
            })
        
        return recommendations

    def _generate_risk_recommendations(self) -> List[Dict[str, Any]]:
        """Generate risk management recommendations"""
        recommendations = []
        
        # Get risk analysis results
        life_insurance_analysis = self.risk_analysis.get('life_insurance_analysis', {})
        
        # Life insurance recommendations
        if life_insurance_analysis.get('adequacy_status') != 'adequate':
            recommendations.append({
                "category": "risk_management",
                "priority": "high",
                "title": "Increase Life Insurance Coverage",
                "description": f"Coverage gap: ${life_insurance_analysis.get('coverage_gap', 0):,.2f}",
                "action": "Obtain additional life insurance coverage",
                "expected_impact": "Protect family financial security",
                "timeline": "30 days",
                "estimated_savings": 0
            })
        
        return recommendations

    def _prioritize_recommendations(self, all_recommendations: List[List[Dict]]) -> List[Dict[str, Any]]:
        """Prioritize all recommendations by importance and urgency"""
        # Flatten all recommendations
        flat_recommendations = []
        for rec_list in all_recommendations:
            flat_recommendations.extend(rec_list)
        
        # Define priority weights
        priority_weights = {"high": 3, "medium": 2, "low": 1}
        category_weights = {
            "compliance": 1.5,
            "risk_management": 1.3,
            "debt_management": 1.2,
            "tax_optimization": 1.1,
            "investment": 1.0
        }
        
        # Calculate priority scores
        for rec in flat_recommendations:
            priority_score = priority_weights.get(rec.get('priority', 'medium'), 2)
            category_multiplier = category_weights.get(rec.get('category', 'investment'), 1.0)
            rec['priority_score'] = priority_score * category_multiplier
        
        # Sort by priority score (descending)
        flat_recommendations.sort(key=lambda x: x.get('priority_score', 0), reverse=True)
        
        # Assign ranks
        for i, rec in enumerate(flat_recommendations):
            rec['rank'] = i + 1
        
        return flat_recommendations

    def _calculate_overall_recommendation_score(self) -> float:
        """Calculate overall recommendation score (0-100)"""
        # Score based on number and quality of recommendations
        total_recommendations = len(self.recommendations.get('prioritized_recommendations', []))
        high_priority_count = len([r for r in self.recommendations.get('prioritized_recommendations', []) if r.get('priority') == 'high'])
        
        # Base score from total recommendations
        base_score = min(total_recommendations * 5, 50)
        
        # Bonus for high-priority recommendations
        priority_bonus = min(high_priority_count * 10, 30)
        
        # Bonus for actionable recommendations
        actionability_bonus = 20 if total_recommendations > 0 else 0
        
        return min(base_score + priority_bonus + actionability_bonus, 100)

    def get_recommendations_summary(self) -> str:
        """Return a human-readable recommendations summary"""
        summary = f"""
        Financial Recommendations Summary:
        
        OVERALL SCORE: {self.recommendations.get('overall_score', 0):.0f}/100
        
        TOP PRIORITY RECOMMENDATIONS:
        """
        
        top_recommendations = self.recommendations.get('prioritized_recommendations', [])[:10]
        for rec in top_recommendations:
            summary += f"  {rec['rank']}. [{rec['priority'].upper()}] {rec['title']} - {rec['action']}\n"
        
        summary += f"""
        
        TOTAL RECOMMENDATIONS: {len(self.recommendations.get('prioritized_recommendations', []))}
        HIGH PRIORITY: {len([r for r in self.recommendations.get('prioritized_recommendations', []) if r.get('priority') == 'high'])}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load all analysis results from JSON
    snapshot_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/financial_snapshot_output.json"
    cashflow_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/cash_flow_output.json"
    debt_path = sys.argv[3] if len(sys.argv) > 3 else f"{config.OUTPUT_DIR}/debt_amortization_output.json"
    investments_path = sys.argv[4] if len(sys.argv) > 4 else f"{config.OUTPUT_DIR}/investments_allocation_output.json"
    goals_path = sys.argv[5] if len(sys.argv) > 5 else f"{config.OUTPUT_DIR}/goals_funding_output.json"
    tax_path = sys.argv[6] if len(sys.argv) > 6 else f"{config.OUTPUT_DIR}/tax_analysis_output.json"
    risk_path = sys.argv[7] if len(sys.argv) > 7 else f"{config.OUTPUT_DIR}/risk_insurance_output.json"
    compliance_path = sys.argv[8] if len(sys.argv) > 8 else f"{config.OUTPUT_DIR}/compliance_limits_output.json"
    
    # Load all data
    with open(snapshot_path, "r") as f:
        snapshot_data = json.load(f)
        financial_snapshot = snapshot_data.get("snapshot", {})
    
    with open(cashflow_path, "r") as f:
        cashflow_data = json.load(f)
        cash_flow = cashflow_data
    
    with open(debt_path, "r") as f:
        debt_data = json.load(f)
        debt_analysis = debt_data
    
    with open(investments_path, "r") as f:
        investments_data = json.load(f)
        investments_result = investments_data
    
    with open(goals_path, "r") as f:
        goals_data = json.load(f)
        goals_analysis = goals_data
    
    with open(tax_path, "r") as f:
        tax_data = json.load(f)
        tax_analysis = tax_data
    
    with open(risk_path, "r") as f:
        risk_data = json.load(f)
        risk_analysis = risk_data
    
    with open(compliance_path, "r") as f:
        compliance_data = json.load(f)
        compliance_analysis = compliance_data
    
    agent = RecommendationEngineAgent(
        financial_snapshot, cash_flow, debt_analysis, investments_result,
        goals_analysis, tax_analysis, risk_analysis, compliance_analysis
    )
    recommendations = agent.generate_recommendations()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/recommendation_engine_output.json", "w") as f:
        json.dump(recommendations, f, indent=2)
    
    print(agent.get_recommendations_summary())
    print(f"Recommendations output saved to {config.OUTPUT_DIR}/recommendation_engine_output.json")
