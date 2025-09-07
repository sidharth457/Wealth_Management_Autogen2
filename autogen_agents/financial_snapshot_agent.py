"""
Financial Snapshot Agent using AutoGen Framework
Purpose: Build the top-down financial picture.
Outputs: financial_snapshot, metrics
"""
import json
import logging
from typing import Dict, Any, Tuple
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinancialSnapshotAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any]):
        super().__init__(
            name="FinancialSnapshotAgent",
            system_message=config.AGENT_CONFIGS["financial_snapshot"]["system_message"],
            llm_config=config.AGENT_CONFIGS["financial_snapshot"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.snapshot = {}
        self.metrics = {}

    def compute_snapshot(self) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Compute comprehensive financial snapshot and metrics
        Returns: (financial_snapshot, metrics)
        """
        try:
            logger.info("Starting financial snapshot computation...")
            
            # Extract required data
            accounts = self.entities.get('accounts', [])
            liabilities = self.entities.get('liabilities', [])
            property_obj = self.entities.get('property', [{}])[0] if self.entities.get('property') else {}
            employment = self.entities.get('employment', {})
            partner_employment = self.entities.get('partner_employment', {})
            
            # Compute asset totals
            assets = self._compute_assets(accounts)
            
            # Compute liability totals
            liability_totals = self._compute_liabilities(liabilities)
            
            # Compute net worth
            net_worth = self._compute_net_worth(assets, liability_totals, property_obj)
            
            # Compute income metrics
            income_metrics = self._compute_income_metrics(employment, partner_employment)
            
            # Build snapshot
            self.snapshot = {
                "assets": assets,
                "liabilities": liability_totals,
                "net_worth": net_worth,
                "income": income_metrics
            }
            
            # Build metrics
            self.metrics = {
                "net_worth_ex_home": net_worth["excluding_home"],
                "net_worth_incl_home": net_worth["including_home"],
                "home_equity": net_worth["home_equity"],
                "alex_annual": income_metrics["alex_annual"],
                "partner_annual": income_metrics["partner_annual"],
                "household_annual": income_metrics["household_annual"],
                "monthly_gross": income_metrics["monthly_gross"],
                "savings_rate": self._compute_savings_rate(income_metrics["household_annual"]),
                "debt_to_income_ratio": self._compute_debt_to_income_ratio(liability_totals["total"], income_metrics["monthly_gross"]),
                "housing_ratio": self._compute_housing_ratio(liability_totals["mortgage"], income_metrics["monthly_gross"])
            }
            
            logger.info("Financial snapshot computation completed successfully")
            return self.snapshot, self.metrics
            
        except Exception as e:
            logger.error(f"Error during financial snapshot computation: {str(e)}")
            raise

    def _compute_assets(self, accounts: list) -> Dict[str, Any]:
        """Compute asset totals by category"""
        assets = {
            "cash": 0,
            "hysa": 0,
            "investments": 0,
            "by_type": {},
            "property": 0
        }
        
        # Initialize account type totals
        account_types = ['401k', 'roth', 'taxable', 'hsa', '529', 'checking', 'savings', 'high_yield_savings']
        for acc_type in account_types:
            assets["by_type"][acc_type] = 0
        
        # Sum balances by account type
        for account in accounts:
            acc_type = account.get('accounts__type', '')
            balance = account.get('accounts__balance', 0)
            
            if acc_type in ['checking', 'savings']:
                assets["cash"] += balance
                assets["by_type"][acc_type] = balance
            elif acc_type == 'high_yield_savings':
                assets["hysa"] += balance
                assets["by_type"][acc_type] = balance
            elif acc_type in ['401k', 'roth', 'taxable', 'hsa', '529']:
                assets["investments"] += balance
                assets["by_type"][acc_type] = balance
        
        return assets

    def _compute_liabilities(self, liabilities: list) -> Dict[str, Any]:
        """Compute liability totals by category"""
        liability_totals = {
            "mortgage": 0,
            "auto": 0,
            "student": 0,
            "other": 0,
            "total": 0
        }
        
        for liability in liabilities:
            liability_type = liability.get('liabilities__type', '')
            balance = liability.get('liabilities__current_balance', 0)
            
            if liability_type == 'mortgage':
                liability_totals["mortgage"] += balance
            elif liability_type == 'auto_loan':
                liability_totals["auto"] += balance
            elif liability_type == 'student_loan':
                liability_totals["student"] += balance
            else:
                liability_totals["other"] += balance
            
            liability_totals["total"] += balance
        
        return liability_totals

    def _compute_net_worth(self, assets: Dict, liabilities: Dict, property_obj: Dict) -> Dict[str, Any]:
        """Compute net worth calculations"""
        property_value = property_obj.get('property__estimated_value', 0)
        mortgage_balance = liabilities.get("mortgage", 0)
        
        # Net worth excluding home
        net_worth_ex_home = (assets["cash"] + assets["hysa"] + assets["investments"] - 
                            (liabilities["auto"] + liabilities["student"] + liabilities["other"]))
        
        # Net worth including home
        net_worth_incl_home = net_worth_ex_home + property_value - mortgage_balance
        
        # Home equity
        home_equity = property_value - mortgage_balance
        
        return {
            "excluding_home": net_worth_ex_home,
            "including_home": net_worth_incl_home,
            "home_equity": home_equity
        }

    def _compute_income_metrics(self, employment: Dict, partner_employment: Dict) -> Dict[str, Any]:
        """Compute income metrics"""
        # Alex's annual income
        alex_salary = employment.get('salary_gross_annual', 0)
        alex_bonus = employment.get('expected_bonus_annual', 0)
        alex_rsu = employment.get('stock_comp', {}).get('rsu_annual_grant_value', 0)
        alex_annual = alex_salary + alex_bonus + alex_rsu
        
        # Partner's annual income
        partner_annual = partner_employment.get('salary_gross_annual', 0)
        
        # Household income
        household_annual = alex_annual + partner_annual
        monthly_gross = household_annual / 12.0
        
        return {
            "alex_annual": alex_annual,
            "partner_annual": partner_annual,
            "household_annual": household_annual,
            "monthly_gross": monthly_gross
        }

    def _compute_savings_rate(self, household_annual: float) -> float:
        """Compute savings rate (placeholder - will be updated by cash flow agent)"""
        # This will be updated when cash flow analysis is complete
        return 0.0

    def _compute_debt_to_income_ratio(self, total_debt: float, monthly_gross: float) -> float:
        """Compute debt-to-income ratio"""
        if monthly_gross > 0:
            return total_debt / (monthly_gross * 12)
        return 0.0

    def _compute_housing_ratio(self, mortgage_payment: float, monthly_gross: float) -> float:
        """Compute housing ratio"""
        if monthly_gross > 0:
            return mortgage_payment / monthly_gross
        return 0.0

    def get_snapshot_summary(self) -> str:
        """Return a human-readable snapshot summary"""
        summary = f"""
        Financial Snapshot Summary:
        
        ASSETS:
        Cash & Checking: ${self.snapshot.get('assets', {}).get('cash', 0):,.2f}
        High-Yield Savings: ${self.snapshot.get('assets', {}).get('hysa', 0):,.2f}
        Investments: ${self.snapshot.get('assets', {}).get('investments', 0):,.2f}
        Property: ${self.snapshot.get('assets', {}).get('property', 0):,.2f}
        
        LIABILITIES:
        Mortgage: ${self.snapshot.get('liabilities', {}).get('mortgage', 0):,.2f}
        Auto Loans: ${self.snapshot.get('liabilities', {}).get('auto', 0):,.2f}
        Student Loans: ${self.snapshot.get('liabilities', {}).get('student', 0):,.2f}
        Other: ${self.snapshot.get('liabilities', {}).get('other', 0):,.2f}
        
        NET WORTH:
        Excluding Home: ${self.metrics.get('net_worth_ex_home', 0):,.2f}
        Including Home: ${self.metrics.get('net_worth_incl_home', 0):,.2f}
        Home Equity: ${self.metrics.get('home_equity', 0):,.2f}
        
        INCOME:
        Alex Annual: ${self.metrics.get('alex_annual', 0):,.2f}
        Partner Annual: ${self.metrics.get('partner_annual', 0):,.2f}
        Household Annual: ${self.metrics.get('household_annual', 0):,.2f}
        Monthly Gross: ${self.metrics.get('monthly_gross', 0):,.2f}
        
        RATIOS:
        Debt-to-Income: {self.metrics.get('debt_to_income_ratio', 0):.2f}
        Housing Ratio: {self.metrics.get('housing_ratio', 0):.2f}
        """
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    agent = FinancialSnapshotAgent(entities)
    snapshot, metrics = agent.compute_snapshot()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/financial_snapshot_output.json", "w") as f:
        json.dump({
            "snapshot": snapshot,
            "metrics": metrics
        }, f, indent=2)
    
    print(agent.get_snapshot_summary())
    print(f"Financial snapshot output saved to {config.OUTPUT_DIR}/financial_snapshot_output.json")
