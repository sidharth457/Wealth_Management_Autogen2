"""
Tax Analysis Agent using AutoGen Framework
Purpose: Tax optimization strategies.
Outputs: tax_opportunities[], estimated_savings
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaxAnalysisAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any], financial_snapshot: Dict[str, Any], 
                 cash_flow: Dict[str, Any], investments_result: Dict[str, Any]):
        super().__init__(
            name="TaxAnalysisAgent",
            system_message=config.AGENT_CONFIGS["tax_analysis"]["system_message"],
            llm_config=config.AGENT_CONFIGS["tax_analysis"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.financial_snapshot = financial_snapshot
        self.cash_flow = cash_flow
        self.investments_result = investments_result
        self.tax_analysis = {}

    def analyze_tax_optimization(self) -> Dict[str, Any]:
        """
        Analyze tax optimization opportunities and strategies
        Returns: Complete tax analysis with recommendations
        """
        try:
            logger.info("Starting tax optimization analysis...")
            
            # Extract relevant data
            employment = self.entities.get('employment', {})
            partner_employment = self.entities.get('partner_employment', {})
            accounts = self.entities.get('accounts', [])
            
            # Analyze 401(k) optimization opportunities
            retirement_optimization = self._analyze_retirement_optimization(employment, partner_employment)
            
            # Analyze HSA optimization
            hsa_optimization = self._analyze_hsa_optimization(employment, accounts)
            
            # Analyze Roth IRA opportunities
            roth_ira_analysis = self._analyze_roth_ira_opportunities(employment, partner_employment, accounts)
            
            # Analyze tax-loss harvesting opportunities
            tax_loss_harvesting = self._analyze_tax_loss_harvesting(accounts)
            
            # Analyze asset location optimization
            asset_location = self._analyze_asset_location_optimization(accounts)
            
            # Build tax analysis
            self.tax_analysis = {
                "retirement_optimization": retirement_optimization,
                "hsa_optimization": hsa_optimization,
                "roth_ira_analysis": roth_ira_analysis,
                "tax_loss_harvesting": tax_loss_harvesting,
                "asset_location": asset_location,
                "overall_tax_savings": self._calculate_overall_tax_savings(),
                "tax_efficiency_score": self._calculate_tax_efficiency_score()
            }
            
            logger.info("Tax optimization analysis completed successfully")
            return self.tax_analysis
            
        except Exception as e:
            logger.error(f"Error during tax optimization analysis: {str(e)}")
            raise

    def _analyze_retirement_optimization(self, employment: Dict, partner_employment: Dict) -> Dict[str, Any]:
        """Analyze 401(k) and retirement plan optimization opportunities"""
        # 2025 contribution limits
        employee_401k_limit = 23000  # Under 50
        catch_up_401k_limit = 7500   # 50+
        employer_match_limit = 0.06  # 6% of salary
        
        alex_salary = employment.get('salary_gross_annual', 0)
        partner_salary = partner_employment.get('salary_gross_annual', 0)
        
        # Calculate current contributions
        alex_current_401k = employment.get('retirement_contributions', {}).get('401k_employee_contribution', 0)
        partner_current_401k = partner_employment.get('retirement_contributions', {}).get('401k_employee_contribution', 0)
        
        # Calculate employer matches
        alex_employer_match = min(alex_salary * employer_match_limit, alex_current_401k)
        partner_employer_match = min(partner_salary * employer_match_limit, partner_current_401k)
        
        # Calculate optimization opportunities
        alex_remaining_401k = max(0, employee_401k_limit - alex_current_401k)
        partner_remaining_401k = max(0, employee_401k_limit - partner_current_401k)
        
        # Calculate tax savings
        marginal_tax_rate = 0.24  # 24% bracket for this income level
        alex_tax_savings = alex_remaining_401k * marginal_tax_rate
        partner_tax_savings = partner_remaining_401k * marginal_tax_rate
        
        return {
            "alex_401k_analysis": {
                "current_contribution": alex_current_401k,
                "employer_match": alex_employer_match,
                "remaining_contribution": alex_remaining_401k,
                "tax_savings": alex_tax_savings,
                "recommendation": "Maximize 401(k) contributions" if alex_remaining_401k > 0 else "Already maximizing"
            },
            "partner_401k_analysis": {
                "current_contribution": partner_current_401k,
                "employer_match": partner_employer_match,
                "remaining_contribution": partner_remaining_401k,
                "tax_savings": partner_tax_savings,
                "recommendation": "Maximize 401(k) contributions" if partner_remaining_401k > 0 else "Already maximizing"
            },
            "total_annual_tax_savings": alex_tax_savings + partner_tax_savings,
            "contribution_limits": {
                "employee_401k_limit": employee_401k_limit,
                "catch_up_401k_limit": catch_up_401k_limit,
                "employer_match_limit": employer_match_limit
            }
        }

    def _analyze_hsa_optimization(self, employment: Dict, accounts: Dict) -> Dict[str, Any]:
        """Analyze HSA optimization opportunities"""
        # 2025 HSA limits
        individual_hsa_limit = 4150
        family_hsa_limit = 8300
        catch_up_hsa_limit = 1000  # 55+
        
        # Check if HSA eligible (high deductible health plan)
        hsa_eligible = employment.get('health_insurance', {}).get('is_hdhp', False)
        
        if not hsa_eligible:
            return {
                "eligible": False,
                "reason": "Not enrolled in high deductible health plan",
                "recommendation": "Consider switching to HDHP to enable HSA contributions"
            }
        
        # Calculate current HSA contributions
        current_hsa_contribution = employment.get('retirement_contributions', {}).get('hsa_contribution', 0)
        
        # Determine contribution limit
        family_coverage = employment.get('health_insurance', {}).get('family_coverage', False)
        age = employment.get('profile', {}).get('age', 35)
        
        if family_coverage:
            contribution_limit = family_hsa_limit
        else:
            contribution_limit = individual_hsa_limit
        
        # Add catch-up contribution if eligible
        if age >= 55:
            contribution_limit += catch_up_hsa_limit
        
        # Calculate remaining contribution opportunity
        remaining_contribution = max(0, contribution_limit - current_hsa_contribution)
        
        # Calculate tax savings
        marginal_tax_rate = 0.24
        tax_savings = remaining_contribution * marginal_tax_rate
        
        return {
            "eligible": True,
            "contribution_limit": contribution_limit,
            "current_contribution": current_hsa_contribution,
            "remaining_contribution": remaining_contribution,
            "tax_savings": tax_savings,
            "family_coverage": family_coverage,
            "catch_up_eligible": age >= 55,
            "recommendation": f"Contribute additional ${remaining_contribution:,.0f} to HSA" if remaining_contribution > 0 else "Already maximizing HSA contributions"
        }

    def _analyze_roth_ira_opportunities(self, employment: Dict, partner_employment: Dict, 
                                      accounts: Dict) -> Dict[str, Any]:
        """Analyze Roth IRA eligibility and opportunities"""
        # 2025 Roth IRA income limits
        single_roth_limit = 146000
        married_roth_limit = 230000
        
        # Calculate modified adjusted gross income (MAGI)
        alex_salary = employment.get('salary_gross_annual', 0)
        partner_salary = partner_employment.get('salary_gross_annual', 0)
        total_income = alex_salary + partner_salary
        
        # Check marital status
        marital_status = self.entities.get('profile', {}).get('marital_status', 'single')
        
        if marital_status == 'married':
            roth_income_limit = married_roth_limit
            filing_status = "married_filing_jointly"
        else:
            roth_income_limit = single_roth_limit
            filing_status = "single"
        
        # Check Roth IRA eligibility
        roth_eligible = total_income < roth_income_limit
        
        # Calculate contribution limits
        roth_contribution_limit = 7000  # Under 50
        catch_up_roth_limit = 1000     # 50+
        
        alex_age = employment.get('profile', {}).get('age', 35)
        partner_age = partner_employment.get('profile', {}).get('age', 35)
        
        alex_roth_limit = roth_contribution_limit + (catch_up_roth_limit if alex_age >= 50 else 0)
        partner_roth_limit = roth_contribution_limit + (catch_up_roth_limit if partner_age >= 50 else 0)
        
        # Check current Roth IRA balances
        alex_roth_balance = self._get_roth_balance(accounts, 'alex')
        partner_roth_balance = self._get_roth_balance(accounts, 'partner')
        
        return {
            "roth_eligibility": {
                "eligible": roth_eligible,
                "total_income": total_income,
                "income_limit": roth_income_limit,
                "filing_status": filing_status,
                "excess_income": max(0, total_income - roth_income_limit)
            },
            "contribution_limits": {
                "alex_roth_limit": alex_roth_limit,
                "partner_roth_limit": partner_roth_limit,
                "standard_limit": roth_contribution_limit,
                "catch_up_limit": catch_up_roth_limit
            },
            "current_balances": {
                "alex_roth_balance": alex_roth_balance,
                "partner_roth_balance": partner_roth_balance
            },
            "recommendations": self._generate_roth_recommendations(roth_eligible, total_income, roth_income_limit)
        }

    def _get_roth_balance(self, accounts: List[Dict], person: str) -> float:
        """Get Roth IRA balance for a specific person"""
        for account in accounts:
            if (account.get('accounts__type') == 'roth' and 
                account.get('accounts__owner') == person):
                return account.get('accounts__balance', 0)
        return 0

    def _generate_roth_recommendations(self, roth_eligible: bool, total_income: float, 
                                     roth_income_limit: float) -> List[str]:
        """Generate Roth IRA recommendations"""
        recommendations = []
        
        if roth_eligible:
            recommendations.append("Eligible for Roth IRA contributions - maximize annual contributions")
            recommendations.append("Consider backdoor Roth IRA conversion if income approaches limit")
        else:
            excess = total_income - roth_income_limit
            recommendations.append(f"Income exceeds Roth IRA limit by ${excess:,.0f}")
            recommendations.append("Consider backdoor Roth IRA conversion strategy")
            recommendations.append("Focus on traditional IRA or 401(k) contributions")
        
        return recommendations

    def _analyze_tax_loss_harvesting(self, accounts: List[Dict]) -> Dict[str, Any]:
        """Analyze tax-loss harvesting opportunities"""
        # This would typically analyze actual holdings for losses
        # For now, provide general guidance
        
        taxable_accounts = [acc for acc in accounts if acc.get('accounts__type') == 'taxable']
        
        if not taxable_accounts:
            return {
                "opportunities": [],
                "recommendation": "No taxable accounts for tax-loss harvesting"
            }
        
        # General tax-loss harvesting guidance
        opportunities = [
            {
                "strategy": "Harvest losses in taxable accounts",
                "benefit": "Offset capital gains and up to $3,000 of ordinary income",
                "implementation": "Sell losing positions and buy similar (not identical) securities after 30 days"
            },
            {
                "strategy": "Consider wash sale rules",
                "benefit": "Avoid disallowed losses",
                "implementation": "Wait 30+ days before repurchasing substantially identical securities"
            }
        ]
        
        return {
            "opportunities": opportunities,
            "recommendation": "Review taxable accounts quarterly for tax-loss harvesting opportunities",
            "wash_sale_period": "30 days",
            "annual_loss_limit": 3000
        }

    def _analyze_asset_location_optimization(self, accounts: List[Dict]) -> Dict[str, Any]:
        """Analyze asset location optimization opportunities"""
        # Tax-efficient asset location strategy
        tax_advantaged_accounts = ['401k', 'roth', 'traditional_ira', 'hsa']
        taxable_accounts = ['taxable']
        
        # Current asset allocation by account type
        tax_advantaged_assets = 0
        taxable_assets = 0
        
        for account in accounts:
            balance = account.get('accounts__balance', 0)
            account_type = account.get('accounts__type', '')
            
            if account_type in tax_advantaged_accounts:
                tax_advantaged_assets += balance
            elif account_type in taxable_accounts:
                taxable_assets += balance
        
        # Asset location recommendations
        recommendations = [
            "Hold bonds and REITs in tax-advantaged accounts (401k, traditional IRA)",
            "Hold tax-efficient equity ETFs in taxable accounts",
            "Use Roth accounts for highest-growth potential investments",
            "Consider municipal bonds in taxable accounts for high tax brackets"
        ]
        
        return {
            "current_allocation": {
                "tax_advantaged_assets": tax_advantaged_assets,
                "taxable_assets": taxable_assets,
                "tax_advantaged_percentage": tax_advantaged_assets / (tax_advantaged_assets + taxable_assets) if (tax_advantaged_assets + taxable_assets) > 0 else 0
            },
            "recommendations": recommendations,
            "asset_location_strategy": "Tax-efficient placement based on investment characteristics"
        }

    def _calculate_overall_tax_savings(self) -> Dict[str, Any]:
        """Calculate overall tax savings from optimization strategies"""
        retirement_savings = self.tax_analysis.get('retirement_optimization', {}).get('total_annual_tax_savings', 0)
        hsa_savings = self.tax_analysis.get('hsa_optimization', {}).get('tax_savings', 0)
        
        total_annual_savings = retirement_savings + hsa_savings
        
        # Project savings over time
        projected_10_year = total_annual_savings * 10
        projected_30_year = total_annual_savings * 30
        
        return {
            "annual_tax_savings": total_annual_savings,
            "projected_10_year_savings": projected_10_year,
            "projected_30_year_savings": projected_30_year,
            "breakdown": {
                "retirement_optimization": retirement_savings,
                "hsa_optimization": hsa_savings
            }
        }

    def _calculate_tax_efficiency_score(self) -> float:
        """Calculate overall tax efficiency score"""
        # Score based on various tax optimization factors
        score = 0.0
        
        # 401(k) optimization (40% weight)
        retirement_opt = self.tax_analysis.get('retirement_optimization', {})
        if retirement_opt.get('alex_401k_analysis', {}).get('remaining_contribution', 0) == 0:
            score += 0.4
        elif retirement_opt.get('alex_401k_analysis', {}).get('remaining_contribution', 0) < 5000:
            score += 0.2
        
        if retirement_opt.get('partner_401k_analysis', {}).get('remaining_contribution', 0) == 0:
            score += 0.4
        elif retirement_opt.get('partner_401k_analysis', {}).get('remaining_contribution', 0) < 5000:
            score += 0.2
        
        # HSA optimization (30% weight)
        hsa_opt = self.tax_analysis.get('hsa_optimization', {})
        if hsa_opt.get('eligible', False):
            if hsa_opt.get('remaining_contribution', 0) == 0:
                score += 0.3
            elif hsa_opt.get('remaining_contribution', 0) < 2000:
                score += 0.15
        
        # Roth IRA opportunities (20% weight)
        roth_analysis = self.tax_analysis.get('roth_ira_analysis', {})
        if roth_analysis.get('roth_eligibility', {}).get('eligible', False):
            score += 0.2
        
        # Asset location (10% weight)
        asset_location = self.tax_analysis.get('asset_location', {})
        if asset_location.get('current_allocation', {}).get('tax_advantaged_percentage', 0) > 0.7:
            score += 0.1
        
        return min(score, 1.0)

    def get_tax_analysis_summary(self) -> str:
        """Return a human-readable tax analysis summary"""
        summary = f"""
        Tax Optimization Analysis Summary:
        
        RETIREMENT OPTIMIZATION:
        """
        
        retirement_opt = self.tax_analysis.get('retirement_optimization', {})
        alex_401k = retirement_opt.get('alex_401k_analysis', {})
        partner_401k = retirement_opt.get('partner_401k_analysis', {})
        
        summary += f"""
        Alex 401(k):
          Current Contribution: ${alex_401k.get('current_contribution', 0):,.2f}
          Employer Match: ${alex_401k.get('employer_match', 0):,.2f}
          Remaining Opportunity: ${alex_401k.get('remaining_contribution', 0):,.2f}
          Tax Savings: ${alex_401k.get('tax_savings', 0):,.2f}
          Recommendation: {alex_401k.get('recommendation', 'N/A')}
        
        Partner 401(k):
          Current Contribution: ${partner_401k.get('current_contribution', 0):,.2f}
          Employer Match: ${partner_401k.get('employer_match', 0):,.2f}
          Remaining Opportunity: ${partner_401k.get('remaining_contribution', 0):,.2f}
          Tax Savings: ${partner_401k.get('tax_savings', 0):,.2f}
          Recommendation: {partner_401k.get('recommendation', 'N/A')}
        """
        
        summary += f"""
        
        HSA OPTIMIZATION:
        """
        
        hsa_opt = self.tax_analysis.get('hsa_optimization', {})
        if hsa_opt.get('eligible', False):
            summary += f"""
          Eligible: Yes
          Contribution Limit: ${hsa_opt.get('contribution_limit', 0):,.2f}
          Current Contribution: ${hsa_opt.get('current_contribution', 0):,.2f}
          Remaining Opportunity: ${hsa_opt.get('remaining_contribution', 0):,.2f}
          Tax Savings: ${hsa_opt.get('tax_savings', 0):,.2f}
          Recommendation: {hsa_opt.get('recommendation', 'N/A')}
        """
        else:
            summary += f"""
          Eligible: No
          Reason: {hsa_opt.get('reason', 'N/A')}
          Recommendation: {hsa_opt.get('recommendation', 'N/A')}
        """
        
        summary += f"""
        
        ROTH IRA OPPORTUNITIES:
        """
        
        roth_analysis = self.tax_analysis.get('roth_ira_analysis', {})
        roth_eligibility = roth_analysis.get('roth_eligibility', {})
        
        summary += f"""
          Eligible: {roth_eligibility.get('eligible', False)}
          Total Income: ${roth_eligibility.get('total_income', 0):,.2f}
          Income Limit: ${roth_eligibility.get('income_limit', 0):,.2f}
          Filing Status: {roth_eligibility.get('filing_status', 'N/A')}
        """
        
        summary += f"""
        
        OVERALL TAX SAVINGS:
        Annual Tax Savings: ${self.tax_analysis.get('overall_tax_savings', {}).get('annual_tax_savings', 0):,.2f}
        10-Year Projected Savings: ${self.tax_analysis.get('overall_tax_savings', {}).get('projected_10_year_savings', 0):,.2f}
        30-Year Projected Savings: ${self.tax_analysis.get('overall_tax_savings', {}).get('projected_30_year_savings', 0):,.2f}
        
        TAX EFFICIENCY SCORE: {self.tax_analysis.get('tax_efficiency_score', 0):.1%}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities, financial snapshot, cash flow, and investments from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    snapshot_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/financial_snapshot_output.json"
    cashflow_path = sys.argv[3] if len(sys.argv) > 3 else f"{config.OUTPUT_DIR}/cash_flow_output.json"
    investments_path = sys.argv[4] if len(sys.argv) > 4 else f"{config.OUTPUT_DIR}/investments_allocation_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    with open(snapshot_path, "r") as f:
        snapshot_data = json.load(f)
        financial_snapshot = snapshot_data.get("snapshot", {})
    
    with open(cashflow_path, "r") as f:
        cashflow_data = json.load(f)
        cash_flow = cashflow_data
    
    with open(investments_path, "r") as f:
        investments_data = json.load(f)
        investments_result = investments_data
    
    agent = TaxAnalysisAgent(entities, financial_snapshot, cash_flow, investments_result)
    tax_analysis = agent.analyze_tax_optimization()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/tax_analysis_output.json", "w") as f:
        json.dump(tax_analysis, f, indent=2)
    
    print(agent.get_tax_analysis_summary())
    print(f"Tax analysis output saved to {config.OUTPUT_DIR}/tax_analysis_output.json")
