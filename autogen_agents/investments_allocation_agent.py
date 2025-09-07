"""
Investments & Allocation Agent using AutoGen Framework
Purpose: Portfolio structure and concentration checks.
Outputs: portfolio_summary by account and by asset class, concentration_report, rebalance_suggestion
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InvestmentsAllocationAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any]):
        super().__init__(
            name="InvestmentsAllocationAgent",
            system_message=config.AGENT_CONFIGS["investments_allocation"]["system_message"],
            llm_config=config.AGENT_CONFIGS["investments_allocation"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.portfolio_analysis = {}

    def analyze_portfolio(self) -> Dict[str, Any]:
        """
        Analyze investment portfolio structure and allocation
        Returns: Complete portfolio analysis with recommendations
        """
        try:
            logger.info("Starting portfolio analysis...")
            
            # Extract accounts and holdings
            accounts = self.entities.get('accounts', [])
            holdings_by_account = self.entities.get('holdings_by_account', {})
            
            # Analyze portfolio by account type
            portfolio_by_account = self._analyze_by_account_type(accounts)
            
            # Analyze portfolio by asset class
            portfolio_by_asset_class = self._analyze_by_asset_class(holdings_by_account)
            
            # Analyze concentration and single-stock risk
            concentration_report = self._analyze_concentration(holdings_by_account, portfolio_by_asset_class)
            
            # Generate rebalancing recommendations
            rebalance_suggestions = self._generate_rebalancing_suggestions(
                portfolio_by_asset_class, concentration_report
            )
            
            # Build portfolio analysis
            self.portfolio_analysis = {
                "portfolio_by_account": portfolio_by_account,
                "portfolio_by_asset_class": portfolio_by_asset_class,
                "concentration_report": concentration_report,
                "rebalance_suggestions": rebalance_suggestions,
                "overall_metrics": self._calculate_overall_metrics(portfolio_by_account, portfolio_by_asset_class)
            }
            
            logger.info("Portfolio analysis completed successfully")
            return self.portfolio_analysis
            
        except Exception as e:
            logger.error(f"Error during portfolio analysis: {str(e)}")
            raise

    def _analyze_by_account_type(self, accounts: List[Dict]) -> Dict[str, Any]:
        """Analyze portfolio breakdown by account type"""
        portfolio_by_account = {
            "401k": {"balance": 0, "holdings": [], "percentage": 0},
            "roth": {"balance": 0, "holdings": [], "percentage": 0},
            "taxable": {"balance": 0, "holdings": [], "percentage": 0},
            "hsa": {"balance": 0, "holdings": [], "percentage": 0},
            "529": {"balance": 0, "holdings": [], "percentage": 0},
            "other": {"balance": 0, "holdings": [], "percentage": 0}
        }
        
        total_investments = 0
        
        # Sum balances by account type
        for account in accounts:
            account_type = account.get('accounts__type', '')
            balance = account.get('accounts__balance', 0)
            
            if account_type in portfolio_by_account:
                portfolio_by_account[account_type]["balance"] += balance
                total_investments += balance
            else:
                portfolio_by_account["other"]["balance"] += balance
                total_investments += balance
        
        # Calculate percentages
        if total_investments > 0:
            for account_type in portfolio_by_account:
                portfolio_by_account[account_type]["percentage"] = (
                    portfolio_by_account[account_type]["balance"] / total_investments
                )
        
        return portfolio_by_account

    def _analyze_by_asset_class(self, holdings_by_account: Dict) -> Dict[str, Any]:
        """Analyze portfolio breakdown by asset class"""
        asset_class_totals = {
            "us_equity": {"value": 0, "holdings": [], "percentage": 0},
            "intl_equity": {"value": 0, "holdings": [], "percentage": 0},
            "fixed_income": {"value": 0, "holdings": [], "percentage": 0},
            "target_date": {"value": 0, "holdings": [], "percentage": 0},
            "cash": {"value": 0, "holdings": [], "percentage": 0},
            "other": {"value": 0, "holdings": [], "percentage": 0}
        }
        
        total_portfolio_value = 0
        
        # Process holdings across all accounts
        for account_id, holdings in holdings_by_account.items():
            for holding in holdings:
                symbol = holding.get('symbol', '')
                quantity = holding.get('quantity', 0)
                price = holding.get('price', 0)
                asset_class = holding.get('asset_class', '')
                
                if quantity and price:
                    holding_value = quantity * price
                    total_portfolio_value += holding_value
                    
                    # Categorize by asset class
                    categorized = self._categorize_asset_class(symbol, asset_class, holding_value, holding)
                    
                    for category, value in categorized.items():
                        if category in asset_class_totals:
                            asset_class_totals[category]["value"] += value
                            asset_class_totals[category]["holdings"].append({
                                "symbol": symbol,
                                "value": value,
                                "account_id": account_id,
                                "quantity": quantity,
                                "price": price
                            })
        
        # Calculate percentages
        if total_portfolio_value > 0:
            for asset_class in asset_class_totals:
                asset_class_totals[asset_class]["percentage"] = (
                    asset_class_totals[asset_class]["value"] / total_portfolio_value
                )
        
        return asset_class_totals

    def _categorize_asset_class(self, symbol: str, asset_class: str, value: float, 
                               holding: Dict) -> Dict[str, float]:
        """Categorize holding into asset class"""
        categorized = {}
        
        # Map symbols to asset classes
        if symbol.upper() in ['VTI', 'ITOT', 'SCHB', 'SPY', 'QQQ', 'AAPL']:
            categorized['us_equity'] = value
        elif symbol.upper() in ['VXUS', 'IXUS', 'VEU', 'EFA']:
            categorized['intl_equity'] = value
        elif symbol.upper() in ['BND', 'AGG', 'SCHZ', 'VCIT']:
            categorized['fixed_income'] = value
        elif symbol.upper() in ['SWYGX', 'VFFVX', 'FFNOX']:
            categorized['target_date'] = value
        elif symbol.upper() == 'CASH':
            categorized['cash'] = value
        else:
            # Use asset_class field if available
            if 'equity' in asset_class.lower() and 'us' in asset_class.lower():
                categorized['us_equity'] = value
            elif 'equity' in asset_class.lower() and 'intl' in asset_class.lower():
                categorized['intl_equity'] = value
            elif 'fixed' in asset_class.lower() or 'bond' in asset_class.lower():
                categorized['fixed_income'] = value
            elif 'target' in asset_class.lower() or 'allocation' in asset_class.lower():
                categorized['target_date'] = value
            else:
                categorized['other'] = value
        
        return categorized

    def _analyze_concentration(self, holdings_by_account: Dict, 
                              portfolio_by_asset_class: Dict) -> Dict[str, Any]:
        """Analyze single-stock concentration and risk"""
        total_portfolio_value = sum(asset_class["value"] for asset_class in portfolio_by_asset_class.values())
        
        # Collect all individual holdings
        all_holdings = []
        for account_id, holdings in holdings_by_account.items():
            for holding in holdings:
                symbol = holding.get('symbol', '')
                quantity = holding.get('quantity', 0)
                price = holding.get('price', 0)
                
                if symbol and quantity and price and symbol.upper() != 'CASH':
                    holding_value = quantity * price
                    all_holdings.append({
                        "symbol": symbol,
                        "value": holding_value,
                        "weight_pct": (holding_value / total_portfolio_value) if total_portfolio_value > 0 else 0,
                        "account_id": account_id
                    })
        
        # Sort by weight percentage
        all_holdings.sort(key=lambda x: x['weight_pct'], reverse=True)
        
        # Check for concentration violations
        concentration_violations = []
        for holding in all_holdings:
            if holding['weight_pct'] > config.ANALYSIS_PARAMS["single_stock_max_pct"]:
                concentration_violations.append({
                    "symbol": holding['symbol'],
                    "weight_pct": holding['weight_pct'],
                    "violation": f"Exceeds {config.ANALYSIS_PARAMS['single_stock_max_pct']:.1%} limit",
                    "recommendation": "Consider reducing position size"
                })
        
        return {
            "total_portfolio_value": total_portfolio_value,
            "holdings_by_weight": all_holdings,
            "concentration_violations": concentration_violations,
            "max_single_stock_weight": max([h['weight_pct'] for h in all_holdings]) if all_holdings else 0,
            "single_stock_limit": config.ANALYSIS_PARAMS["single_stock_max_pct"]
        }

    def _generate_rebalancing_suggestions(self, portfolio_by_asset_class: Dict, 
                                        concentration_report: Dict) -> Dict[str, Any]:
        """Generate rebalancing recommendations"""
        # Target allocation based on moderate risk tolerance
        target_allocation = {
            "us_equity": 0.50,      # 50% US equity
            "intl_equity": 0.20,    # 20% International equity
            "fixed_income": 0.25,   # 25% Fixed income
            "target_date": 0.05,    # 5% Target date funds
            "cash": 0.00            # 0% Cash (invested)
        }
        
        current_allocation = {
            asset_class: portfolio_by_asset_class[asset_class]["percentage"]
            for asset_class in target_allocation.keys()
            if asset_class in portfolio_by_asset_class
        }
        
        # Calculate drift from target
        allocation_drift = {}
        for asset_class in target_allocation:
            current = current_allocation.get(asset_class, 0)
            target = target_allocation[asset_class]
            drift = current - target
            allocation_drift[asset_class] = {
                "current": current,
                "target": target,
                "drift": drift,
                "drift_pct": drift / target if target > 0 else 0
            }
        
        # Generate rebalancing actions
        rebalancing_actions = []
        for asset_class, drift_info in allocation_drift.items():
            if abs(drift_info['drift_pct']) > 0.20:  # 20% drift threshold
                if drift_info['drift'] > 0:
                    action = f"Reduce {asset_class} allocation by {abs(drift_info['drift']):.1%}"
                else:
                    action = f"Increase {asset_class} allocation by {abs(drift_info['drift']):.1%}"
                
                rebalancing_actions.append({
                    "asset_class": asset_class,
                    "action": action,
                    "priority": "high" if abs(drift_info['drift_pct']) > 0.50 else "medium"
                })
        
        # Add concentration-based actions
        for violation in concentration_report.get('concentration_violations', []):
            rebalancing_actions.append({
                "asset_class": "concentration",
                "action": f"Reduce {violation['symbol']} position to below {config.ANALYSIS_PARAMS['single_stock_max_pct']:.1%}",
                "priority": "high"
            })
        
        return {
            "target_allocation": target_allocation,
            "current_allocation": current_allocation,
            "allocation_drift": allocation_drift,
            "rebalancing_actions": rebalancing_actions,
            "rebalance_frequency": config.ANALYSIS_PARAMS["rebalance_frequency"],
            "drift_threshold": 0.20
        }

    def _calculate_overall_metrics(self, portfolio_by_account: Dict, 
                                  portfolio_by_asset_class: Dict) -> Dict[str, Any]:
        """Calculate overall portfolio metrics"""
        total_investments = sum(account["balance"] for account in portfolio_by_account.values())
        total_equity = (portfolio_by_asset_class.get("us_equity", {}).get("value", 0) + 
                       portfolio_by_asset_class.get("intl_equity", {}).get("value", 0))
        total_fixed_income = portfolio_by_asset_class.get("fixed_income", {}).get("value", 0)
        
        equity_allocation = total_equity / total_investments if total_investments > 0 else 0
        fixed_income_allocation = total_fixed_income / total_investments if total_investments > 0 else 0
        
        return {
            "total_investments": total_investments,
            "equity_allocation": equity_allocation,
            "fixed_income_allocation": fixed_income_allocation,
            "cash_allocation": portfolio_by_asset_class.get("cash", {}).get("percentage", 0),
            "number_of_holdings": sum(len(asset_class["holdings"]) for asset_class in portfolio_by_asset_class.values()),
            "tax_efficiency_score": self._calculate_tax_efficiency_score(portfolio_by_account)
        }

    def _calculate_tax_efficiency_score(self, portfolio_by_account: Dict) -> float:
        """Calculate tax efficiency score"""
        tax_advantaged = (portfolio_by_account.get("401k", {}).get("balance", 0) + 
                         portfolio_by_account.get("roth", {}).get("balance", 0) + 
                         portfolio_by_account.get("hsa", {}).get("balance", 0) + 
                         portfolio_by_account.get("529", {}).get("balance", 0))
        
        total_investments = sum(account["balance"] for account in portfolio_by_account.values())
        
        if total_investments > 0:
            return tax_advantaged / total_investments
        return 0.0

    def get_portfolio_summary(self) -> str:
        """Return a human-readable portfolio summary"""
        summary = f"""
        Portfolio Analysis Summary:
        
        PORTFOLIO BY ACCOUNT TYPE:
        """
        
        portfolio_by_account = self.portfolio_analysis.get('portfolio_by_account', {})
        for account_type, data in portfolio_by_account.items():
            if data['balance'] > 0:
                summary += f"  {account_type.upper()}: ${data['balance']:,.2f} ({data['percentage']:.1%})\n"
        
        summary += f"""
        
        PORTFOLIO BY ASSET CLASS:
        """
        
        portfolio_by_asset_class = self.portfolio_analysis.get('portfolio_by_asset_class', {})
        for asset_class, data in portfolio_by_asset_class.items():
            if data['value'] > 0:
                summary += f"  {asset_class.replace('_', ' ').title()}: ${data['value']:,.2f} ({data['percentage']:.1%})\n"
        
        summary += f"""
        
        CONCENTRATION ANALYSIS:
        Total Portfolio Value: ${self.portfolio_analysis.get('concentration_report', {}).get('total_portfolio_value', 0):,.2f}
        Max Single Stock Weight: {self.portfolio_analysis.get('concentration_report', {}).get('max_single_stock_weight', 0):.1%}
        Single Stock Limit: {config.ANALYSIS_PARAMS['single_stock_max_pct']:.1%}
        
        REBALANCING RECOMMENDATIONS:
        """
        
        rebalancing_actions = self.portfolio_analysis.get('rebalance_suggestions', {}).get('rebalancing_actions', [])
        if rebalancing_actions:
            for action in rebalancing_actions:
                summary += f"  • {action['action']} (Priority: {action['priority']})\n"
        else:
            summary += "  • Portfolio is well-balanced, no immediate rebalancing needed\n"
        
        summary += f"""
        
        OVERALL METRICS:
        Equity Allocation: {self.portfolio_analysis.get('overall_metrics', {}).get('equity_allocation', 0):.1%}
        Fixed Income Allocation: {self.portfolio_analysis.get('overall_metrics', {}).get('fixed_income_allocation', 0):.1%}
        Tax Efficiency Score: {self.portfolio_analysis.get('overall_metrics', {}).get('tax_efficiency_score', 0):.1%}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    agent = InvestmentsAllocationAgent(entities)
    portfolio_analysis = agent.analyze_portfolio()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/investments_allocation_output.json", "w") as f:
        json.dump(portfolio_analysis, f, indent=2)
    
    print(agent.get_portfolio_summary())
    print(f"Portfolio analysis output saved to {config.OUTPUT_DIR}/investments_allocation_output.json")
