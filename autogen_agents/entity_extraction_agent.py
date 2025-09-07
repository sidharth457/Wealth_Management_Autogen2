"""
Entity Extraction & Normalization Agent using AutoGen Framework
Purpose: Build canonical objects from raw data.
Outputs: profile, employment, partner_employment, accounts[], holdings_by_account{}, liabilities[], property, insurance[], goals[], recurring_cashflows[], transactions_sample[]
"""
import pandas as pd
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EntityExtractionAgent(ConversableAgent):
    def __init__(self, data_raw: pd.DataFrame):
        super().__init__(
            name="EntityExtractionAgent",
            system_message=config.AGENT_CONFIGS["entity_extraction"]["system_message"],
            llm_config=config.AGENT_CONFIGS["entity_extraction"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.data_raw = data_raw
        self.entities = {}

    def extract_entities(self) -> Dict[str, Any]:
        """
        Extract and normalize all financial entities from raw data
        Returns: Complete entities dictionary with all financial objects
        """
        try:
            logger.info("Starting entity extraction process...")
            
            # Extract each entity type
            self.entities["profile"] = self._extract_profile()
            self.entities["employment"] = self._extract_employment()
            self.entities["partner_employment"] = self._extract_partner_employment()
            self.entities["accounts"] = self._extract_accounts()
            self.entities["holdings_by_account"] = self._extract_holdings_by_account()
            self.entities["liabilities"] = self._extract_liabilities()
            self.entities["property"] = self._extract_property()
            self.entities["insurance"] = self._extract_insurance()
            self.entities["goals"] = self._extract_goals()
            self.entities["recurring_cashflows"] = self._extract_recurring_cashflows()
            self.entities["transactions_sample"] = self._extract_transactions_sample()
            
            logger.info("Entity extraction completed successfully")
            return self.entities
            
        except Exception as e:
            logger.error(f"Error during entity extraction: {str(e)}")
            raise

    def _extract_profile(self) -> Dict[str, Any]:
        """Extract profile information"""
        profile_data = self.data_raw.iloc[0]  # First row contains profile info
        
        profile = {
            "user_id": profile_data.get('profile__user_id', ''),
            "name": profile_data.get('profile__name', ''),
            "age": profile_data.get('profile__age', 0),
            "dob": profile_data.get('profile__dob', ''),
            "marital_status": profile_data.get('profile__marital_status', ''),
            "dependents": self._extract_dependents(),
            "citizenship": profile_data.get('profile__citizenship', ''),
            "location": {
                "country": profile_data.get('profile__residency__country', ''),
                "state": profile_data.get('profile__residency__state', ''),
                "city": profile_data.get('profile__residency__city', ''),
                "zip": profile_data.get('profile__residency__zip', '')
            }
        }
        return profile

    def _extract_dependents(self) -> List[Dict[str, Any]]:
        """Extract dependent information"""
        dependents = []
        profile_data = self.data_raw.iloc[0]
        
        if pd.notna(profile_data.get('profile__dependents__name')):
            dependent = {
                "name": profile_data.get('profile__dependents__name', ''),
                "age": profile_data.get('profile__dependents__age', 0),
                "relationship": profile_data.get('profile__dependents__relationship', '')
            }
            dependents.append(dependent)
        
        return dependents

    def _extract_employment(self) -> Dict[str, Any]:
        """Extract employment information"""
        profile_data = self.data_raw.iloc[0]
        
        employment = {
            "status": profile_data.get('employment__status', ''),
            "employer": profile_data.get('employment__employer', ''),
            "title": profile_data.get('employment__title', ''),
            "start_date": profile_data.get('employment__start_date', ''),
            "salary_gross_annual": profile_data.get('employment__salary_gross_annual', 0),
            "pay_frequency": profile_data.get('employment__pay_frequency', ''),
            "expected_bonus_annual": profile_data.get('employment__expected_bonus_annual', 0),
            "stock_comp": {
                "espp_discount": profile_data.get('employment__stock_comp__espp__discount', 0),
                "espp_contribution_rate": profile_data.get('employment__stock_comp__espp__contribution_rate', 0),
                "rsu_annual_grant_value": profile_data.get('employment__stock_comp__rsu__annual_grant_value', 0),
                "rsu_vesting_schedule": profile_data.get('employment__stock_comp__rsu__vesting_schedule', '')
            }
        }
        return employment

    def _extract_partner_employment(self) -> Dict[str, Any]:
        """Extract partner employment information"""
        profile_data = self.data_raw.iloc[0]
        
        partner_employment = {
            "status": profile_data.get('partner_employment__status', ''),
            "employer": profile_data.get('partner_employment__employer', ''),
            "title": profile_data.get('partner_employment__title', ''),
            "salary_gross_annual": profile_data.get('partner_employment__salary_gross_annual', 0),
            "pay_frequency": profile_data.get('partner_employment__pay_frequency', '')
        }
        return partner_employment

    def _extract_accounts(self) -> List[Dict[str, Any]]:
        """Extract financial accounts information"""
        accounts = []
        
        # Filter rows with account information
        account_rows = self.data_raw.dropna(subset=['accounts__account_id'])
        
        for _, row in account_rows.iterrows():
            if pd.notna(row.get('accounts__account_id')):
                account = {
                    "account_id": row.get('accounts__account_id', ''),
                    "type": row.get('accounts__type', ''),
                    "institution": row.get('accounts__institution', ''),
                    "name": row.get('accounts__name', ''),
                    "number_masked": row.get('accounts__number_masked', ''),
                    "apr": row.get('accounts__apr', 0),
                    "credit_limit": row.get('accounts__credit_limit', 0),
                    "apy": row.get('accounts__apy', 0),
                    "tax_status": row.get('accounts__tax_status', ''),
                    "ownership": row.get('accounts__ownership', ''),
                    "balance": row.get('accounts__balance', 0),
                    "currency": row.get('accounts__currency', 'USD')
                }
                accounts.append(account)
        
        return accounts

    def _extract_holdings_by_account(self) -> Dict[str, List[Dict[str, Any]]]:
        """Extract investment holdings by account"""
        holdings_by_account = {}
        
        # Filter rows with holdings information
        holdings_rows = self.data_raw.dropna(subset=['accounts__holdings__symbol'])
        
        for _, row in holdings_rows.iterrows():
            acc_id = row.get('accounts__account_id')
            if acc_id and pd.notna(row.get('accounts__holdings__symbol')):
                holding = {
                    "symbol": row.get('accounts__holdings__symbol', ''),
                    "name": row.get('accounts__holdings__name', ''),
                    "asset_class": row.get('accounts__holdings__asset_class', ''),
                    "quantity": row.get('accounts__holdings__quantity', 0),
                    "price": row.get('accounts__holdings__price', 0),
                    "as_of": row.get('accounts__holdings__as_of', ''),
                    "unrealized_gains": {
                        "VTI": row.get('accounts__unrealized_gains_hint__VTI', 0),
                        "AAPL": row.get('accounts__unrealized_gains_hint__AAPL', 0)
                    }
                }
                
                if acc_id not in holdings_by_account:
                    holdings_by_account[acc_id] = []
                holdings_by_account[acc_id].append(holding)
        
        return holdings_by_account

    def _extract_liabilities(self) -> List[Dict[str, Any]]:
        """Extract liabilities information"""
        liabilities = []
        
        # Filter rows with liability information
        liability_rows = self.data_raw.dropna(subset=['liabilities__liability_id'])
        
        for _, row in liability_rows.iterrows():
            if pd.notna(row.get('liabilities__liability_id')):
                liability = {
                    "liability_id": row.get('liabilities__liability_id', ''),
                    "type": row.get('liabilities__type', ''),
                    "property_address": row.get('liabilities__property_address', ''),
                    "origination_date": row.get('liabilities__origination_date', ''),
                    "original_balance": row.get('liabilities__original_balance', 0),
                    "current_balance": row.get('liabilities__current_balance', 0),
                    "interest_rate_apr": row.get('liabilities__interest_rate_apr', 0),
                    "term_months": row.get('liabilities__term_months', 0),
                    "monthly_payment": row.get('liabilities__monthly_payment', 0),
                    "next_payment_due": row.get('liabilities__next_payment_due', ''),
                    "escrow": {
                        "property_tax_monthly": row.get('liabilities__escrow__property_tax_monthly', 0),
                        "home_insurance_monthly": row.get('liabilities__escrow__home_insurance_monthly', 0)
                    }
                }
                liabilities.append(liability)
        
        return liabilities

    def _extract_property(self) -> List[Dict[str, Any]]:
        """Extract property information"""
        property_list = []
        
        # Filter rows with property information
        property_rows = self.data_raw.dropna(subset=['property__property_id'])
        
        for _, row in property_rows.iterrows():
            if pd.notna(row.get('property__property_id')):
                property_obj = {
                    "property_id": row.get('property__property_id', ''),
                    "type": row.get('property__type', ''),
                    "address": row.get('property__address', ''),
                    "estimated_value": row.get('property__estimated_value', 0),
                    "valuation_as_of": row.get('property__valuation_as_of', ''),
                    "linked_mortgage_id": row.get('property__linked_mortgage_id', '')
                }
                property_list.append(property_obj)
        
        return property_list

    def _extract_insurance(self) -> List[Dict[str, Any]]:
        """Extract insurance information"""
        insurance_list = []
        
        # Filter rows with insurance information
        insurance_rows = self.data_raw.dropna(subset=['insurance__policy_id'])
        
        for _, row in insurance_rows.iterrows():
            if pd.notna(row.get('insurance__policy_id')):
                insurance = {
                    "policy_id": row.get('insurance__policy_id', ''),
                    "type": row.get('insurance__type', ''),
                    "insured": row.get('insurance__insured', ''),
                    "face_amount": row.get('insurance__face_amount', 0),
                    "term_years": row.get('insurance__term_years', 0),
                    "premium_monthly": row.get('insurance__premium_monthly', 0),
                    "coverage": row.get('insurance__coverage', ''),
                    "premium_annual": row.get('insurance__premium_annual', 0)
                }
                insurance_list.append(insurance)
        
        return insurance_list

    def _extract_goals(self) -> List[Dict[str, Any]]:
        """Extract financial goals information"""
        goals = []
        
        # Filter rows with goals information
        goals_rows = self.data_raw.dropna(subset=['goals__goal_id'])
        
        for _, row in goals_rows.iterrows():
            if pd.notna(row.get('goals__goal_id')):
                goal = {
                    "goal_id": row.get('goals__goal_id', ''),
                    "name": row.get('goals__name', ''),
                    "target_age": row.get('goals__target_age', ''),
                    "target_amount_future": row.get('goals__target_amount_future', 0),
                    "target_year": row.get('goals__target_year', ''),
                    "target_amount": row.get('goals__target_amount', 0),
                    "recurrence": row.get('goals__recurrence', ''),
                    "target_date": row.get('goals__target_date', ''),
                    "priority": row.get('goals__priority', 0),
                    "assumptions": {
                        "real_return": row.get('goals__assumptions__real_return', 0),
                        "inflation": row.get('goals__assumptions__inflation', 0)
                    },
                    "funding_sources": [
                        row.get('goals__funding_sources__001', ''),
                        row.get('goals__funding_sources__002', ''),
                        row.get('goals__funding_sources__003', '')
                    ],
                    "status": row.get('goals__status', '')
                }
                goals.append(goal)
        
        return goals

    def _extract_recurring_cashflows(self) -> List[Dict[str, Any]]:
        """Extract recurring cash flows information"""
        cashflows = []
        
        # Filter rows with recurring cashflows information
        cashflow_rows = self.data_raw.dropna(subset=['recurring_cashflows__|__name'])
        
        for _, row in cashflow_rows.iterrows():
            if pd.notna(row.get('recurring_cashflows__|__name')):
                cashflow = {
                    "plan_id": row.get('recurring_cashflows__|__plan_id', ''),
                    "employee_pct": row.get('recurring_cashflows__|__employee_pct', 0),
                    "employer_match_pct": row.get('recurring_cashflows__|__employer_match_pct', 0),
                    "pre_tax": row.get('recurring_cashflows__|__pre_tax', False),
                    "auto_increase_annual_pct": row.get('recurring_cashflows__|__auto_increase_annual_pct', 0),
                    "next_paydate": row.get('recurring_cashflows__|__next_paydate', ''),
                    "id": row.get('recurring_cashflows__|__id', ''),
                    "name": row.get('recurring_cashflows__|__name', ''),
                    "from_account_id": row.get('recurring_cashflows__|__from_account_id', ''),
                    "to_account_id": row.get('recurring_cashflows__|__to_account_id', ''),
                    "account_id": row.get('recurring_cashflows__|__account_id', ''),
                    "employee_pct_of_pay": row.get('recurring_cashflows__|__employee_pct_of_pay', 0),
                    "employer_annual": row.get('recurring_cashflows__|__employer_annual', 0),
                    "remaining_room_annual": row.get('recurring_cashflows__|__remaining_room_annual', 0),
                    "amount": row.get('recurring_cashflows__|__amount', 0),
                    "amount_net": row.get('recurring_cashflows__|__amount_net', 0),
                    "frequency": row.get('recurring_cashflows__|__frequency', ''),
                    "day_of_month": row.get('recurring_cashflows__|__day_of_month', ''),
                    "category": row.get('recurring_cashflows__|__category', ''),
                    "needs_vs_wants": row.get('recurring_cashflows__|__needs_vs_wants', ''),
                    "basic_vs_luxury": row.get('recurring_cashflows__|__basic_vs_luxury', ''),
                    "next_due": row.get('recurring_cashflows__|__next_due', ''),
                    "next_occurrence": row.get('recurring_cashflows__|__next_occurrence', '')
                }
                cashflows.append(cashflow)
        
        return cashflows

    def _extract_transactions_sample(self) -> List[Dict[str, Any]]:
        """Extract transaction samples for analysis"""
        transactions = []
        
        # Filter rows with transaction information
        transaction_rows = self.data_raw.dropna(subset=['transactions__tx_id'])
        
        for _, row in transaction_rows.iterrows():
            if pd.notna(row.get('transactions__tx_id')):
                transaction = {
                    "tx_id": row.get('transactions__tx_id', ''),
                    "date": row.get('transactions__date', ''),
                    "account_id": row.get('transactions__account_id', ''),
                    "amount": row.get('transactions__amount', 0),
                    "merchant": row.get('transactions__merchant', ''),
                    "category": row.get('transactions__category', ''),
                    "needs_vs_wants": row.get('transactions__needs_vs_wants', ''),
                    "basic_vs_luxury": row.get('transactions__basic_vs_luxury', ''),
                    "type": row.get('transactions__type', ''),
                    "to_account_id": row.get('transactions__to_account_id', ''),
                    "source_tx_id": row.get('transactions__source_tx_id', ''),
                    "recurring": row.get('transactions__recurring', False)
                }
                transactions.append(transaction)
        
        return transactions

    def get_extraction_summary(self) -> str:
        """Return a human-readable extraction summary"""
        summary = f"""
        Entity Extraction Summary:
        Profile: {self.entities.get('profile', {}).get('name', 'N/A')}
        Accounts: {len(self.entities.get('accounts', []))}
        Holdings: {len(self.entities.get('holdings_by_account', {}))}
        Liabilities: {len(self.entities.get('liabilities', []))}
        Property: {len(self.entities.get('property', []))}
        Insurance: {len(self.entities.get('insurance', []))}
        Goals: {len(self.entities.get('goals', []))}
        Recurring Cashflows: {len(self.entities.get('recurring_cashflows', []))}
        Transactions: {len(self.entities.get('transactions_sample', []))}
        """
        return summary

if __name__ == "__main__":
    import sys
    import pandas as pd
    
    # Load data from CSV
    csv_path = sys.argv[1] if len(sys.argv) > 1 else config.DATA_FILE
    data_raw = pd.read_csv(csv_path)
    
    agent = EntityExtractionAgent(data_raw)
    entities = agent.extract_entities()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/entity_extraction_output.json", "w") as f:
        json.dump(entities, f, indent=2)
    
    print(agent.get_extraction_summary())
    print(f"Entity extraction output saved to {config.OUTPUT_DIR}/entity_extraction_output.json")
