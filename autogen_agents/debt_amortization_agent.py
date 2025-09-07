"""
Debt & Amortization Agent using AutoGen Framework
Purpose: Debt structure and payoff insights.
Outputs: debt_summary per liability, payoff_options and priorities
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DebtAmortizationAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any]):
        super().__init__(
            name="DebtAmortizationAgent",
            system_message=config.AGENT_CONFIGS["debt_amortization"]["system_message"],
            llm_config=config.AGENT_CONFIGS["debt_amortization"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.debt_analysis = {}

    def analyze_debt_structure(self) -> Dict[str, Any]:
        """
        Analyze debt structure and provide payoff insights
        Returns: Complete debt analysis with recommendations
        """
        try:
            logger.info("Starting debt structure analysis...")
            
            # Extract liabilities
            liabilities = self.entities.get('liabilities', [])
            
            # Analyze each liability
            debt_summary = self._analyze_individual_liabilities(liabilities)
            
            # Generate payoff priorities
            payoff_priorities = self._generate_payoff_priorities(debt_summary)
            
            # Calculate overall debt metrics
            overall_metrics = self._calculate_overall_debt_metrics(debt_summary)
            
            # Build debt analysis
            self.debt_analysis = {
                "debt_summary": debt_summary,
                "payoff_priorities": payoff_priorities,
                "overall_metrics": overall_metrics,
                "recommendations": self._generate_debt_recommendations(debt_summary, payoff_priorities)
            }
            
            logger.info("Debt structure analysis completed successfully")
            return self.debt_analysis
            
        except Exception as e:
            logger.error(f"Error during debt structure analysis: {str(e)}")
            raise

    def _analyze_individual_liabilities(self, liabilities: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze each individual liability"""
        debt_summary = []
        
        for liability in liabilities:
            liability_type = liability.get('liabilities__type', '')
            current_balance = liability.get('liabilities__current_balance', 0)
            interest_rate = liability.get('liabilities__interest_rate_apr', 0)
            monthly_payment = liability.get('liabilities__monthly_payment', 0)
            term_months = liability.get('liabilities__term_months', 0)
            
            # Calculate payoff horizon
            payoff_horizon = self._calculate_payoff_horizon(
                current_balance, monthly_payment, interest_rate, term_months
            )
            
            # Calculate interest burden
            interest_burden = self._calculate_interest_burden(
                current_balance, interest_rate, payoff_horizon
            )
            
            # Determine if refinancing opportunity exists
            refinance_opportunity = self._assess_refinance_opportunity(
                interest_rate, current_balance, liability_type
            )
            
            debt_info = {
                "liability_id": liability.get('liabilities__liability_id', ''),
                "type": liability_type,
                "current_balance": current_balance,
                "interest_rate_apr": interest_rate,
                "monthly_payment": monthly_payment,
                "term_months": term_months,
                "payoff_horizon_months": payoff_horizon,
                "payoff_horizon_years": payoff_horizon / 12 if payoff_horizon > 0 else 0,
                "interest_burden": interest_burden,
                "refinance_opportunity": refinance_opportunity,
                "tax_deductible": self._is_tax_deductible(liability_type),
                "priority_score": self._calculate_priority_score(interest_rate, liability_type)
            }
            
            debt_summary.append(debt_info)
        
        return debt_summary

    def _calculate_payoff_horizon(self, balance: float, monthly_payment: float, 
                                 interest_rate: float, term_months: int) -> float:
        """Calculate payoff horizon in months"""
        if monthly_payment <= 0 or balance <= 0:
            return 0
        
        # Simple approximation: balance / monthly_payment
        # More accurate calculation would use amortization formula
        if interest_rate > 0:
            # Use simplified amortization formula
            monthly_rate = interest_rate / 12 / 100
            if monthly_rate > 0:
                # N = -log(1 - (P * r) / A) / log(1 + r)
                # where N = number of payments, P = principal, r = monthly rate, A = payment
                try:
                    import math
                    if monthly_payment > balance * monthly_rate:
                        payoff_months = -math.log(1 - (balance * monthly_rate) / monthly_payment) / math.log(1 + monthly_rate)
                        return min(payoff_months, term_months) if term_months > 0 else payoff_months
                except:
                    pass
        
        # Fallback to simple division
        return balance / monthly_payment

    def _calculate_interest_burden(self, balance: float, interest_rate: float, 
                                  payoff_months: float) -> float:
        """Calculate approximate interest burden"""
        if balance <= 0 or interest_rate <= 0:
            return 0
        
        # Simple approximation: average balance * rate * time
        monthly_rate = interest_rate / 12 / 100
        avg_balance = balance / 2  # Approximate average balance over time
        interest_burden = avg_balance * monthly_rate * payoff_months
        
        return interest_burden

    def _assess_refinance_opportunity(self, current_rate: float, balance: float, 
                                     liability_type: str) -> Dict[str, Any]:
        """Assess if refinancing opportunity exists"""
        if liability_type != 'mortgage' or balance < 100000:  # Focus on significant mortgages
            return {"opportunity": False, "reason": "Not applicable"}
        
        # Current market rates (this would come from external service)
        current_market_rate = 0.045  # 4.5% as of 2025
        
        if current_rate > current_market_rate + 0.01:  # 1% spread
            potential_savings = self._calculate_refinance_savings(
                balance, current_rate, current_market_rate
            )
            return {
                "opportunity": True,
                "current_rate": current_rate,
                "market_rate": current_market_rate,
                "potential_savings": potential_savings,
                "recommendation": "Consider refinancing"
            }
        
        return {"opportunity": False, "reason": "Rate already competitive"}

    def _calculate_refinance_savings(self, balance: float, current_rate: float, 
                                   market_rate: float) -> float:
        """Calculate potential monthly savings from refinancing"""
        current_monthly = self._calculate_monthly_payment(balance, current_rate, 360)
        new_monthly = self._calculate_monthly_payment(balance, market_rate, 360)
        
        return current_monthly - new_monthly

    def _calculate_monthly_payment(self, principal: float, annual_rate: float, 
                                 term_months: int) -> float:
        """Calculate monthly payment using amortization formula"""
        if annual_rate <= 0 or term_months <= 0:
            return 0
        
        monthly_rate = annual_rate / 12 / 100
        if monthly_rate == 0:
            return principal / term_months
        
        # P = L[c(1 + c)^n]/[(1 + c)^n - 1]
        # where P = payment, L = loan amount, c = monthly rate, n = number of payments
        try:
            import math
            payment = principal * (monthly_rate * (1 + monthly_rate)**term_months) / ((1 + monthly_rate)**term_months - 1)
            return payment
        except:
            return 0

    def _is_tax_deductible(self, liability_type: str) -> bool:
        """Determine if interest is tax deductible"""
        deductible_types = ['mortgage', 'home_equity', 'student_loan']
        return liability_type in deductible_types

    def _calculate_priority_score(self, interest_rate: float, liability_type: str) -> float:
        """Calculate priority score for payoff (higher = higher priority)"""
        base_score = interest_rate
        
        # Adjust for non-deductible debt
        if not self._is_tax_deductible(liability_type):
            base_score *= 1.2  # 20% boost for non-deductible debt
        
        # Adjust for debt type
        if liability_type == 'credit_card':
            base_score *= 1.5  # 50% boost for credit cards
        elif liability_type == 'personal_loan':
            base_score *= 1.3  # 30% boost for personal loans
        
        return base_score

    def _generate_payoff_priorities(self, debt_summary: List[Dict]) -> List[Dict[str, Any]]:
        """Generate payoff priorities based on analysis"""
        # Sort by priority score (descending)
        sorted_debts = sorted(debt_summary, key=lambda x: x['priority_score'], reverse=True)
        
        priorities = []
        for i, debt in enumerate(sorted_debts):
            priority = {
                "rank": i + 1,
                "liability_id": debt['liability_id'],
                "type": debt['type'],
                "current_balance": debt['current_balance'],
                "interest_rate": debt['interest_rate_apr'],
                "priority_score": debt['priority_score'],
                "reason": self._get_priority_reason(debt),
                "monthly_allocation_recommended": self._calculate_monthly_allocation(debt)
            }
            priorities.append(priority)
        
        return priorities

    def _get_priority_reason(self, debt: Dict) -> str:
        """Get reason for priority ranking"""
        if debt['type'] == 'credit_card':
            return "High interest rate, non-deductible"
        elif debt['type'] == 'personal_loan':
            return "High interest rate, non-deductible"
        elif debt['type'] == 'auto_loan':
            return "Moderate interest rate, non-deductible"
        elif debt['type'] == 'student_loan':
            return "Moderate interest rate, potentially deductible"
        elif debt['type'] == 'mortgage':
            return "Lower interest rate, tax deductible"
        else:
            return "Standard priority based on interest rate"

    def _calculate_monthly_allocation(self, debt: Dict) -> float:
        """Calculate recommended monthly allocation for debt payoff"""
        # Base allocation: 10% of monthly surplus
        base_allocation = 1000  # This would come from cash flow analysis
        
        # Adjust based on priority score
        priority_multiplier = min(debt['priority_score'] / 0.10, 3.0)  # Cap at 3x
        
        return base_allocation * priority_multiplier

    def _calculate_overall_debt_metrics(self, debt_summary: List[Dict]) -> Dict[str, Any]:
        """Calculate overall debt metrics"""
        total_debt = sum(d['current_balance'] for d in debt_summary)
        total_monthly_payments = sum(d['monthly_payment'] for d in debt_summary)
        avg_interest_rate = sum(d['current_balance'] * d['interest_rate_apr'] for d in debt_summary) / total_debt if total_debt > 0 else 0
        
        # Calculate weighted average interest rate
        weighted_avg_rate = sum(d['current_balance'] * d['interest_rate_apr'] for d in debt_summary) / total_debt if total_debt > 0 else 0
        
        return {
            "total_debt": total_debt,
            "total_monthly_payments": total_monthly_payments,
            "weighted_average_interest_rate": weighted_avg_rate,
            "number_of_liabilities": len(debt_summary),
            "debt_by_type": self._categorize_debt_by_type(debt_summary)
        }

    def _categorize_debt_by_type(self, debt_summary: List[Dict]) -> Dict[str, float]:
        """Categorize debt by type"""
        debt_by_type = {}
        for debt in debt_summary:
            debt_type = debt['type']
            if debt_type not in debt_by_type:
                debt_by_type[debt_type] = 0
            debt_by_type[debt_type] += debt['current_balance']
        
        return debt_by_type

    def _generate_debt_recommendations(self, debt_summary: List[Dict], 
                                     payoff_priorities: List[Dict]) -> List[str]:
        """Generate actionable debt recommendations"""
        recommendations = []
        
        # High-interest debt recommendations
        high_interest_debts = [d for d in debt_summary if d['interest_rate_apr'] > 0.15]
        if high_interest_debts:
            recommendations.append("Prioritize paying off high-interest debt (15%+) to reduce interest burden")
        
        # Refinancing opportunities
        refinance_opportunities = [d for d in debt_summary if d['refinance_opportunity']['opportunity']]
        if refinance_opportunities:
            recommendations.append("Consider refinancing high-rate mortgages to reduce monthly payments")
        
        # Credit card debt
        credit_card_debt = [d for d in debt_summary if d['type'] == 'credit_card']
        if credit_card_debt:
            recommendations.append("Focus on eliminating credit card debt first due to high interest rates")
        
        # Student loan optimization
        student_loans = [d for d in debt_summary if d['type'] == 'student_loan']
        if student_loans:
            recommendations.append("Evaluate student loan repayment options and potential forgiveness programs")
        
        # Emergency fund consideration
        if any(d['priority_score'] > 0.20 for d in debt_summary):
            recommendations.append("Ensure emergency fund is established before aggressive debt payoff")
        
        return recommendations

    def get_debt_analysis_summary(self) -> str:
        """Return a human-readable debt analysis summary"""
        summary = f"""
        Debt Structure Analysis Summary:
        
        OVERALL METRICS:
        Total Debt: ${self.debt_analysis.get('overall_metrics', {}).get('total_debt', 0):,.2f}
        Total Monthly Payments: ${self.debt_analysis.get('overall_metrics', {}).get('total_monthly_payments', 0):,.2f}
        Weighted Average Interest Rate: {self.debt_analysis.get('overall_metrics', {}).get('weighted_average_interest_rate', 0):.2%}
        Number of Liabilities: {self.debt_analysis.get('overall_metrics', {}).get('number_of_liabilities', 0)}
        
        PAYOFF PRIORITIES:
        """
        
        priorities = self.debt_analysis.get('payoff_priorities', [])
        for priority in priorities[:5]:  # Show top 5
            summary += f"""
        {priority['rank']}. {priority['type'].title()} - ${priority['current_balance']:,.2f}
           Interest Rate: {priority['interest_rate']:.2%}
           Reason: {priority['reason']}
           Monthly Allocation: ${priority['monthly_allocation_recommended']:,.2f}
        """
        
        summary += f"""
        
        RECOMMENDATIONS:
        """
        recommendations = self.debt_analysis.get('recommendations', [])
        for i, rec in enumerate(recommendations, 1):
            summary += f"  {i}. {rec}\n"
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    agent = DebtAmortizationAgent(entities)
    debt_analysis = agent.analyze_debt_structure()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/debt_amortization_output.json", "w") as f:
        json.dump(debt_analysis, f, indent=2)
    
    print(agent.get_debt_analysis_summary())
    print(f"Debt amortization analysis output saved to {config.OUTPUT_DIR}/debt_amortization_output.json")
