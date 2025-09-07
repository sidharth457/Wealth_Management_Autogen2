#!/usr/bin/env python3
"""
Main Entry Point for Wealth Management AutoGen System
This script orchestrates the complete multi-agent analysis pipeline
"""

import os
import sys
import json
import logging
from pathlib import Path
import config

# Add the autogen_agents directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'autogen_agents'))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"{config.LOG_DIR}/wealth_management_analysis.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def main():
    """Main execution function"""
    try:
        logger.info("=" * 80)
        logger.info("WEALTH MANAGEMENT AUTOGEN SYSTEM")
        logger.info("=" * 80)
        
        # Check if data file exists
        if not os.path.exists(config.DATA_FILE):
            logger.error(f"Data file not found: {config.DATA_FILE}")
            logger.error("Please ensure the CSV file is in the correct location")
            return 1
        
        logger.info(f"Data file: {config.DATA_FILE}")
        logger.info(f"Output directory: {config.OUTPUT_DIR}")
        logger.info(f"Log directory: {config.LOG_DIR}")
        
        # Import and execute the orchestration agent
        logger.info("Importing orchestration agent...")
        from autogen_agents.orchestration_agent import OrchestrationAgent
        
        # Create orchestrator
        logger.info("Creating orchestration agent...")
        orchestrator = OrchestrationAgent()
        
        # Execute the complete analysis pipeline
        logger.info("Starting wealth management analysis pipeline...")
        results = orchestrator.execute_wealth_management_analysis(config.DATA_FILE)
        
        # Display results summary
        logger.info("=" * 80)
        logger.info("ANALYSIS COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)
        
        print(orchestrator.get_execution_summary())
        
        # Display key metrics if available
        if 'results' in results:
            financial_snapshot = results['results'].get('financial_snapshot', {})
            if financial_snapshot.get('status') == 'success':
                metrics = financial_snapshot.get('metrics', {})
                if metrics:
                    logger.info("Key Financial Metrics:")
                    logger.info(f"  Net Worth (ex-home): ${metrics.get('net_worth_ex_home', 0):,.2f}")
                    logger.info(f"  Net Worth (incl-home): ${metrics.get('net_worth_incl_home', 0):,.2f}")
                    logger.info(f"  Household Annual Income: ${metrics.get('household_annual', 0):,.2f}")
                    logger.info(f"  Monthly Gross Income: ${metrics.get('monthly_gross', 0):,.2f}")
            
            cash_flow = results['results'].get('cash_flow_analysis', {})
            if cash_flow.get('status') == 'success':
                cash_flow_data = cash_flow.get('cash_flow_analysis', {})
                if cash_flow_data:
                    logger.info("Cash Flow Summary:")
                    logger.info(f"  Net Monthly Cash Flow: ${cash_flow_data.get('net_monthly_cashflow', 0):,.2f}")
                    logger.info(f"  Savings Rate: {cash_flow_data.get('savings_rate', 0):.1%}")
        
        logger.info(f"Complete results saved to: {config.OUTPUT_DIR}/complete_analysis_results.json")
        logger.info(f"Log file: {config.LOG_DIR}/wealth_management_analysis.log")
        
        return 0
        
    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.error("Please ensure all required packages are installed:")
        logger.error("pip install -r requirements.txt")
        return 1
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        logger.error("Please check the logs for more details")
        return 1

def run_individual_agents():
    """Run individual agents for testing purposes"""
    try:
        logger.info("Running individual agents for testing...")
        
        # Test Ingestion & Validation Agent
        logger.info("Testing Ingestion & Validation Agent...")
        from autogen_agents.ingestion_validation_agent import IngestionValidationAgent
        
        ingestion_agent = IngestionValidationAgent(config.DATA_FILE)
        data_raw, validation_report, normalized_types = ingestion_agent.load_and_validate()
        
        print(ingestion_agent.get_validation_summary())
        
        # Test Entity Extraction Agent
        logger.info("Testing Entity Extraction Agent...")
        from autogen_agents.entity_extraction_agent import EntityExtractionAgent
        
        entity_agent = EntityExtractionAgent(data_raw)
        entities = entity_agent.extract_entities()
        
        print(entity_agent.get_extraction_summary())
        
        # Test Financial Snapshot Agent
        logger.info("Testing Financial Snapshot Agent...")
        from autogen_agents.financial_snapshot_agent import FinancialSnapshotAgent
        
        snapshot_agent = FinancialSnapshotAgent(entities)
        snapshot, metrics = snapshot_agent.compute_snapshot()
        
        print(snapshot_agent.get_snapshot_summary())
        
        # Test Cash Flow Agent
        logger.info("Testing Cash Flow Agent...")
        from autogen_agents.cash_flow_agent import CashFlowAgent
        
        cashflow_agent = CashFlowAgent(entities, snapshot)
        cash_flow_analysis = cashflow_agent.analyze_cash_flow()
        
        print(cashflow_agent.get_cash_flow_summary())
        
        # Test Debt Amortization Agent
        logger.info("Testing Debt Amortization Agent...")
        from autogen_agents.debt_amortization_agent import DebtAmortizationAgent
        
        debt_agent = DebtAmortizationAgent(entities)
        debt_analysis = debt_agent.analyze_debt_structure()
        
        print(debt_agent.get_debt_analysis_summary())
        
        # Test Investments Allocation Agent
        logger.info("Testing Investments Allocation Agent...")
        from autogen_agents.investments_allocation_agent import InvestmentsAllocationAgent
        
        investments_agent = InvestmentsAllocationAgent(entities)
        portfolio_analysis = investments_agent.analyze_portfolio()
        
        print(investments_agent.get_portfolio_summary())
        
        # Test Goals Funding Agent
        logger.info("Testing Goals Funding Agent...")
        from autogen_agents.goals_funding_agent import GoalsFundingAgent
        
        goals_agent = GoalsFundingAgent(entities, snapshot, cash_flow_analysis)
        goals_analysis = goals_agent.analyze_goals_and_funding()
        
        print(goals_agent.get_goals_summary())
        
        # Test Tax Analysis Agent
        logger.info("Testing Tax Analysis Agent...")
        from autogen_agents.tax_analysis_agent import TaxAnalysisAgent
        
        tax_agent = TaxAnalysisAgent(entities, snapshot, cash_flow_analysis, portfolio_analysis)
        tax_analysis = tax_agent.analyze_tax_optimization()
        
        print(tax_agent.get_tax_analysis_summary())
        
        # Test Risk & Insurance Agent
        logger.info("Testing Risk & Insurance Agent...")
        from autogen_agents.risk_insurance_agent import RiskInsuranceAgent
        
        risk_agent = RiskInsuranceAgent(entities, snapshot, cash_flow_analysis)
        risk_analysis = risk_agent.analyze_risk_and_insurance()
        
        print(risk_agent.get_risk_analysis_summary())
        
        # Test Compliance & Limits Agent
        logger.info("Testing Compliance & Limits Agent...")
        from autogen_agents.compliance_limits_agent import ComplianceLimitsAgent
        
        compliance_agent = ComplianceLimitsAgent(entities, portfolio_analysis)
        compliance_analysis = compliance_agent.analyze_compliance_and_limits()
        
        print(compliance_agent.get_compliance_summary())
        
        # Test Recommendation Engine Agent
        logger.info("Testing Recommendation Engine Agent...")
        from autogen_agents.recommendation_engine_agent import RecommendationEngineAgent
        
        recommendation_agent = RecommendationEngineAgent(
            snapshot, cash_flow_analysis, debt_analysis, portfolio_analysis,
            goals_analysis, tax_analysis, risk_analysis, compliance_analysis
        )
        recommendations = recommendation_agent.generate_recommendations()
        
        print(recommendation_agent.get_recommendations_summary())
        
        # Test Report Assembly Agent
        logger.info("Testing Report Assembly Agent...")
        from autogen_agents.report_assembly_agent import ReportAssemblyAgent
        
        all_results = {
            "entity_extraction": {"entities": entities},
            "financial_snapshot": {"snapshot": snapshot},
            "cash_flow": cash_flow_analysis,
            "debt_amortization": {"debt_analysis": debt_analysis},
            "investments_allocation": portfolio_analysis,
            "goals_funding": {"goals_analysis": goals_analysis},
            "tax_analysis": {"tax_analysis": tax_analysis},
            "risk_insurance": {"risk_insurance": risk_analysis},
            "compliance_limits": {"compliance_limits": compliance_analysis},
            "recommendation_engine": {"recommendation_engine": recommendations}
        }
        
        report_agent = ReportAssemblyAgent(all_results)
        executive_report = report_agent.assemble_executive_report()
        
        print(report_agent.get_executive_report_summary())
        
        # Test Visualization Agent
        logger.info("Testing Visualization Agent...")
        from autogen_agents.visualization_agent import VisualizationAgent
        
        visualization_agent = VisualizationAgent(all_results)
        visualizations = visualization_agent.generate_visualizations()
        
        print(visualization_agent.get_visualization_summary())
        
        logger.info("Individual agent testing completed successfully")
        return 0
        
    except Exception as e:
        logger.error(f"Error during individual agent testing: {e}")
        return 1

if __name__ == "__main__":
    # Check command line arguments
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        # Run individual agents for testing
        exit_code = run_individual_agents()
    else:
        # Run the complete pipeline
        exit_code = main()
    
    sys.exit(exit_code)
