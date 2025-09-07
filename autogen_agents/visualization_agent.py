"""
Visualization Agent using AutoGen Framework
Purpose: Generate charts and visualizations.
Outputs: charts[], dashboard_layout
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VisualizationAgent(ConversableAgent):
    def __init__(self, all_analysis_results: Dict[str, Any]):
        super().__init__(
            name="VisualizationAgent",
            system_message=config.AGENT_CONFIGS["visualization"]["system_message"],
            llm_config=config.AGENT_CONFIGS["visualization"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.all_analysis_results = all_analysis_results
        self.visualizations = {}

    def generate_visualizations(self) -> Dict[str, Any]:
        """Generate comprehensive financial visualizations"""
        try:
            logger.info("Starting visualization generation...")
            
            # Generate net worth chart
            net_worth_chart = self._generate_net_worth_chart()
            
            # Generate cash flow chart
            cash_flow_chart = self._generate_cash_flow_chart()
            
            # Generate debt breakdown chart
            debt_chart = self._generate_debt_chart()
            
            # Generate investment allocation chart
            investment_chart = self._generate_investment_chart()
            
            # Generate risk assessment chart
            risk_chart = self._generate_risk_chart()
            
            # Generate recommendations priority chart
            recommendations_chart = self._generate_recommendations_chart()
            
            # Build visualizations
            self.visualizations = {
                "net_worth_chart": net_worth_chart,
                "cash_flow_chart": cash_flow_chart,
                "debt_chart": debt_chart,
                "investment_chart": investment_chart,
                "risk_chart": risk_chart,
                "recommendations_chart": recommendations_chart,
                "dashboard_layout": self._generate_dashboard_layout(),
                "chart_configs": self._generate_chart_configs()
            }
            
            logger.info("Visualization generation completed successfully")
            return self.visualizations
            
        except Exception as e:
            logger.error(f"Error during visualization generation: {str(e)}")
            raise

    def _generate_net_worth_chart(self) -> Dict[str, Any]:
        """Generate net worth breakdown chart"""
        financial_snapshot = self.all_analysis_results.get('financial_snapshot', {})
        snapshot = financial_snapshot.get('snapshot', {})
        
        assets = snapshot.get('assets', {})
        liabilities = snapshot.get('liabilities', {})
        
        chart_data = {
            "type": "stacked_bar",
            "title": "Net Worth Breakdown",
            "x_axis": "Categories",
            "y_axis": "Amount ($)",
            "data": {
                "assets": {
                    "liquid": assets.get('liquid', 0),
                    "investments": assets.get('investments', 0),
                    "real_estate": assets.get('real_estate', 0),
                    "other": assets.get('other', 0)
                },
                "liabilities": {
                    "mortgage": liabilities.get('mortgage', 0),
                    "auto_loans": liabilities.get('auto_loans', 0),
                    "credit_cards": liabilities.get('credit_cards', 0),
                    "other": liabilities.get('other', 0)
                }
            },
            "colors": {
                "assets": "#2E8B57",
                "liabilities": "#DC143C"
            }
        }
        
        return chart_data

    def _generate_cash_flow_chart(self) -> Dict[str, Any]:
        """Generate cash flow chart"""
        cash_flow = self.all_analysis_results.get('cash_flow', {})
        cash_flow_analysis = cash_flow.get('cash_flow_analysis', {})
        
        monthly_income = cash_flow_analysis.get('monthly_income', {})
        monthly_expenses = cash_flow_analysis.get('monthly_expenses', {})
        
        chart_data = {
            "type": "waterfall",
            "title": "Monthly Cash Flow",
            "x_axis": "Categories",
            "y_axis": "Amount ($)",
            "data": [
                {"category": "Gross Income", "amount": monthly_income.get('total', 0), "type": "income"},
                {"category": "Taxes", "amount": -monthly_income.get('taxes', 0), "type": "expense"},
                {"category": "Housing", "amount": -monthly_expenses.get('housing', 0), "type": "expense"},
                {"category": "Transportation", "amount": -monthly_expenses.get('transportation', 0), "type": "expense"},
                {"category": "Food", "amount": -monthly_expenses.get('food', 0), "type": "expense"},
                {"category": "Utilities", "amount": -monthly_expenses.get('utilities', 0), "type": "expense"},
                {"category": "Insurance", "amount": -monthly_expenses.get('insurance', 0), "type": "expense"},
                {"category": "Entertainment", "amount": -monthly_expenses.get('entertainment', 0), "type": "expense"},
                {"category": "Other", "amount": -monthly_expenses.get('other', 0), "type": "expense"},
                {"category": "Net Cash Flow", "amount": cash_flow_analysis.get('net_monthly_cashflow', 0), "type": "net"}
            ],
            "colors": {
                "income": "#2E8B57",
                "expense": "#DC143C",
                "net": "#4169E1"
            }
        }
        
        return chart_data

    def _generate_debt_chart(self) -> Dict[str, Any]:
        """Generate debt breakdown chart"""
        debt_analysis = self.all_analysis_results.get('debt_amortization', {})
        debt_summary = debt_analysis.get('debt_summary', [])
        
        # Group debt by type
        debt_by_type = {}
        for debt in debt_summary:
            debt_type = debt.get('type', 'other')
            if debt_type not in debt_by_type:
                debt_by_type[debt_type] = 0
            debt_by_type[debt_type] += debt.get('current_balance', 0)
        
        chart_data = {
            "type": "pie",
            "title": "Debt Breakdown by Type",
            "data": [
                {"label": debt_type.replace('_', ' ').title(), "value": amount}
                for debt_type, amount in debt_by_type.items()
            ],
            "colors": ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
        }
        
        return chart_data

    def _generate_investment_chart(self) -> Dict[str, Any]:
        """Generate investment allocation chart"""
        investments = self.all_analysis_results.get('investments_allocation', {})
        portfolio_by_asset_class = investments.get('portfolio_by_asset_class', {})
        
        chart_data = {
            "type": "doughnut",
            "title": "Investment Portfolio Allocation",
            "data": [
                {"label": asset_class.replace('_', ' ').title(), "value": data.get('value', 0)}
                for asset_class, data in portfolio_by_asset_class.items()
                if data.get('value', 0) > 0
            ],
            "colors": ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]
        }
        
        return chart_data

    def _generate_risk_chart(self) -> Dict[str, Any]:
        """Generate risk assessment chart"""
        risk_analysis = self.all_analysis_results.get('risk_insurance', {})
        
        chart_data = {
            "type": "radar",
            "title": "Risk Assessment Dashboard",
            "categories": ["Life Insurance", "Emergency Fund", "Disability Insurance", "Asset Protection", "Overall Risk"],
            "data": [
                {
                    "label": "Current Status",
                    "values": [
                        self._get_risk_score("life_insurance", risk_analysis),
                        self._get_risk_score("emergency_fund", risk_analysis),
                        self._get_risk_score("disability_insurance", risk_analysis),
                        self._get_risk_score("asset_protection", risk_analysis),
                        risk_analysis.get('overall_risk_score', 0) / 100
                    ]
                }
            ],
            "max_value": 1.0
        }
        
        return chart_data

    def _get_risk_score(self, category: str, risk_analysis: Dict) -> float:
        """Get risk score for a specific category"""
        if category == "life_insurance":
            adequacy = risk_analysis.get('life_insurance_analysis', {}).get('adequacy_status', 'unknown')
            if adequacy == 'adequate':
                return 0.9
            elif adequacy == 'moderate':
                return 0.6
            else:
                return 0.3
        elif category == "emergency_fund":
            adequacy = risk_analysis.get('emergency_fund_analysis', {}).get('adequacy_status', 'unknown')
            if adequacy == 'adequate':
                return 0.9
            elif adequacy == 'moderate':
                return 0.6
            else:
                return 0.3
        elif category == "disability_insurance":
            adequacy = risk_analysis.get('disability_insurance_analysis', {}).get('adequacy_status', 'unknown')
            if adequacy == 'adequate':
                return 0.9
            elif adequacy == 'moderate':
                return 0.6
            else:
                return 0.3
        elif category == "asset_protection":
            # Simplified asset protection score
            return 0.7
        
        return 0.5

    def _generate_recommendations_chart(self) -> Dict[str, Any]:
        """Generate recommendations priority chart"""
        recommendations = self.all_analysis_results.get('recommendation_engine', {})
        prioritized_recommendations = recommendations.get('prioritized_recommendations', [])
        
        # Group by category
        category_counts = {}
        for rec in prioritized_recommendations[:10]:  # Top 10
            category = rec.get('category', 'other')
            if category not in category_counts:
                category_counts[category] = 0
            category_counts[category] += 1
        
        chart_data = {
            "type": "horizontal_bar",
            "title": "Recommendations by Category",
            "x_axis": "Count",
            "y_axis": "Category",
            "data": [
                {"category": category.replace('_', ' ').title(), "count": count}
                for category, count in category_counts.items()
            ],
            "colors": ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7"]
        }
        
        return chart_data

    def _generate_dashboard_layout(self) -> Dict[str, Any]:
        """Generate dashboard layout configuration"""
        return {
            "layout": "grid",
            "columns": 3,
            "rows": 2,
            "widgets": [
                {
                    "id": "net_worth",
                    "title": "Net Worth",
                    "type": "chart",
                    "chart_type": "stacked_bar",
                    "position": {"row": 0, "col": 0, "width": 1, "height": 1}
                },
                {
                    "id": "cash_flow",
                    "title": "Cash Flow",
                    "type": "chart",
                    "chart_type": "waterfall",
                    "position": {"row": 0, "col": 1, "width": 1, "height": 1}
                },
                {
                    "id": "debt_breakdown",
                    "title": "Debt Breakdown",
                    "type": "chart",
                    "chart_type": "pie",
                    "position": {"row": 0, "col": 2, "width": 1, "height": 1}
                },
                {
                    "id": "investment_allocation",
                    "title": "Investment Allocation",
                    "type": "chart",
                    "chart_type": "doughnut",
                    "position": {"row": 1, "col": 0, "width": 1, "height": 1}
                },
                {
                    "id": "risk_assessment",
                    "title": "Risk Assessment",
                    "type": "chart",
                    "chart_type": "radar",
                    "position": {"row": 1, "col": 1, "width": 1, "height": 1}
                },
                {
                    "id": "recommendations",
                    "title": "Recommendations",
                    "type": "chart",
                    "chart_type": "horizontal_bar",
                    "position": {"row": 1, "col": 2, "width": 1, "height": 1}
                }
            ]
        }

    def _generate_chart_configs(self) -> Dict[str, Any]:
        """Generate chart configuration settings"""
        return {
            "chart_theme": "light",
            "color_palette": "default",
            "font_family": "Arial, sans-serif",
            "font_size": 12,
            "responsive": True,
            "animation": True,
            "export_options": ["png", "pdf", "svg"],
            "interactivity": True
        }

    def get_visualization_summary(self) -> str:
        """Return a human-readable visualization summary"""
        summary = f"""
        Financial Visualization Summary:
        
        CHARTS GENERATED:
        """
        
        charts = [
            ("Net Worth Breakdown", "stacked_bar"),
            ("Cash Flow", "waterfall"),
            ("Debt Breakdown", "pie"),
            ("Investment Allocation", "doughnut"),
            ("Risk Assessment", "radar"),
            ("Recommendations by Category", "horizontal_bar")
        ]
        
        for chart_name, chart_type in charts:
            summary += f"  • {chart_name} ({chart_type})\n"
        
        summary += f"""
        
        DASHBOARD LAYOUT:
        Grid: {self.visualizations.get('dashboard_layout', {}).get('columns', 0)}x{self.visualizations.get('dashboard_layout', {}).get('rows', 0)}
        Total Widgets: {len(self.visualizations.get('dashboard_layout', {}).get('widgets', []))}
        
        CHART CONFIGURATIONS:
        Theme: {self.visualizations.get('chart_configs', {}).get('chart_theme', 'N/A')}
        Color Palette: {self.visualizations.get('chart_configs', {}).get('color_palette', 'N/A')}
        Export Formats: {', '.join(self.visualizations.get('chart_configs', {}).get('export_options', []))}
        """
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load all analysis results from JSON
    results_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/complete_analysis_results.json"
    
    with open(results_path, "r") as f:
        all_analysis_results = json.load(f)
    
    agent = VisualizationAgent(all_analysis_results)
    visualizations = agent.generate_visualizations()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/visualizations.json", "w") as f:
        json.dump(visualizations, f, indent=2)
    
    print(agent.get_visualization_summary())
    print(f"Visualizations saved to {config.OUTPUT_DIR}/visualizations.json")
