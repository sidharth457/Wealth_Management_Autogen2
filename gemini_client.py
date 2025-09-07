"""
Gemini API Client for Wealth Management Calculations and Summaries
Provides a unified interface to Google's Gemini model for financial analysis
Uses direct HTTP API calls to the Gemini REST endpoint
"""

import os
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GeminiClient:
    """Client for interacting with Google's Gemini API via direct HTTP calls"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Gemini client"""
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("Gemini API key not found. Set GEMINI_API_KEY environment variable.")
        
        # Gemini API endpoint and model
        self.model = os.getenv('GEMINI_MODEL', 'gemini-2.0-flash')
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        
        # Headers for API calls
        self.headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': self.api_key
        }
        
        self.logger = logging.getLogger(__name__)
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)

    def _rubric(self, kind: str, currency: str = "USD") -> str:
        """Industry-grade rubric for polishing outputs to a professional standard."""
        currency_note = f"All monetary figures must use {currency} with symbols (e.g., ${currency if currency != 'USD' else ''}) and thousands separators." if currency else "Use standard currency formatting with symbol and thousands separators."
        base = (
            "- Executive tone: concise, confident, and client-ready\n"
            "- Structure: clear headings and bullet points; no code blocks, no JSON\n"
            "- Quantification: include amounts, cadence, and expected impact\n"
            "- Consistency: consistent currency, units, and terminology across sections\n"
            "- Actionability: prioritized action items with timelines and checkpoints\n"
            "- Accuracy: do not invent data; if estimating, state the assumption\n"
            "- Compliance: include a short 'Compliance Notice' that advice is educational, not investment advice\n"
            f"- Currency: {currency_note}\n"
        )
        kind_specific = {
            "portfolio": "- Include allocation targets, drift thresholds, and rebalancing triggers\n- Highlight concentration and cost controls",
            "tax": "- Include current bracket, deferral limits, and TLH cadence\n- Quantify estimated annual savings where possible",
            "risk": "- Identify coverage gaps with target coverage amounts\n- Note probability/impact qualitatively",
            "executive_summary": "- Sections: Overview, Key Metrics, Top Risks, Next 90 Days Actions",
            "action_plan": "- Phased plan with monthly cadence and checkpoints; avoid placeholders"
        }.get(kind, "")
        return base + ("\n" + kind_specific if kind_specific else "")

    def _refine_with_rubric(self, text: str, kind: str, currency: str = "USD") -> Dict[str, Any]:
        """Second-pass refinement to meet industry rubric. Returns the refined text result dict."""
        try:
            rubric = self._rubric(kind, currency)
            prompt = f"""
You are a professional editor specializing in financial reports. Improve the following content to meet the industry rubric. Preserve facts; improve clarity, structure, and professionalism.

Rubric:
{rubric}

Content to improve:
{text}

Output rules:
- Output clean Markdown only (no JSON, no code blocks)
- Keep it client-ready and concise
- If any section is missing, add it with reasonable assumptions clearly labeled
"""
            result = self._call_gemini_api(prompt, temperature=0.15)
            return result if result.get("success") and result.get("text") else {"success": False, "error": "Refinement failed"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _call_gemini_api(self, prompt: str, temperature: float = 0.2, top_p: float = 0.9, top_k: int = 40, max_output_tokens: int = 2048) -> Dict[str, Any]:
        """Make a direct API call to Gemini"""
        try:
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": temperature,
                    "topP": top_p,
                    "topK": top_k,
                    "maxOutputTokens": max_output_tokens
                }
            }
            
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extract the generated text from the response
            if 'candidates' in result and len(result['candidates']) > 0:
                generated_text = result['candidates'][0]['content']['parts'][0]['text']
                return {"success": True, "text": generated_text, "raw_response": result}
            else:
                return {"success": False, "error": "No response generated", "raw_response": result}
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTP request error: {str(e)}")
            return {"success": False, "error": f"HTTP request failed: {str(e)}"}
        except Exception as e:
            self.logger.error(f"Error calling Gemini API: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _create_financial_prompt(self, task: str, data: Dict[str, Any], context: str = "", output_format_hint: str = "markdown", few_shot: Optional[str] = None) -> str:
        """Create a structured, high-quality prompt for financial analysis.
        output_format_hint: 'markdown' or 'json' for stricter structure requirements
        few_shot: optional exemplar text to guide style/structure
        """
        output_rules = (
            "Output clean Markdown with headings and bullet points. "
            "Be specific with amounts, timeframes, and action items. Do not use code blocks."
        ) if output_format_hint == "markdown" else (
            "Output valid JSON only. No prose. Use double-quoted keys."
        )

        examples_block = f"\n\nExample (for style and structure):\n{few_shot}\n" if few_shot else ""

        prompt = f"""
You are an expert financial analyst.

Task: {task}

Context:
{context}

Client Data:
{json.dumps(data, indent=2)}

Instructions:
- Provide specific calculations (show simple formulas where helpful)
- Make recommendations that are actionable and prioritized
- Use precise financial terminology and quantify impacts
- {output_rules}
{examples_block}

Now produce the analysis:
"""
        return prompt.strip()

    def _few_shot(self, kind: str) -> Optional[str]:
        """Minimal few-shot exemplars to guide structure; kept short to reduce token use."""
        examples: Dict[str, str] = {
            "portfolio": (
                "## Allocation\n"
                "- Stocks: 70%\n- Bonds: 25%\n- Cash: 5%\n\n"
                "## Risk & Concentration\n- Largest position < 10% per holding (OK)\n- Action: Rebalance quarterly to targets (±5%)\n\n"
                "## Action Items\n- Shift 3% from cash to bonds\n- TLH threshold: $1,000 per lot"
            ),
            "tax": (
                "## Summary\n- Estimated marginal rate: 32%\n\n"
                "## Strategies\n- Max 401(k) deferral to $23,000\n- HSA to family max\n- Quarterly TLH in taxable account"
            ),
            "risk": (
                "## Coverage Gaps\n- Life: +$250k recommended\n\n"
                "## Actions\n- Add umbrella policy ($1M)\n- Review disability coverage"
            ),
            "executive_summary": (
                "## Executive Summary\n- Net worth trend improving\n- 3 key actions this quarter: EF top-up, 401(k) max, rebalance\n\n"
                "## Next 90 Days\n- Complete EF to 6 months\n- Automate savings cadence\n- Portfolio rebalance"
            ),
            "action_plan": (
                "Phase 1 (0–6 months)\n- Emergency fund to 6 months ($X/mo)\n- Max HSA ($Y/mo)\n\n"
                "Phase 2 (7–24 months)\n- Increase Roth IRA contributions\n- TLH quarterly\n\n"
                "Monitoring\n- Monthly: budget review\n- Quarterly: allocation drift"
            ),
        }
        return examples.get(kind)
    
    def calculate_financial_metrics(self, data: Dict[str, Any], metrics: List[str]) -> Dict[str, Any]:
        """Calculate specific financial metrics using Gemini"""
        task = f"Calculate the following financial metrics: {', '.join(metrics)}"
        context = "Return concise Markdown with the metric names as bold labels and values."
        prompt = self._create_financial_prompt(task, data, context, output_format_hint="markdown")
        result = self._call_gemini_api(prompt, temperature=0.2)
        # Lightweight retry if response is weak
        if not result.get("success") or len(result.get("text", "")) < 40:
            prompt = self._create_financial_prompt(task, data, context + "\nIf any value is missing, estimate and state the assumption.", output_format_hint="markdown")
            result = self._call_gemini_api(prompt, temperature=0.25)
        
        if result["success"]:
            self.logger.info(f"Gemini response received for metrics: {metrics}")
            return result
        else:
            self.logger.error(f"Failed to get Gemini response: {result['error']}")
            return result
    
    def generate_financial_summary(self, analysis_results: Dict[str, Any], summary_type: str) -> Dict[str, Any]:
        """Generate financial summaries using Gemini"""
        task = f"Generate a comprehensive {summary_type} summary"
        context = (
            "Write an executive-ready summary for a wealth management report. Use the exact headings in the template. "
            "Integrate insights from prior analysis (portfolio, tax, risk, etc.) to populate each section with concise, quantified statements."
        )

        format_template = (
            "Executive Summary\n\n"
            "Overview\n\n"
            "Key Metrics\n\n"
            "Top Risks\n\n"
            "Next 90 Days Actions\n\n"
            "Asset Allocation & Investment Strategy\n"
            "Investment Portfolio Allocation - Account Types and Asset Classes\n\n"
            "Debt Management Assessment\n\n"
            "Tax Optimization Strategy\n"
            "Current Tax Efficiency Analysis\n\n"
            "Recommended Tax Strategies\n"
            "Immediate Actions (next 12 months)\n\n"
            "Medium-term Optimization (12–36 months)\n\n"
            "Risk Management & Insurance Review\n"
            "Current Coverage Assessment\n\n"
            "Risk Mitigation Recommendations\n"
            "Insurance Optimization Opportunities\n\n"
            "Compliance & Regulatory Considerations\n"
            "Retirement Plan Compliance\n\n"
            "Investment Account Considerations\n\n"
            "Compliance Notice\n"
        )

        prompt = self._create_financial_prompt(
            task,
            analysis_results,
            context + "\n\nUse the following template EXACTLY (matching headings and order). Populate with concise bullets and quantified actions.\n\n" + format_template,
            output_format_hint="markdown",
            few_shot=self._few_shot("executive_summary")
        )
        result = self._call_gemini_api(prompt, temperature=0.25)
        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "executive_summary")
            if refined.get("success") and refined.get("text"):
                result = refined
        if result.get("success"):
            self.logger.info(f"Gemini summary generated for type: {summary_type}")
            return {
                "success": True,
                "summary_type": summary_type,
                "summary": result.get("text", ""),
                "raw_response": result.get("raw_response")
            }
        self.logger.error(f"Failed to generate summary: {result.get('error')}")
        return result
    
    def analyze_investment_portfolio(self, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze investment portfolio using Gemini"""
        task = "Analyze the investment portfolio for allocation, risk, concentration, and optimization opportunities"
        context = "Sections: Allocation, Risk & Concentration, Costs, Rebalancing Plan, Action Items. Quantify changes."
        prompt = self._create_financial_prompt(task, portfolio_data, context, output_format_hint="markdown", few_shot=self._few_shot("portfolio"))
        result = self._call_gemini_api(prompt, temperature=0.25)

        # Refine to industry-grade output if initial call succeeded
        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "portfolio")
            if refined.get("success") and refined.get("text"):
                result = refined

        if result.get("success"):
            self.logger.info("Portfolio analysis completed via Gemini")
            return result
        else:
            self.logger.error(f"Failed to analyze portfolio: {result.get('error')}")
            return result
    
    def generate_tax_optimization_plan(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate tax optimization plan using Gemini"""
        task = "Create a comprehensive tax optimization plan"
        context = "Sections: Summary, Bracket, Deferrals, Accounts (401k/Roth/HSA), Harvesting, Action Items with amounts and cadence."
        prompt = self._create_financial_prompt(task, financial_data, context, output_format_hint="markdown", few_shot=self._few_shot("tax"))
        result = self._call_gemini_api(prompt, temperature=0.25)

        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "tax")
            if refined.get("success") and refined.get("text"):
                result = refined

        if result.get("success"):
            self.logger.info("Tax optimization plan generated via Gemini")
            return result
        else:
            self.logger.error(f"Failed to generate tax plan: {result.get('error')}")
            return result
    
    def create_risk_assessment(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive risk assessment using Gemini"""
        task = "Perform a comprehensive risk assessment and insurance analysis"
        context = "Sections: Coverage Summary, Gaps, Probability/Impact, Recommended Actions with target coverage amounts."
        prompt = self._create_financial_prompt(task, financial_data, context, output_format_hint="markdown", few_shot=self._few_shot("risk"))
        result = self._call_gemini_api(prompt, temperature=0.25)

        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "risk")
            if refined.get("success") and refined.get("text"):
                result = refined

        if result.get("success"):
            self.logger.info("Risk assessment completed via Gemini")
            return result
        else:
            self.logger.error(f"Failed to create risk assessment: {result.get('error')}")
            return result

    def generate_compliance_review(self, financial_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate compliance & regulatory considerations using Gemini"""
        task = "Compliance and regulatory review for contributions, allocation limits, concentration, and ratios"
        context = (
            "Cover: retirement plan contribution limits (401k/Roth/HSA), single-stock concentration thresholds, wash-sale considerations, "
            "debt-to-income and housing ratio checks, and account-specific regulatory notes. Provide clear pass/fail flags and actions."
        )
        prompt = self._create_financial_prompt(task, financial_data, context, output_format_hint="markdown")
        result = self._call_gemini_api(prompt, temperature=0.2)
        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "executive_summary")
            if refined.get("success") and refined.get("text"):
                result = refined
        if result.get("success"):
            self.logger.info("Compliance review generated via Gemini")
            return result
        self.logger.error(f"Failed to generate compliance review: {result.get('error')}")
        return result
    
    def generate_action_plan(self, all_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive action plan using Gemini"""
        # Build an explicit non-JSON, step-by-step format prompt per product spec
        client_name = all_analysis.get("client_name") or all_analysis.get("profile__name") or "Client"
        currency = all_analysis.get("currency", "USD")
        # Allow passing through prior analysis text for richer context
        prior_text = ""
        try:
            prior = all_analysis.get("prior_analysis_text") or []
            if isinstance(prior, list):
                prior_text = "\n\n".join(str(p) for p in prior if p)
            elif isinstance(prior, str):
                prior_text = prior
        except Exception:
            prior_text = ""
        
        prompt = f"""
You are a senior wealth planner. Using the client's data and analysis below, write a hyper-personalized action plan for {client_name}.

CRITICAL OUTPUT RULES (must follow exactly):
- Do NOT output JSON. Output clean Markdown text only.
- Use the exact section names and structure shown in the Format Template.
- Use client-specific figures in {currency}. If not explicitly provided, derive them from the inputs and typical assumptions.
- Be concise but specific. Include amounts, cadence, checkpoints, and expected outcomes.

Client & Analysis Context:
{json.dumps(all_analysis, indent=2)}

Prior Analysis Notes (free text):
{prior_text}

Format Template (use these headings verbatim):
Phase 1: Foundation Strengthening (Months 0–6)
Priority 1 — Complete Emergency Fund
Objective: ...

Step 1: ...
Step 2: ...
Step 3: ...
Step 4: ...
Step 5: ...

Priority 2 — Optimize Tax-Advantaged Savings
Objective: ...

Step 6: ...
Step 7: ...
Step 8: ...
Step 9: ...

Cadence
Monthly: ...
Quarterly: ...

Expected outputs by end of Phase 1
...

Phase 2: Goal Acceleration (Months 7–24)
Track A — Retirement Savings Enhancement
Objective: ...
Step 10: ...
Step 11: ...
Step 12: ...

Track B — College Funding Strategy
Objective: ...
Step 13: ...
Step 14: ...
Step 15: ...

Track C — Kitchen Renovation Planning
Objective: ...
Step 16: ...
Step 17: ...

Cadence
Monthly: ...
Quarterly: ...
Annually: ...

Expected outputs by end of Phase 2
...

Phase 3: Wealth Optimization (Years 2–3)
Pillar 1 — Tax-Loss Harvesting (TLH)
Objective: ...
Step 18: ...
Step 19: ...
Expected annual tax alpha
...

Pillar 2 — Asset Allocation Refinement
Objective: ...
Step 20: ...
Step 21: ...

Pillar 3 — Income Enhancement
Objective: ...
Step 22: ...
Step 23: ...

Cadence
Quarterly: ...
Semi-annually: ...
Annually: ...

Expected outputs by end of Phase 3
...

Monitoring & Governance
Monthly Reviews
...
Quarterly Reviews
...
Annual Reviews
...

Expected Outcomes
By <date>
...
By <milestone>
...

Implementation Checklist
Immediate (Week 1)
...
Start of Month 7
...
Quarterly Thereafter
...
Annually
...

Important: Use only the Markdown text structure above. No code blocks. No JSON. No prefatory text.
"""
        result = self._call_gemini_api(prompt, temperature=0.25)
        if result.get("success") and result.get("text"):
            refined = self._refine_with_rubric(result["text"], "action_plan", currency)
            if refined.get("success") and refined.get("text"):
                result = refined
        if result.get("success"):
            self.logger.info("Action plan generated via Gemini")
            return result
        self.logger.error(f"Failed to generate action plan: {result.get('error')}")
        return result
    
    def batch_process_analysis(self, data: Dict[str, Any], analysis_types: List[str]) -> Dict[str, Any]:
        """Process multiple types of analysis in batch"""
        results = {}
        
        for analysis_type in analysis_types:
            self.logger.info(f"Processing {analysis_type} analysis...")
            
            if analysis_type == "portfolio":
                results[analysis_type] = self.analyze_investment_portfolio(data)
            elif analysis_type == "tax":
                results[analysis_type] = self.generate_tax_optimization_plan(data)
            elif analysis_type == "risk":
                results[analysis_type] = self.create_risk_assessment(data)
            elif analysis_type == "action_plan":
                results[analysis_type] = self.generate_action_plan(data)
            else:
                results[analysis_type] = {"success": False, "error": f"Unknown analysis type: {analysis_type}"}
        
        return results

# Example usage and testing
if __name__ == "__main__":
    # Test the Gemini client
    try:
        client = GeminiClient()
        print("Gemini client initialized successfully!")
        
        # Test with sample data
        sample_data = {
            "client_name": "Test Client",
            "age": 35,
            "income": 100000,
            "investments": 50000
        }
        
        # Test calculation
        result = client.calculate_financial_metrics(sample_data, ["debt_to_income_ratio", "savings_rate"])
        print(f"Calculation result: {result}")
        
    except Exception as e:
        print(f"Error initializing Gemini client: {e}")
        print("Make sure to set GEMINI_API_KEY environment variable")
