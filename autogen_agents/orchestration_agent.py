"""
Orchestration & Audit Agent using AutoGen Framework
Purpose: Coordinate all agent activities, manage dependencies, and log decisions.
Features: DAG execution order, error handling, audit logging, reproducibility
"""
import json
import logging
import time
from datetime import datetime
from typing import Dict, Any, List, Tuple
from autogen import ConversableAgent, GroupChat, GroupChatManager
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OrchestrationAgent(ConversableAgent):
    def __init__(self):
        super().__init__(
            name="OrchestrationAgent",
            system_message=config.AGENT_CONFIGS["orchestration"]["system_message"],
            llm_config=config.AGENT_CONFIGS["orchestration"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.audit_log = []
        self.execution_results = {}
        self.start_time = None
        self.end_time = None

    def execute_wealth_management_analysis(self, csv_file_path: str) -> Dict[str, Any]:
        """
        Execute the complete wealth management analysis pipeline
        Returns: Complete analysis results and audit log
        """
        try:
            self.start_time = datetime.now()
            logger.info("Starting wealth management analysis pipeline...")
            
            # Step 1: Ingestion & Validation
            logger.info("Step 1: Ingestion & Validation")
            ingestion_result = self._execute_ingestion_validation(csv_file_path)
            self._log_step("ingestion_validation", ingestion_result)
            
            # Step 2: Entity Extraction
            logger.info("Step 2: Entity Extraction")
            entity_result = self._execute_entity_extraction(ingestion_result["data_raw"])
            self._log_step("entity_extraction", entity_result)
            
            # Step 3: Financial Snapshot
            logger.info("Step 3: Financial Snapshot")
            snapshot_result = self._execute_financial_snapshot(entity_result)
            self._log_step("financial_snapshot", snapshot_result)
            
            # Step 4: Cash Flow Analysis
            logger.info("Step 4: Cash Flow Analysis")
            cashflow_result = self._execute_cash_flow_analysis(entity_result, snapshot_result)
            self._log_step("cash_flow_analysis", cashflow_result)
            
            # Step 5: Debt & Amortization Analysis
            logger.info("Step 5: Debt & Amortization Analysis")
            debt_result = self._execute_debt_amortization(entity_result)
            self._log_step("debt_amortization", debt_result)
            
            # Step 6: Investments & Allocation Analysis
            logger.info("Step 6: Investments & Allocation Analysis")
            investments_result = self._execute_investments_allocation(entity_result)
            self._log_step("investments_allocation", investments_result)
            
            # Step 7: Goals & Funding Analysis
            logger.info("Step 7: Goals & Funding Analysis")
            goals_result = self._execute_goals_funding(entity_result, snapshot_result, cashflow_result)
            self._log_step("goals_funding", goals_result)
            
            # Step 8: Tax Analysis
            logger.info("Step 8: Tax Analysis")
            tax_result = self._execute_tax_analysis(entity_result, snapshot_result, cashflow_result, investments_result)
            self._log_step("tax_analysis", tax_result)
            
            # Step 9: Risk & Insurance Analysis
            logger.info("Step 9: Risk & Insurance Analysis")
            risk_result = self._execute_risk_insurance(entity_result, snapshot_result, cashflow_result)
            self._log_step("risk_insurance", risk_result)
            
            # Step 10: Compliance & Limits Analysis
            logger.info("Step 10: Compliance & Limits Analysis")
            compliance_result = self._execute_compliance_limits(entity_result, investments_result)
            self._log_step("compliance_limits", compliance_result)
            
            # Step 11: Recommendation Engine
            logger.info("Step 11: Recommendation Engine")
            recommendations_result = self._execute_recommendation_engine(
                snapshot_result, cashflow_result, debt_result, investments_result, goals_result,
                tax_result, risk_result, compliance_result
            )
            self._log_step("recommendation_engine", recommendations_result)
            
            # Step 12: Report Assembly
            logger.info("Step 12: Report Assembly")
            report_result = self._execute_report_assembly(
                {
                    "entity_result": entity_result,
                    "snapshot_result": snapshot_result,
                    "cashflow_result": cashflow_result,
                    "debt_result": debt_result,
                    "investments_result": investments_result,
                    "goals_result": goals_result,
                    "tax_result": tax_result,
                    "risk_result": risk_result,
                    "compliance_result": compliance_result,
                    "recommendations_result": recommendations_result
                }
            )
            self._log_step("report_assembly", report_result)
            
            # Step 13: Visualization
            logger.info("Step 13: Visualization")
            visualization_result = self._execute_visualization(
                {
                    "entity_result": entity_result,
                    "snapshot_result": snapshot_result,
                    "cashflow_result": cashflow_result,
                    "debt_result": debt_result,
                    "investments_result": investments_result,
                    "goals_result": goals_result,
                    "tax_result": tax_result,
                    "risk_result": risk_result,
                    "compliance_result": compliance_result,
                    "recommendations_result": recommendations_result
                }
            )
            self._log_step("visualization", visualization_result)
            
            # Step 14: Gemini AI Analysis
            logger.info("Step 14: Gemini AI Analysis")
            gemini_result = self._execute_gemini_analysis(
                {
                    "entity_result": entity_result,
                    "snapshot_result": snapshot_result,
                    "cashflow_result": cashflow_result,
                    "debt_result": debt_result,
                    "investments_result": investments_result,
                    "goals_result": goals_result,
                    "tax_result": tax_result,
                    "risk_result": risk_result,
                    "compliance_result": compliance_result,
                    "recommendations_result": recommendations_result,
                    "visualization_result": visualization_result
                }
            )
            self._log_step("gemini_analysis", gemini_result)
            
            # Generate final execution summary
            self.end_time = datetime.now()
            execution_summary = self._generate_execution_summary()
            
            # Save complete results
            complete_results = {
                "execution_summary": execution_summary,
                "audit_log": self.audit_log,
                "results": self.execution_results,
                "metadata": {
                    "start_time": self.start_time.isoformat(),
                    "end_time": self.end_time.isoformat(),
                    "total_duration": str(self.end_time - self.start_time),
                    "config_version": "1.0",
                    "analysis_parameters": config.ANALYSIS_PARAMS
                }
            }
            
            # Save to file
            with open(f"{config.OUTPUT_DIR}/complete_analysis_results.json", "w") as f:
                json.dump(complete_results, f, indent=2)
            
            logger.info("Wealth management analysis pipeline completed successfully")
            return complete_results
            
        except Exception as e:
            logger.error(f"Error during wealth management analysis: {str(e)}")
            self._log_error("pipeline_execution", str(e))
            raise

    def _execute_ingestion_validation(self, csv_file_path: str) -> Dict[str, Any]:
        """Execute ingestion and validation step"""
        try:
            from .ingestion_validation_agent import IngestionValidationAgent
            
            agent = IngestionValidationAgent(csv_file_path)
            data_raw, validation_report, normalized_types = agent.load_and_validate()
            
            return {
                "data_raw": data_raw,
                "validation_report": validation_report,
                "normalized_types": normalized_types,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in ingestion validation: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_entity_extraction(self, data_raw) -> Dict[str, Any]:
        """Execute entity extraction step"""
        try:
            from .entity_extraction_agent import EntityExtractionAgent
            
            agent = EntityExtractionAgent(data_raw)
            entities = agent.extract_entities()
            
            return {
                "entities": entities,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in entity extraction: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_financial_snapshot(self, entity_result: Dict) -> Dict[str, Any]:
        """Execute financial snapshot step"""
        try:
            from .financial_snapshot_agent import FinancialSnapshotAgent
            
            entities = entity_result.get("entities", {})
            agent = FinancialSnapshotAgent(entities)
            snapshot, metrics = agent.compute_snapshot()
            
            return {
                "snapshot": snapshot,
                "metrics": metrics,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in financial snapshot: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_cash_flow_analysis(self, entity_result: Dict, snapshot_result: Dict) -> Dict[str, Any]:
        """Execute cash flow analysis step"""
        try:
            from .cash_flow_agent import CashFlowAgent
            
            entities = entity_result.get("entities", {})
            financial_snapshot = snapshot_result.get("snapshot", {})
            agent = CashFlowAgent(entities, financial_snapshot)
            cash_flow_analysis = agent.analyze_cash_flow()
            
            return {
                "cash_flow_analysis": cash_flow_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in cash flow analysis: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_debt_amortization(self, entity_result: Dict) -> Dict[str, Any]:
        """Execute debt amortization analysis step"""
        try:
            from .debt_amortization_agent import DebtAmortizationAgent
            
            entities = entity_result.get("entities", {})
            agent = DebtAmortizationAgent(entities)
            debt_analysis = agent.analyze_debt_structure()
            
            return {
                "debt_analysis": debt_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in debt amortization: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_investments_allocation(self, entity_result: Dict) -> Dict[str, Any]:
        """Execute investments allocation analysis step"""
        try:
            from .investments_allocation_agent import InvestmentsAllocationAgent
            
            entities = entity_result.get("entities", {})
            agent = InvestmentsAllocationAgent(entities)
            portfolio_analysis = agent.analyze_portfolio()
            
            return {
                "portfolio_analysis": portfolio_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in investments allocation: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_goals_funding(self, entity_result: Dict, snapshot_result: Dict, cashflow_result: Dict) -> Dict[str, Any]:
        """Execute goals funding analysis step"""
        try:
            from .goals_funding_agent import GoalsFundingAgent
            
            entities = entity_result.get("entities", {})
            financial_snapshot = snapshot_result.get("snapshot", {})
            cash_flow_analysis = cashflow_result.get("cash_flow_analysis", {})
            
            agent = GoalsFundingAgent(entities, financial_snapshot, cash_flow_analysis)
            goals_analysis = agent.analyze_goals_and_funding()
            
            return {
                "goals_analysis": goals_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in goals funding: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_tax_analysis(self, entity_result: Dict, financial_snapshot_result: Dict, 
                             cash_flow_result: Dict, investments_result: Dict) -> Dict[str, Any]:
        """Execute tax analysis step"""
        try:
            from .tax_analysis_agent import TaxAnalysisAgent
            
            entities = entity_result.get("entities", {})
            financial_snapshot = financial_snapshot_result.get("snapshot", {})
            cash_flow = cash_flow_result
            investments_result = investments_result
            
            agent = TaxAnalysisAgent(entities, financial_snapshot, cash_flow, investments_result)
            tax_analysis = agent.analyze_tax_optimization()
            
            return {
                "tax_analysis": tax_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in tax analysis: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_risk_insurance(self, entity_result: Dict, financial_snapshot_result: Dict, 
                               cash_flow_result: Dict) -> Dict[str, Any]:
        """Execute risk and insurance analysis step"""
        try:
            from .risk_insurance_agent import RiskInsuranceAgent
            
            entities = entity_result.get("entities", {})
            financial_snapshot = financial_snapshot_result.get("snapshot", {})
            cash_flow = cash_flow_result
            
            agent = RiskInsuranceAgent(entities, financial_snapshot, cash_flow)
            risk_analysis = agent.analyze_risk_and_insurance()
            
            return {
                "risk_insurance": risk_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in risk and insurance analysis: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_compliance_limits(self, entity_result: Dict, investments_result: Dict) -> Dict[str, Any]:
        """Execute compliance and limits analysis step"""
        try:
            from .compliance_limits_agent import ComplianceLimitsAgent
            
            entities = entity_result.get("entities", {})
            investments_result = investments_result
            
            agent = ComplianceLimitsAgent(entities, investments_result)
            compliance_analysis = agent.analyze_compliance_and_limits()
            
            return {
                "compliance_limits": compliance_analysis,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in compliance and limits analysis: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_recommendation_engine(self, financial_snapshot_result: Dict, cash_flow_result: Dict,
                                     debt_result: Dict, investments_result: Dict, goals_result: Dict,
                                     tax_result: Dict, risk_result: Dict, compliance_result: Dict) -> Dict[str, Any]:
        """Execute recommendation engine step"""
        try:
            from .recommendation_engine_agent import RecommendationEngineAgent
            
            financial_snapshot = financial_snapshot_result.get("snapshot", {})
            cash_flow = cash_flow_result
            debt_analysis = debt_result.get("debt_analysis", {})
            investments_result = investments_result
            goals_analysis = goals_result.get("goals_analysis", {})
            tax_analysis = tax_result.get("tax_analysis", {})
            risk_analysis = risk_result.get("risk_insurance", {})
            compliance_analysis = compliance_result.get("compliance_limits", {})
            
            agent = RecommendationEngineAgent(
                financial_snapshot, cash_flow, debt_analysis, investments_result,
                goals_analysis, tax_analysis, risk_analysis, compliance_analysis
            )
            recommendations = agent.generate_recommendations()
            
            return {
                "recommendation_engine": recommendations,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in recommendation engine: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_report_assembly(self, all_results: Dict) -> Dict[str, Any]:
        """Execute report assembly step"""
        try:
            from .report_assembly_agent import ReportAssemblyAgent
            
            agent = ReportAssemblyAgent(all_results)
            executive_report = agent.assemble_executive_report()
            
            return {
                "report_assembly": executive_report,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in report assembly: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _execute_visualization(self, all_results: Dict) -> Dict[str, Any]:
        """Execute visualization step"""
        try:
            from .visualization_agent import VisualizationAgent
            
            agent = VisualizationAgent(all_results)
            visualizations = agent.generate_visualizations()
            
            return {
                "visualization": visualizations,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in visualization: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    def _execute_gemini_analysis(self, all_results: Dict) -> Dict[str, Any]:
        """Execute Gemini AI analysis step"""
        try:
            from .gemini_analysis_agent import GeminiAnalysisAgent
            
            agent = GeminiAnalysisAgent()
            
            # Perform comprehensive analysis using Gemini
            comprehensive_report = agent.generate_comprehensive_report(all_results)
            advanced_metrics = agent.calculate_advanced_metrics(all_results)
            
            # Generate personalized recommendations
            client_profile = all_results.get("entity_result", {}).get("entities", {})
            personalized_recommendations = agent.generate_personalized_recommendations(
                client_profile, all_results
            )
            
            return {
                "comprehensive_report": comprehensive_report,
                "advanced_metrics": advanced_metrics,
                "personalized_recommendations": personalized_recommendations,
                "status": "success"
            }
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {str(e)}")
            return {"status": "error", "error": str(e)}

    def _log_step(self, step_name: str, result: Dict[str, Any]):
        """Log execution step results"""
        step_log = {
            "step": step_name,
            "timestamp": datetime.now().isoformat(),
            "status": result.get("status", "unknown"),
            "result_keys": list(result.keys()) if isinstance(result, dict) else [],
            "error": result.get("error") if result.get("status") == "error" else None
        }
        
        self.audit_log.append(step_log)
        self.execution_results[step_name] = result
        
        logger.info(f"Step {step_name} completed with status: {result.get('status')}")

    def _log_error(self, step_name: str, error_message: str):
        """Log error information"""
        error_log = {
            "step": step_name,
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": error_message
        }
        
        self.audit_log.append(error_log)
        logger.error(f"Error in step {step_name}: {error_message}")

    def _generate_execution_summary(self) -> Dict[str, Any]:
        """Generate execution summary"""
        total_steps = len(self.audit_log)
        successful_steps = len([step for step in self.audit_log if step.get("status") == "success"])
        failed_steps = total_steps - successful_steps
        
        return {
            "total_steps": total_steps,
            "successful_steps": successful_steps,
            "failed_steps": failed_steps,
            "success_rate": successful_steps / total_steps if total_steps > 0 else 0,
            "execution_time": str(self.end_time - self.start_time) if self.start_time and self.end_time else "unknown"
        }

    def get_execution_summary(self) -> str:
        """Return a human-readable execution summary"""
        summary = self._generate_execution_summary()
        
        summary_text = f"""
        Wealth Management Analysis Pipeline Execution Summary:
        
        Total Steps: {summary['total_steps']}
        Successful Steps: {summary['successful_steps']}
        Failed Steps: {summary['failed_steps']}
        Success Rate: {summary['success_rate']:.1%}
        Execution Time: {summary['execution_time']}
        
        Start Time: {self.start_time.isoformat() if self.start_time else 'N/A'}
        End Time: {self.end_time.isoformat() if self.end_time else 'N/A'}
        """
        
        return summary_text

if __name__ == "__main__":
    import sys
    
    csv_file = sys.argv[1] if len(sys.argv) > 1 else config.DATA_FILE
    
    orchestrator = OrchestrationAgent()
    results = orchestrator.execute_wealth_management_analysis(csv_file)
    
    print(orchestrator.get_execution_summary())
    print(f"Complete analysis results saved to {config.OUTPUT_DIR}/complete_analysis_results.json")
