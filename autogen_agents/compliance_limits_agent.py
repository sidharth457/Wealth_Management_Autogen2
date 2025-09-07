"""
Compliance & Limits Agent using AutoGen Framework
Purpose: Regulatory compliance checks.
Outputs: compliance_report[], guardrails
"""
import json
import logging
from typing import Dict, Any, List
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComplianceLimitsAgent(ConversableAgent):
    def __init__(self, entities: Dict[str, Any], investments_result: Dict[str, Any]):
        super().__init__(
            name="ComplianceLimitsAgent",
            system_message=config.AGENT_CONFIGS["compliance_limits"]["system_message"],
            llm_config=config.AGENT_CONFIGS["compliance_limits"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.entities = entities
        self.investments_result = investments_result
        self.compliance_analysis = {}

    def analyze_compliance_and_limits(self) -> Dict[str, Any]:
        """Analyze regulatory compliance and investment policy compliance"""
        try:
            logger.info("Starting compliance and limits analysis...")
            
            # Extract relevant data
            employment = self.entities.get('employment', {})
            partner_employment = self.entities.get('partner_employment', {})
            accounts = self.entities.get('accounts', [])
            
            # Check contribution limits
            contribution_limits_check = self._check_contribution_limits(employment, partner_employment)
            
            # Check investment policy compliance
            investment_policy_compliance = self._check_investment_policy_compliance(accounts)
            
            # Check regulatory guardrails
            regulatory_guardrails = self._check_regulatory_guardrails(entities, investments_result)
            
            # Generate compliance report
            compliance_report = self._generate_compliance_report(
                contribution_limits_check, investment_policy_compliance, regulatory_guardrails
            )
            
            # Build compliance analysis
            self.compliance_analysis = {
                "contribution_limits_check": contribution_limits_check,
                "investment_policy_compliance": investment_policy_compliance,
                "regulatory_guardrails": regulatory_guardrails,
                "compliance_report": compliance_report,
                "overall_compliance_score": self._calculate_overall_compliance_score(),
                "violations_count": len([v for v in compliance_report if v.get('status') == 'violation'])
            }
            
            logger.info("Compliance and limits analysis completed successfully")
            return self.compliance_analysis
            
        except Exception as e:
            logger.error(f"Error during compliance and limits analysis: {str(e)}")
            raise

    def _check_contribution_limits(self, employment: Dict, partner_employment: Dict) -> Dict[str, Any]:
        """Check retirement account contribution limits"""
        # 2025 contribution limits
        employee_401k_limit = 23000
        catch_up_401k_limit = 7500
        ira_limit = 7000
        ira_catch_up_limit = 1000
        hsa_individual_limit = 4150
        hsa_family_limit = 8300
        hsa_catch_up_limit = 1000
        
        # Check current contributions
        alex_401k_contribution = employment.get('retirement_contributions', {}).get('401k_employee_contribution', 0)
        partner_401k_contribution = partner_employment.get('retirement_contributions', {}).get('401k_employee_contribution', 0)
        
        alex_ira_contribution = employment.get('retirement_contributions', {}).get('ira_contribution', 0)
        partner_ira_contribution = partner_employment.get('retirement_contributions', {}).get('ira_contribution', 0)
        
        alex_hsa_contribution = employment.get('retirement_contributions', {}).get('hsa_contribution', 0)
        
        # Check ages for catch-up eligibility
        alex_age = employment.get('profile', {}).get('age', 35)
        partner_age = partner_employment.get('profile', {}).get('age', 35)
        
        # Calculate limits
        alex_401k_limit = employee_401k_limit + (catch_up_401k_limit if alex_age >= 50 else 0)
        partner_401k_limit = employee_401k_limit + (catch_up_401k_limit if partner_age >= 50 else 0)
        
        alex_ira_limit = ira_limit + (ira_catch_up_limit if alex_age >= 50 else 0)
        partner_ira_limit = ira_limit + (ira_catch_up_limit if partner_age >= 50 else 0)
        
        alex_hsa_limit = hsa_family_limit + (hsa_catch_up_limit if alex_age >= 55 else 0)
        
        # Check for violations
        violations = []
        
        if alex_401k_contribution > alex_401k_limit:
            violations.append({
                "type": "401k_contribution_exceeded",
                "person": "Alex",
                "limit": alex_401k_limit,
                "contribution": alex_401k_contribution,
                "excess": alex_401k_contribution - alex_401k_limit,
                "severity": "high"
            })
        
        if partner_401k_contribution > partner_401k_limit:
            violations.append({
                "type": "401k_contribution_exceeded",
                "person": "Partner",
                "limit": partner_401k_limit,
                "contribution": partner_401k_contribution,
                "excess": partner_401k_contribution - partner_401k_limit,
                "severity": "high"
            })
        
        if alex_ira_contribution > alex_ira_limit:
            violations.append({
                "type": "ira_contribution_exceeded",
                "person": "Alex",
                "limit": alex_ira_limit,
                "contribution": alex_ira_contribution,
                "excess": alex_ira_contribution - alex_ira_limit,
                "severity": "high"
            })
        
        if partner_ira_contribution > partner_ira_limit:
            violations.append({
                "type": "ira_contribution_exceeded",
                "person": "Partner",
                "limit": partner_ira_limit,
                "contribution": partner_ira_contribution,
                "excess": partner_ira_contribution - partner_ira_limit,
                "severity": "high"
            })
        
        if alex_hsa_contribution > alex_hsa_limit:
            violations.append({
                "type": "hsa_contribution_exceeded",
                "person": "Alex",
                "limit": alex_hsa_limit,
                "contribution": alex_hsa_contribution,
                "excess": alex_hsa_contribution - alex_hsa_limit,
                "severity": "high"
            })
        
        return {
            "limits": {
                "alex_401k_limit": alex_401k_limit,
                "partner_401k_limit": partner_401k_limit,
                "alex_ira_limit": alex_ira_limit,
                "partner_ira_limit": partner_ira_limit,
                "alex_hsa_limit": alex_hsa_limit
            },
            "current_contributions": {
                "alex_401k": alex_401k_contribution,
                "partner_401k": partner_401k_contribution,
                "alex_ira": alex_ira_contribution,
                "partner_ira": partner_ira_contribution,
                "alex_hsa": alex_hsa_contribution
            },
            "violations": violations,
            "status": "compliant" if not violations else "violations_found"
        }

    def _check_investment_policy_compliance(self, accounts: List[Dict]) -> Dict[str, Any]:
        """Check investment policy compliance"""
        # Check for single-stock concentration violations
        concentration_violations = []
        
        for account in accounts:
            account_type = account.get('accounts__type', '')
            if account_type == 'taxable':
                # Check for excessive single-stock concentration
                holdings = account.get('holdings', [])
                total_value = sum(holding.get('quantity', 0) * holding.get('price', 0) for holding in holdings)
                
                for holding in holdings:
                    holding_value = holding.get('quantity', 0) * holding.get('price', 0)
                    if total_value > 0:
                        concentration_pct = holding_value / total_value
                        if concentration_pct > config.ANALYSIS_PARAMS["single_stock_max_pct"]:
                            concentration_violations.append({
                                "type": "single_stock_concentration",
                                "account": account_type,
                                "symbol": holding.get('symbol', ''),
                                "concentration": concentration_pct,
                                "limit": config.ANALYSIS_PARAMS["single_stock_max_pct"],
                                "severity": "medium"
                            })
        
        # Check for prohibited investments
        prohibited_investments = []
        prohibited_types = ['cryptocurrency', 'penny_stocks', 'leveraged_etfs']
        
        for account in accounts:
            holdings = account.get('holdings', [])
            for holding in holdings:
                security_type = holding.get('security_type', '')
                if any(prohibited in security_type.lower() for prohibited in prohibited_types):
                    prohibited_investments.append({
                        "type": "prohibited_investment",
                        "account": account.get('accounts__type', ''),
                        "symbol": holding.get('symbol', ''),
                        "security_type": security_type,
                        "severity": "high"
                    })
        
        return {
            "concentration_violations": concentration_violations,
            "prohibited_investments": prohibited_investments,
            "total_violations": len(concentration_violations) + len(prohibited_investments),
            "status": "compliant" if not (concentration_violations or prohibited_investments) else "violations_found"
        }

    def _check_regulatory_guardrails(self, entities: Dict, investments_result: Dict) -> Dict[str, Any]:
        """Check regulatory guardrails and compliance"""
        guardrails = []
        
        # Check for required minimum distributions (RMDs)
        profile = entities.get('profile', {})
        alex_age = profile.get('age', 35)
        
        if alex_age >= 73:  # RMD age for 2025
            guardrails.append({
                "type": "rmd_required",
                "description": "Required Minimum Distributions must begin",
                "deadline": "April 1st of year following 73rd birthday",
                "severity": "high",
                "action_required": "Begin RMDs from traditional IRAs and 401(k)s"
            })
        
        # Check for excess contribution corrections
        # This would typically come from previous year's tax returns
        guardrails.append({
            "type": "excess_contribution_monitoring",
            "description": "Monitor for excess contributions that need correction",
            "deadline": "October 15th of following year",
            "severity": "medium",
            "action_required": "Review contributions and correct any excess amounts"
        })
        
        # Check for wash sale violations
        # This would typically come from trading activity analysis
        guardrails.append({
            "type": "wash_sale_monitoring",
            "description": "Monitor for wash sale violations in taxable accounts",
            "deadline": "Ongoing",
            "severity": "medium",
            "action_required": "Avoid repurchasing substantially identical securities within 30 days"
        })
        
        return {
            "guardrails": guardrails,
            "total_guardrails": len(guardrails),
            "high_priority_count": len([g for g in guardrails if g.get('severity') == 'high'])
        }

    def _generate_compliance_report(self, contribution_limits_check: Dict, 
                                  investment_policy_compliance: Dict, 
                                  regulatory_guardrails: Dict) -> List[Dict[str, Any]]:
        """Generate comprehensive compliance report"""
        compliance_report = []
        
        # Add contribution limit violations
        for violation in contribution_limits_check.get('violations', []):
            compliance_report.append({
                "category": "contribution_limits",
                "type": violation['type'],
                "description": f"{violation['person']} exceeded {violation['type'].replace('_', ' ').title()} limit by ${violation['excess']:,.2f}",
                "status": "violation",
                "severity": violation['severity'],
                "action_required": f"Reduce {violation['type'].replace('_', ' ').title()} contribution by ${violation['excess']:,.2f}",
                "deadline": "Immediate"
            })
        
        # Add investment policy violations
        for violation in investment_policy_compliance.get('concentration_violations', []):
            compliance_report.append({
                "category": "investment_policy",
                "type": violation['type'],
                "description": f"Single stock concentration of {violation['concentration']:.1%} exceeds {violation['limit']:.1%} limit",
                "status": "violation",
                "severity": violation['severity'],
                "action_required": f"Reduce {violation['symbol']} position to below {violation['limit']:.1%}",
                "deadline": "30 days"
            })
        
        for violation in investment_policy_compliance.get('prohibited_investments', []):
            compliance_report.append({
                "category": "investment_policy",
                "type": violation['type'],
                "description": f"Prohibited investment type: {violation['security_type']}",
                "status": "violation",
                "severity": violation['severity'],
                "action_required": f"Liquidate {violation['symbol']} position",
                "deadline": "Immediate"
            })
        
        # Add regulatory guardrails
        for guardrail in regulatory_guardrails.get('guardrails', []):
            compliance_report.append({
                "category": "regulatory",
                "type": guardrail['type'],
                "description": guardrail['description'],
                "status": "monitoring",
                "severity": guardrail['severity'],
                "action_required": guardrail['action_required'],
                "deadline": guardrail['deadline']
            })
        
        # Sort by severity and deadline
        severity_order = {"high": 1, "medium": 2, "low": 3}
        compliance_report.sort(key=lambda x: (severity_order.get(x.get('severity', 'low'), 3), x.get('deadline', '')))
        
        return compliance_report

    def _calculate_overall_compliance_score(self) -> float:
        """Calculate overall compliance score (0-100, higher = better compliance)"""
        base_score = 100
        
        # Deduct points for violations
        contribution_violations = len(self.compliance_analysis.get('contribution_limits_check', {}).get('violations', []))
        investment_violations = len(self.compliance_analysis.get('investment_policy_compliance', {}).get('concentration_violations', []))
        prohibited_investments = len(self.compliance_analysis.get('investment_policy_compliance', {}).get('prohibited_investments', []))
        
        # Deduct points based on violation severity
        base_score -= (contribution_violations * 15)  # High severity
        base_score -= (investment_violations * 10)    # Medium severity
        base_score -= (prohibited_investments * 20)   # High severity
        
        return max(0, base_score)

    def get_compliance_summary(self) -> str:
        """Return a human-readable compliance summary"""
        summary = f"""
        Compliance & Limits Analysis Summary:
        
        CONTRIBUTION LIMITS CHECK:
        """
        
        contribution_check = self.compliance_analysis.get('contribution_limits_check', {})
        summary += f"""
          Status: {contribution_check.get('status', 'N/A')}
          Violations Found: {len(contribution_check.get('violations', []))}
        """
        
        if contribution_check.get('violations'):
            summary += "\n          Violations:\n"
            for violation in contribution_check['violations']:
                summary += f"            • {violation['person']}: {violation['type'].replace('_', ' ').title()} exceeded by ${violation['excess']:,.2f}\n"
        
        summary += f"""
        
        INVESTMENT POLICY COMPLIANCE:
        """
        
        investment_compliance = self.compliance_analysis.get('investment_policy_compliance', {})
        summary += f"""
          Status: {investment_compliance.get('status', 'N/A')}
          Concentration Violations: {len(investment_compliance.get('concentration_violations', []))}
          Prohibited Investments: {len(investment_compliance.get('prohibited_investments', []))}
        """
        
        summary += f"""
        
        REGULATORY GUARDRAILS:
        """
        
        regulatory_guardrails = self.compliance_analysis.get('regulatory_guardrails', {})
        summary += f"""
          Total Guardrails: {regulatory_guardrails.get('total_guardrails', 0)}
          High Priority Items: {regulatory_guardrails.get('high_priority_count', 0)}
        """
        
        summary += f"""
        
        OVERALL COMPLIANCE:
        Compliance Score: {self.compliance_analysis.get('overall_compliance_score', 0):.0f}/100
        Total Violations: {self.compliance_analysis.get('violations_count', 0)}
        
        COMPLIANCE REPORT:
        """
        
        compliance_report = self.compliance_analysis.get('compliance_report', [])
        for item in compliance_report:
            summary += f"  • {item['description']} - {item['action_required']} (Deadline: {item['deadline']})\n"
        
        return summary

if __name__ == "__main__":
    import sys
    import json
    
    # Load entities and investments from JSON
    entities_path = sys.argv[1] if len(sys.argv) > 1 else f"{config.OUTPUT_DIR}/entity_extraction_output.json"
    investments_path = sys.argv[2] if len(sys.argv) > 2 else f"{config.OUTPUT_DIR}/investments_allocation_output.json"
    
    with open(entities_path, "r") as f:
        entities = json.load(f)
    
    with open(investments_path, "r") as f:
        investments_data = json.load(f)
        investments_result = investments_data
    
    agent = ComplianceLimitsAgent(entities, investments_result)
    compliance_analysis = agent.analyze_compliance_and_limits()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/compliance_limits_output.json", "w") as f:
        json.dump(compliance_analysis, f, indent=2)
    
    print(agent.get_compliance_summary())
    print(f"Compliance analysis output saved to {config.OUTPUT_DIR}/compliance_limits_output.json")
