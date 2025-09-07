"""
Wealth Management AutoGen Agents Package

This package contains all the specialized agents for financial analysis
using the AutoGen framework.
"""

__version__ = "1.0.0"
__author__ = "Wealth Management Team"

# Import all agents for easy access
try:
    from .ingestion_validation_agent import IngestionValidationAgent
    from .entity_extraction_agent import EntityExtractionAgent
    from .financial_snapshot_agent import FinancialSnapshotAgent
    from .cash_flow_agent import CashFlowAgent
    from .debt_amortization_agent import DebtAmortizationAgent
    from .investments_allocation_agent import InvestmentsAllocationAgent
    from .goals_funding_agent import GoalsFundingAgent
    from .tax_analysis_agent import TaxAnalysisAgent
    from .risk_insurance_agent import RiskInsuranceAgent
    from .compliance_limits_agent import ComplianceLimitsAgent
    from .recommendation_engine_agent import RecommendationEngineAgent
    from .report_assembly_agent import ReportAssemblyAgent
    from .visualization_agent import VisualizationAgent
    from .orchestration_agent import OrchestrationAgent
except ImportError:
    # Allow partial imports for development
    pass

__all__ = [
    "IngestionValidationAgent",
    "EntityExtractionAgent", 
    "FinancialSnapshotAgent",
    "CashFlowAgent",
    "DebtAmortizationAgent",
    "InvestmentsAllocationAgent",
    "GoalsFundingAgent",
    "TaxAnalysisAgent",
    "RiskInsuranceAgent",
    "ComplianceLimitsAgent",
    "RecommendationEngineAgent",
    "ReportAssemblyAgent",
    "VisualizationAgent",
    "OrchestrationAgent"
]
