"""
Risk & Insurance Agent using AutoGen Framework
Purpose: Protection coverage analysis.
Outputs: risk_gaps[], insurance_recommendations
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RiskInsuranceAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any], financial_snapshot: Dict[str, Any], 
                 cash_flow: Dict[str, Any]):
        super().__init__(
            name="RiskInsuranceAgent",
            system_message=config.AGENT_CONFIGS["risk_insurance"]["system_message"],
            llm_config=config.AGENT_CONFIGS["risk_insurance"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.financial_snapshot = financial_snapshot
        self.cash_flow = cash_flow
        self.risk_analysis = {}

    def analyze_risk_and_insurance(self) -> Dict[str, Any]:
        """Analyze risk exposure and insurance coverage adequacy"""
        try:
            logger.info("Starting risk and insurance analysis...")
            
            # Extract relevant data
            profile = self.entities.get('profile', {})
            employment = self.entities.get('employment', {})
            insurance = self.entities.get('insurance', [])
            accounts = self.entities.get('accounts', [])
            
            # Analyze life insurance adequacy
            life_insurance_analysis = self._analyze_life_insurance_adequacy(profile, employment, insurance)
            
            # Analyze emergency fund adequacy
            emergency_fund_analysis = self._analyze_emergency_fund_adequacy(accounts, cash_flow)
            
            # Analyze disability insurance
            disability_insurance_analysis = self._analyze_disability_insurance(employment, insurance)
            
            # Identify risk gaps
            risk_gaps = self._identify_risk_gaps(
                life_insurance_analysis, emergency_fund_analysis, disability_insurance_analysis
            )
            
            # Generate insurance recommendations
            insurance_recommendations = self._generate_insurance_recommendations(risk_gaps)
            
            # Build risk analysis
            self.risk_analysis = {
                "life_insurance_analysis": life_insurance_analysis,
                "emergency_fund_analysis": emergency_fund_analysis,
                "disability_insurance_analysis": disability_insurance_analysis,
                "risk_gaps": risk_gaps,
                "insurance_recommendations": insurance_recommendations,
                "overall_risk_score": self._calculate_overall_risk_score(),
                "protection_adequacy_score": self._calculate_protection_adequacy_score()
            }
            
            logger.info("Risk and insurance analysis completed successfully")
            return self.risk_analysis
            
        except Exception as e:
            logger.error(f"Error during risk and insurance analysis: {str(e)}")
            raise

    def _analyze_life_insurance_adequacy(self, profile: Dict, employment: Dict, insurance: List[Dict]) -> Dict[str, Any]:
        """Analyze life insurance coverage adequacy"""
        # Calculate income replacement needs
        alex_salary = employment.get('salary_gross_annual', 0)
        partner_salary = employment.get('partner_employment', {}).get('salary_gross_annual', 0)
        
        # Calculate total debt
        total_debt = self.financial_snapshot.get('liabilities', {}).get('total', 0)
        
        # Calculate funeral and final expenses
        final_expenses = 25000  # Standard estimate
        
        # Calculate education funding needs
        children_count = profile.get('children_count', 0)
        education_funding = children_count * 100000  # $100k per child for college
        
        # Calculate income replacement needs (10x annual income)
        income_replacement_needs = (alex_salary + partner_salary) * 10
        
        # Total life insurance need
        total_life_insurance_need = total_debt + final_expenses + education_funding + income_replacement_needs
        
        # Check current life insurance coverage
        current_life_coverage = 0
        for policy in insurance:
            if policy.get('insurance__type') == 'life':
                current_life_coverage += policy.get('insurance__death_benefit', 0)
        
        # Calculate coverage gap
        coverage_gap = max(0, total_life_insurance_need - current_life_coverage)
        
        # Determine adequacy
        coverage_ratio = current_life_coverage / total_life_insurance_need if total_life_insurance_need > 0 else 0
        
        if coverage_ratio >= 0.8:
            adequacy_status = "adequate"
        elif coverage_ratio >= 0.5:
            adequacy_status = "moderate"
        else:
            adequacy_status = "inadequate"
        
        return {
            "total_need": total_life_insurance_need,
            "current_coverage": current_life_coverage,
            "coverage_gap": coverage_gap,
            "coverage_ratio": coverage_ratio,
            "adequacy_status": adequacy_status,
            "recommendation": self._generate_life_insurance_recommendation(coverage_gap, adequacy_status)
        }

    def _generate_life_insurance_recommendation(self, coverage_gap: float, adequacy_status: str) -> str:
        """Generate life insurance recommendation"""
        if adequacy_status == "adequate":
            return "Life insurance coverage is adequate"
        elif adequacy_status == "moderate":
            return f"Consider increasing coverage by ${coverage_gap:,.0f} to reach adequate levels"
        else:
            return f"Significant coverage gap of ${coverage_gap:,.0f} - prioritize increasing life insurance coverage"

    def _analyze_emergency_fund_adequacy(self, accounts: List[Dict], cash_flow: Dict) -> Dict[str, Any]:
        """Analyze emergency fund adequacy"""
        # Calculate monthly expenses
        monthly_expenses = cash_flow.get('cash_flow_analysis', {}).get('monthly_expenses', {}).get('total', 0)
        
        # Target emergency fund (6 months of expenses)
        target_emergency_fund = monthly_expenses * config.ANALYSIS_PARAMS["emergency_fund_months"]
        
        # Calculate current emergency fund (cash and savings accounts)
        current_emergency_fund = 0
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type in ['checking', 'savings', 'high_yield_savings']:
                current_emergency_fund += account.get('accounts__balance', 0)
        
        # Calculate adequacy
        emergency_fund_adequacy = current_emergency_fund / target_emergency_fund if target_emergency_fund > 0 else 0
        
        if emergency_fund_adequacy >= 1.0:
            adequacy_status = "adequate"
        elif emergency_fund_adequacy >= 0.5:
            adequacy_status = "moderate"
        else:
            adequacy_status = "inadequate"
        
        # Calculate funding gap
        funding_gap = max(0, target_emergency_fund - current_emergency_fund)
        
        return {
            "target_emergency_fund": target_emergency_fund,
            "current_emergency_fund": current_emergency_fund,
            "funding_gap": funding_gap,
            "adequacy_ratio": emergency_fund_adequacy,
            "adequacy_status": adequacy_status,
            "recommendation": self._generate_emergency_fund_recommendation(funding_gap, adequacy_status)
        }

    def _generate_emergency_fund_recommendation(self, funding_gap: float, adequacy_status: str) -> str:
        """Generate emergency fund recommendation"""
        if adequacy_status == "adequate":
            return "Emergency fund is adequate"
        elif adequacy_status == "moderate":
            return f"Build emergency fund by ${funding_gap:,.0f} to reach target"
        else:
            return f"Prioritize building emergency fund - need ${funding_gap:,.0f} to reach target"

    def _analyze_disability_insurance(self, employment: Dict, insurance: List[Dict]) -> Dict[str, Any]:
        """Analyze disability insurance coverage"""
        # Check current disability coverage
        current_disability_coverage = 0
        for policy in insurance:
            if policy.get('insurance__type') == 'disability':
                current_disability_coverage += policy.get('insurance__monthly_benefit', 0)
        
        # Calculate income replacement need (60-70% of gross income)
        alex_salary = employment.get('salary_gross_annual', 0)
        partner_salary = employment.get('partner_employment', {}).get('salary_gross_annual', 0)
        
        total_income = alex_salary + partner_salary
        target_monthly_disability_benefit = (total_income * 0.65) / 12  # 65% replacement
        
        # Calculate adequacy
        if current_disability_coverage > 0:
            coverage_adequacy = current_disability_coverage / target_monthly_disability_benefit
        else:
            coverage_adequacy = 0
        
        if coverage_adequacy >= 0.8:
            adequacy_status = "adequate"
        elif coverage_adequacy >= 0.5:
            adequacy_status = "moderate"
        else:
            adequacy_status = "inadequate"
        
        # Calculate coverage gap
        coverage_gap = max(0, target_monthly_disability_benefit - current_disability_coverage)
        
        return {
            "target_monthly_benefit": target_monthly_disability_benefit,
            "current_coverage": current_disability_coverage,
            "coverage_gap": coverage_gap,
            "coverage_adequacy": coverage_adequacy,
            "adequacy_status": adequacy_status,
            "recommendation": self._generate_disability_recommendation(coverage_gap, adequacy_status)
        }

    def _generate_disability_recommendation(self, coverage_gap: float, adequacy_status: str) -> str:
        """Generate disability insurance recommendation"""
        if adequacy_status == "adequate":
            return "Disability insurance coverage is adequate"
        elif adequacy_status == "moderate":
            return f"Consider increasing disability coverage by ${coverage_gap:,.0f} monthly"
        else:
            return f"Significant disability coverage gap - prioritize obtaining coverage of ${coverage_gap:,.0f} monthly"

    def _identify_risk_gaps(self, life_insurance_analysis: Dict, emergency_fund_analysis: Dict,
                           disability_insurance_analysis: Dict) -> List[Dict[str, Any]]:
        """Identify overall risk gaps"""
        risk_gaps = []
        
        # Life insurance gaps
        if life_insurance_analysis.get('adequacy_status') != 'adequate':
            risk_gaps.append({
                "category": "life_insurance",
                "severity": "high" if life_insurance_analysis.get('adequacy_status') == 'inadequate' else "medium",
                "gap_description": f"Life insurance coverage gap: ${life_insurance_analysis.get('coverage_gap', 0):,.0f}",
                "priority": 1
            })
        
        # Emergency fund gaps
        if emergency_fund_analysis.get('adequacy_status') != 'adequate':
            risk_gaps.append({
                "category": "emergency_fund",
                "severity": "high" if emergency_fund_analysis.get('adequacy_status') == 'inadequate' else "medium",
                "gap_description": f"Emergency fund gap: ${emergency_fund_analysis.get('funding_gap', 0):,.0f}",
                "priority": 2
            })
        
        # Disability insurance gaps
        if disability_insurance_analysis.get('adequacy_status') != 'adequate':
            risk_gaps.append({
                "category": "disability_insurance",
                "severity": "high" if disability_insurance_analysis.get('adequacy_status') == 'inadequate' else "medium",
                "gap_description": f"Disability coverage gap: ${disability_insurance_analysis.get('coverage_gap', 0):,.0f} monthly",
                "priority": 3
            })
        
        # Sort by priority
        risk_gaps.sort(key=lambda x: x['priority'])
        
        return risk_gaps

    def _generate_insurance_recommendations(self, risk_gaps: List[Dict]) -> List[Dict[str, Any]]:
        """Generate comprehensive insurance recommendations"""
        recommendations = []
        
        for gap in risk_gaps:
            if gap['category'] == 'life_insurance':
                recommendations.append({
                    "priority": gap['priority'],
                    "category": "Life Insurance",
                    "action": "Increase life insurance coverage",
                    "timeline": "Immediate",
                    "estimated_cost": "Varies by age and health"
                })
            
            elif gap['category'] == 'emergency_fund':
                recommendations.append({
                    "priority": gap['priority'],
                    "category": "Emergency Fund",
                    "action": "Build emergency fund",
                    "timeline": "3-6 months",
                    "estimated_cost": "Monthly savings allocation"
                })
            
            elif gap['category'] == 'disability_insurance':
                recommendations.append({
                    "priority": gap['priority'],
                    "category": "Disability Insurance",
                    "action": "Obtain or increase disability coverage",
                    "timeline": "Immediate",
                    "estimated_cost": "1-3% of income"
                })
        
        return recommendations

    def _calculate_overall_risk_score(self) -> float:
        """Calculate overall risk score (0-100, higher = higher risk)"""
        risk_score = 0
        
        # Life insurance risk (30% weight)
        life_analysis = self.risk_analysis.get('life_insurance_analysis', {})
        if life_analysis.get('adequacy_status') == 'inadequate':
            risk_score += 30
        elif life_analysis.get('adequacy_status') == 'moderate':
            risk_score += 15
        
        # Emergency fund risk (25% weight)
        emergency_analysis = self.risk_analysis.get('emergency_fund_analysis', {})
        if emergency_analysis.get('adequacy_status') == 'inadequate':
            risk_score += 25
        elif emergency_analysis.get('adequacy_status') == 'moderate':
            risk_score += 12.5
        
        # Disability insurance risk (25% weight)
        disability_analysis = self.risk_analysis.get('disability_insurance_analysis', {})
        if disability_analysis.get('adequacy_status') == 'inadequate':
            risk_score += 25
        elif disability_analysis.get('adequacy_status') == 'moderate':
            risk_score += 12.5
        
        return min(risk_score, 100)

    def _calculate_protection_adequacy_score(self) -> float:
        """Calculate protection adequacy score (0-100, higher = better protection)"""
        # Inverse of risk score
        risk_score = self._calculate_overall_risk_score()
        return max(0, 100 - risk_score)

    def get_risk_analysis_summary(self) -> str:
        """Return a human-readable risk analysis summary"""
        summary = f"""
        Risk & Insurance Analysis Summary:
        
        LIFE INSURANCE ANALYSIS:
        """
        
        life_analysis = self.risk_analysis.get('life_insurance_analysis', {})
        summary += f"""
          Total Need: ${life_analysis.get('total_need', 0):,.2f}
          Current Coverage: ${life_analysis.get('current_coverage', 0):,.2f}
          Coverage Gap: ${life_analysis.get('coverage_gap', 0):,.2f}
          Adequacy: {life_analysis.get('adequacy_status', 'N/A')}
          Recommendation: {life_analysis.get('recommendation', 'N/A')}
        """
        
        summary += f"""
        
        EMERGENCY FUND ANALYSIS:
        """
        
        emergency_analysis = self.risk_analysis.get('emergency_fund_analysis', {})
        summary += f"""
          Target: ${emergency_analysis.get('target_emergency_fund', 0):,.2f}
          Current: ${emergency_analysis.get('current_emergency_fund', 0):,.2f}
          Funding Gap: ${emergency_analysis.get('funding_gap', 0):,.2f}
          Adequacy: {emergency_analysis.get('adequacy_status', 'N/A')}
          Recommendation: {emergency_analysis.get('recommendation', 'N/A')}
        """
        
        summary += f"""
        
        DISABILITY INSURANCE ANALYSIS:
        """
        
        disability_analysis = self.risk_analysis.get('disability_insurance_analysis', {})
        summary += f"""
          Target Monthly Benefit: ${disability_analysis.get('target_monthly_benefit', 0):,.2f}
          Current Coverage: ${disability_analysis.get('current_coverage', 0):,.2f}
          Coverage Gap: ${disability_analysis.get('coverage_gap', 0):,.2f}
          Adequacy: {disability_analysis.get('adequacy_status', 'N/A')}
          Recommendation: {disability_analysis.get('recommendation', 'N/A')}
        """
        
        summary += f"""
        
        RISK ASSESSMENT:
        Overall Risk Score: {self.risk_analysis.get('overall_risk_score', 0):.0f}/100
        Protection Adequacy Score: {self.risk_analysis.get('protection_adequacy_score', 0):.0f}/100
        
        RISK GAPS IDENTIFIED:
        """
        
        risk_gaps = self.risk_analysis.get('risk_gaps', [])
        for gap in risk_gaps:
            summary += f"  • {gap['gap_description']} (Priority: {gap['priority']}, Severity: {gap['severity']})\n"
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities, financial snapshot, and cash flow from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    snapshot_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/financial_snapshot_output.json"
    cashflow_path = sys.argv[3] if len(sys.argv) > 3 else f"{config.OUTPUT_DIR}/cash_flow_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    with open(snapshot_path, "r") as f:
        snapshot_data = json.load(f)
        financial_snapshot = snapshot_data.get("snapshot", {})
    
    with open(cashflow_path, "r") as f:
        cashflow_data = json.load(f)
        cash_flow = cashflow_data
    
    agent = RiskInsuranceAgent(entities, financial_snapshot, cash_flow)
    risk_analysis = agent.analyze_risk_and_insurance()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/risk_insurance_output.json", "w") as f:
        json.dump(risk_analysis, f, indent=2)
    
    print(agent.get_risk_analysis_summary())
    print(f"Risk and insurance analysis output saved to {config.OUTPUT_DIR}/risk_insurance_output.json")
