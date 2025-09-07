# Wealth Management AutoGen System

A comprehensive multi-agent financial analysis system built using the AutoGen framework that transforms raw financial data into actionable insights and executive reports.

## 🎯 System Overview

This system implements a **14-agent architecture** that follows the deterministic, auditable approach outlined in the Context.md file. Each agent has specific responsibilities and produces structured JSON outputs that feed into downstream analysis.

### Core Principles

- **Deterministic & Auditable**: Every computation is logged with explicit formulas
- **No Hidden Reasoning**: All transformations are transparent and reproducible  
- **Store-and-Forward JSON**: Each agent produces structured outputs for downstream consumption
- **DAG Execution**: Proper dependency management ensures correct execution order

## 🏗️ Architecture

### Agent Pipeline (DAG)

```
1. Ingestion & Validation → 2. Entity Extraction → 3. Financial Snapshot
                                    ↓
4. Cash Flow ← 5. Debt & Amortization ← 6. Investments & Allocation
                                    ↓
7. Goals & Funding ← 8. Tax Analysis ← 9. Risk & Insurance
                                    ↓
10. Compliance & Limits → 11. Recommendation Engine → 12. Report Assembly
                                    ↓
13. Visualization ← 14. Orchestration & Audit
```

### Agent Responsibilities

| Agent | Purpose | Key Outputs |
|-------|---------|-------------|
| **Ingestion & Validation** | Load CSV, validate schema | `data_raw`, `validation_report` |
| **Entity Extraction** | Parse raw data into structured objects | `profile`, `accounts`, `liabilities`, `goals` |
| **Financial Snapshot** | Top-down financial position | `assets`, `liabilities`, `net_worth` |
| **Cash Flow** | Monthly income/expense analysis | `monthly_income`, `monthly_expenses`, `surplus` |
| **Debt & Amortization** | Debt structure and payoff insights | `debt_summary`, `payoff_options` |
| **Investments & Allocation** | Portfolio analysis and rebalancing | `portfolio_summary`, `concentration_report` |
| **Goals & Funding** | Goal progress and funding strategies | `goal_progress`, `allocation_plan` |
| **Tax Analysis** | Tax optimization strategies | `tax_opportunities`, `estimated_savings` |
| **Risk & Insurance** | Protection coverage analysis | `risk_gaps`, `insurance_recommendations` |
| **Compliance & Limits** | Regulatory compliance checks | `compliance_report`, `guardrails` |
| **Recommendation Engine** | Actionable strategic plan | `phased_plan`, `KPIs` |
| **Report Assembly** | Executive report generation | `executive_summary`, `detailed_analysis` |
| **Visualization** | Charts and graphs | `net_worth_chart`, `allocation_charts` |
| **Orchestration** | Pipeline coordination and audit | `execution_log`, `audit_trail` |

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd Wealth_Managment_Autogen2

# Install dependencies
pip install -r requirements.txt
```

### 2. Data Preparation

Ensure your CSV file follows the expected schema with columns like:
- `profile__name`, `profile__age`, `profile__marital_status`
- `employment__salary_gross_annual`, `employment__pay_frequency`
- `accounts__type`, `accounts__balance`, `accounts__tax_status`
- `liabilities__type`, `liabilities__current_balance`
- `goals__name`, `goals__target_amount_future`

### 3. Run the System

```bash
# Run complete pipeline
python main.py

# Test individual agents
python main.py --test
```

## 📊 Key Features

### Deterministic Calculations

- **Net Worth**: Assets - Liabilities (with/without home)
- **Cash Flow**: Monthly income - Monthly expenses  
- **Savings Rate**: Annual surplus / Household income
- **Housing Ratio**: Housing payment / Gross monthly income
- **Debt-to-Income**: Total debt / Annual income

### Frequency Normalization

- **Biweekly**: `× 26/12` (26 pay periods per year)
- **Semimonthly**: `× 2` (2 pay periods per month)
- **Weekly**: `× 52/12` (52 weeks per year)
- **Annual**: `÷ 12` (monthly equivalent)

### Tax Optimization

- 401(k) contribution maximization
- HSA family limit optimization  
- Roth IRA eligibility analysis
- Tax-loss harvesting strategies
- Asset location optimization

## 🔧 Configuration

### System Parameters

```python
# config.py
ANALYSIS_PARAMS = {
    "single_stock_max_pct": 0.10,        # Max single stock concentration
    "emergency_fund_months": 6,          # Emergency fund target
    "housing_ratio_max": 0.28,           # Max housing expense ratio
    "debt_to_income_max": 0.43,          # Max debt-to-income ratio
    "rebalance_frequency": "quarterly",  # Portfolio rebalancing
    "tax_efficiency_target": 0.80        # Tax efficiency goal
}
```

### Agent Configuration

Each agent has configurable:
- System messages (role definitions)
- LLM configurations (model, temperature)
- Execution parameters

## 📁 Output Structure

```
outputs/
├── ingestion_validation_report.json
├── entity_extraction_output.json
├── financial_snapshot_output.json
├── cash_flow_output.json
├── complete_analysis_results.json
└── ...

logs/
└── wealth_management_analysis.log
```

## 🧪 Testing

### Individual Agent Testing

```bash
python main.py --test
```

This runs each agent independently to verify functionality.

### Output Validation

Each agent produces structured JSON that can be validated against expected schemas.

## 🔍 Example Output

### Financial Snapshot

```json
{
  "snapshot": {
    "assets": {
      "cash": 8250.45,
      "hysa": 18250.00,
      "investments": 170801.00,
      "property": 820000.00
    },
    "liabilities": {
      "mortgage": 588400.00,
      "auto": 21400.00,
      "student": 11800.00
    },
    "net_worth": {
      "excluding_home": 165001.45,
      "including_home": 397541.45,
      "home_equity": 231600.00
    }
  }
}
```

### Cash Flow Analysis

```json
{
  "monthly_income": {
    "alex": 14166.67,
    "partner": 4333.33,
    "total": 18500.00
  },
  "monthly_expenses": {
    "housing": 4080.12,
    "debt_payments": 668.40,
    "utilities": 240.00,
    "total": 9872.31
  },
  "net_monthly_cashflow": 8627.69,
  "savings_rate": 0.466
}
```

## 🚨 Error Handling

The system includes comprehensive error handling:

- **Data Validation**: Schema integrity checks
- **Graceful Degradation**: Fallbacks for missing data
- **Audit Logging**: Complete execution trail
- **Error Recovery**: Continue processing where possible

## 🔮 Future Enhancements

- **Tax Table Microservice**: Real-time tax bracket lookups
- **Compliance Rules Engine**: JSON-based rule validation
- **Document Intake Agent**: Policy document parsing
- **Scenario Simulator**: What-if analysis capabilities
- **Real-time Updates**: Live data integration

## 📚 Technical Details

### Dependencies

- **AutoGen**: Multi-agent framework
- **Pandas**: Data manipulation
- **NumPy**: Numerical computations
- **Matplotlib/Seaborn**: Data visualization
- **Logging**: Comprehensive audit trails

### Performance

- **Deterministic**: Same inputs always produce same outputs
- **Scalable**: Agent-based architecture supports parallelization
- **Auditable**: Complete computation trail for compliance
- **Reproducible**: Version-controlled analysis pipeline

## 🤝 Contributing

1. Follow the established agent architecture
2. Maintain deterministic calculations
3. Include comprehensive error handling
4. Add proper logging and audit trails
5. Update configuration files as needed

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues or questions:
1. Check the logs in `logs/wealth_management_analysis.log`
2. Review the audit trail in the output files
3. Verify data schema compliance
4. Check configuration parameters
--