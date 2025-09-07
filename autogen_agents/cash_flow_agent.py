"""
Cash Flow Agent using AutoGen Framework
Purpose: Compute recurring inflows/outflows and net surplus.
Outputs: monthly_income_breakdown, monthly_expense_breakdown, net_monthly_cashflow, flags
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CashFlowAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any], financial_snapshot: Dict[str, Any]):
        super().__init__(
            name="CashFlowAgent",
            system_message=config.AGENT_CONFIGS["cash_flow"]["system_message"],
            llm_config=config.AGENT_CONFIGS["cash_flow"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.financial_snapshot = financial_snapshot
        self.cash_flow_analysis = {}

    def analyze_cash_flow(self) -> Dict[str, Any]:
        """
        Analyze recurring cash flows and compute monthly metrics
        Returns: Complete cash flow analysis
        """
        try:
            logger.info("Starting cash flow analysis...")
            
            # Extract required data
            recurring_cashflows = self.entities.get('recurring_cashflows', [])
            liabilities = self.entities.get('liabilities', [])
            employment = self.entities.get('employment', {})
            partner_employment = self.entities.get('partner_employment', {})
            
            # Compute monthly income breakdown
            monthly_income = self._compute_monthly_income(employment, partner_employment)
            
            # Compute monthly expense breakdown
            monthly_expenses = self._compute_monthly_expenses(recurring_cashflows, liabilities)
            
            # Compute net monthly cash flow
            net_monthly_cashflow = monthly_income["total"] - monthly_expenses["total"]
            
            # Build cash flow analysis
            self.cash_flow_analysis = {
                "monthly_income": monthly_income,
                "monthly_expenses": monthly_expenses,
                "net_monthly_cashflow": net_monthly_cashflow,
                "savings_rate": (net_monthly_cashflow * 12) / self.financial_snapshot.get("income", {}).get("household_annual", 1),
                "flags": self._identify_flags(recurring_cashflows, monthly_expenses),
                "frequency_normalization": self._get_frequency_normalization_notes()
            }
            
            logger.info("Cash flow analysis completed successfully")
            return self.cash_flow_analysis
            
        except Exception as e:
            logger.error(f"Error during cash flow analysis: {str(e)}")
            raise

    def _compute_monthly_income(self, employment: Dict, partner_employment: Dict) -> Dict[str, float]:
        """Compute monthly income breakdown"""
        # Alex's monthly income
        alex_salary = employment.get('salary_gross_annual', 0)
        alex_bonus = employment.get('expected_bonus_annual', 0)
        alex_rsu = employment.get('stock_comp', {}).get('rsu_annual_grant_value', 0)
        alex_pay_frequency = employment.get('pay_frequency', 'monthly')
        
        # Partner's monthly income
        partner_salary = partner_employment.get('salary_gross_annual', 0)
        partner_pay_frequency = partner_employment.get('pay_frequency', 'monthly')
        
        # Normalize to monthly
        alex_monthly = self._normalize_frequency(alex_salary + alex_bonus + alex_rsu, alex_pay_frequency)
        partner_monthly = self._normalize_frequency(partner_salary, partner_pay_frequency)
        
        return {
            "alex": alex_monthly,
            "partner": partner_monthly,
            "total": alex_monthly + partner_monthly
        }

    def _compute_monthly_expenses(self, recurring_cashflows: List[Dict], liabilities: List[Dict]) -> Dict[str, float]:
        """Compute monthly expense breakdown"""
        expenses = {
            "housing": 0,
            "debt_payments": 0,
            "utilities": 0,
            "childcare": 0,
            "groceries": 0,
            "insurance": 0,
            "telecom": 0,
            "subscriptions": 0,
            "other": 0,
            "total": 0
        }
        
        # Process recurring cashflows
        for cashflow in recurring_cashflows:
            amount = cashflow.get('amount', 0)
            frequency = cashflow.get('frequency', 'monthly')
            category = cashflow.get('category', '').lower()
            needs_vs_wants = cashflow.get('needs_vs_wants', '')
            
            # Normalize amount to monthly
            monthly_amount = self._normalize_frequency(amount, frequency)
            
            # Categorize expenses
            if 'mortgage' in cashflow.get('name', '').lower() or 'housing' in category:
                expenses["housing"] += monthly_amount
            elif 'utilities' in category:
                expenses["utilities"] += monthly_amount
            elif 'childcare' in category:
                expenses["childcare"] += monthly_amount
            elif 'groceries' in category:
                expenses["groceries"] += monthly_amount
            elif 'insurance' in category:
                expenses["insurance"] += monthly_amount
            elif 'phone' in category or 'mobile' in category:
                expenses["telecom"] += monthly_amount
            elif 'streaming' in category or 'gym' in category:
                expenses["subscriptions"] += monthly_amount
            else:
                expenses["other"] += monthly_amount
        
        # Add liability payments
        for liability in liabilities:
            monthly_payment = liability.get('liabilities__monthly_payment', 0)
            liability_type = liability.get('liabilities__type', '')
            
            if liability_type == 'mortgage':
                expenses["housing"] += monthly_payment
            elif liability_type in ['auto_loan', 'student_loan']:
                expenses["debt_payments"] += monthly_payment
        
        # Calculate total
        expenses["total"] = sum(expenses.values())
        
        return expenses

    def _normalize_frequency(self, amount: float, frequency: str) -> float:
        """Normalize amounts to monthly equivalents"""
        frequency_lower = frequency.lower()
        
        if frequency_lower == 'monthly':
            return amount
        elif frequency_lower == 'biweekly':
            return amount * 26 / 12  # 26 pay periods per year
        elif frequency_lower == 'semimonthly':
            return amount * 2  # 2 pay periods per month
        elif frequency_lower == 'weekly':
            return amount * 52 / 12  # 52 weeks per year
        elif frequency_lower == 'annual':
            return amount / 12
        elif frequency_lower == 'quarterly':
            return amount / 3
        else:
            # Default to monthly if frequency is unknown
            logger.warning(f"Unknown frequency: {frequency}, defaulting to monthly")
            return amount

    def _identify_flags(self, recurring_cashflows: List[Dict], monthly_expenses: Dict) -> List[str]:
        """Identify potential issues or missing data"""
        flags = []
        
        # Check for missing or ambiguous cashflows
        if not recurring_cashflows:
            flags.append("No recurring cashflows found")
        
        # Check for missing expense categories
        if monthly_expenses.get("housing", 0) == 0:
            flags.append("Housing expenses not identified")
        
        if monthly_expenses.get("utilities", 0) == 0:
            flags.append("Utility expenses not identified")
        
        # Check for reasonable expense ratios
        total_expenses = monthly_expenses.get("total", 0)
        if total_expenses > 0:
            housing_ratio = monthly_expenses.get("housing", 0) / total_expenses
            if housing_ratio > 0.5:
                flags.append(f"Housing expenses are {housing_ratio:.1%} of total expenses (high)")
        
        return flags

    def _get_frequency_normalization_notes(self) -> Dict[str, str]:
        """Provide notes on frequency normalization"""
        return {
            "biweekly": "26 pay periods per year → monthly = amount × 26/12",
            "semimonthly": "2 pay periods per month → monthly = amount × 2",
            "weekly": "52 weeks per year → monthly = amount × 52/12",
            "annual": "1 payment per year → monthly = amount / 12",
            "quarterly": "4 payments per year → monthly = amount / 3"
        }

    def get_cash_flow_summary(self) -> str:
        """Return a human-readable cash flow summary"""
        summary = f"""
        Cash Flow Analysis Summary:
        
        MONTHLY INCOME:
        Alex: ${self.cash_flow_analysis.get('monthly_income', {}).get('alex', 0):,.2f}
        Partner: ${self.cash_flow_analysis.get('monthly_income', {}).get('partner', 0):,.2f}
        Total: ${self.cash_flow_analysis.get('monthly_income', {}).get('total', 0):,.2f}
        
        MONTHLY EXPENSES:
        Housing: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('housing', 0):,.2f}
        Debt Payments: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('debt_payments', 0):,.2f}
        Utilities: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('utilities', 0):,.2f}
        Childcare: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('childcare', 0):,.2f}
        Groceries: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('groceries', 0):,.2f}
        Insurance: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('insurance', 0):,.2f}
        Telecom: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('telecom', 0):,.2f}
        Subscriptions: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('subscriptions', 0):,.2f}
        Other: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('other', 0):,.2f}
        Total: ${self.cash_flow_analysis.get('monthly_expenses', {}).get('total', 0):,.2f}
        
        NET MONTHLY CASH FLOW: ${self.cash_flow_analysis.get('net_monthly_cashflow', 0):,.2f}
        SAVINGS RATE: {self.cash_flow_analysis.get('savings_rate', 0):.1%}
        
        FLAGS: {', '.join(self.cash_flow_analysis.get('flags', [])) if self.cash_flow_analysis.get('flags') else 'None'}
        """
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities and financial snapshot from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    snapshot_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/financial_snapshot_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    with open(snapshot_path, "r") as f:
        snapshot_data = json.load(f)
        financial_snapshot = snapshot_data.get("snapshot", {})
    
    agent = CashFlowAgent(entities, financial_snapshot)
    cash_flow_analysis = agent.analyze_cash_flow()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/cash_flow_output.json", "w") as f:
        json.dump(cash_flow_analysis, f, indent=2)
    
    print(agent.get_cash_flow_summary())
    print(f"Cash flow analysis output saved to {config.OUTPUT_DIR}/cash_flow_output.json")
