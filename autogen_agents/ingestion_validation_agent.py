"""
Ingestion & Validation Agent using AutoGen Framework
Purpose: Load the CSV and ensure schema integrity.
Outputs: data_raw (dataframe), validation_report, normalized_types map
"""
import pandas as pd
import json
import logging
from typing import Tuple, Dict, Any
from autogen import ConversableAgent
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CRITICAL_FIELDS = [
    'profile__user_id', 'profile__name', 'profile__age', 'profile__dob', 'profile__marital_status',
    'employment__status', 'employment__employer', 'employment__salary_gross_annual',
    'accounts__account_id', 'accounts__type', 'accounts__institution', 'accounts__balance',
    'liabilities__liability_id', 'liabilities__type', 'liabilities__current_balance',
    'property__property_id', 'property__type', 'property__estimated_value',
    'insurance__policy_id', 'insurance__type', 'insurance__face_amount',
    'goals__goal_id', 'goals__name', 'goals__target_amount_future',
    'recurring_cashflows__|__name', 'recurring_cashflows__|__amount',
    'transactions__tx_id', 'transactions__amount'
]

class IngestionValidationAgent(ConversableAgent):
    def __init__(self, csv_path: str):
        super().__init__(
            name="IngestionValidationAgent",
            system_message=config.AGENT_CONFIGS["ingestion_validation"]["system_message"],
            llm_config=config.AGENT_CONFIGS["ingestion_validation"]["llm_config"],
            **config.SYSTEM_CONFIG
        )
        self.csv_path = csv_path
        self.data_raw = None
        self.validation_report = {}
        self.normalized_types = {}

    def load_and_validate(self) -> Tuple[pd.DataFrame, Dict, Dict]:
        """
        Load CSV file and perform comprehensive validation
        Returns: (data_raw, validation_report, normalized_types)
        """
        try:
            logger.info(f"Loading CSV file: {self.csv_path}")
            self.data_raw = pd.read_csv(self.csv_path)
            
            # Basic validation
            self._validate_schema()
            self._validate_data_types()
            self._validate_data_quality()
            self._generate_validation_summary()
            
            logger.info("CSV validation completed successfully")
            return self.data_raw, self.validation_report, self.normalized_types
            
        except Exception as e:
            logger.error(f"Error during CSV validation: {str(e)}")
            raise

    def _validate_schema(self):
        """Validate that all critical fields are present"""
        missing_fields = [f for f in CRITICAL_FIELDS if f not in self.data_raw.columns]
        self.validation_report['missing_fields'] = missing_fields
        self.validation_report['total_columns'] = len(self.data_raw.columns)
        self.validation_report['total_rows'] = len(self.data_raw)

    def _validate_data_types(self):
        """Coerce numeric fields and capture parse errors"""
        numeric_fields = [
            'profile__age', 'employment__salary_gross_annual', 'accounts__balance',
            'liabilities__current_balance', 'property__estimated_value', 'insurance__face_amount',
            'goals__target_amount_future', 'recurring_cashflows__|__amount', 'transactions__amount'
        ]
        
        parse_errors = {}
        for field in numeric_fields:
            if field in self.data_raw.columns:
                try:
                    self.data_raw[field] = pd.to_numeric(self.data_raw[field], errors='coerce')
                    # Check for NaN values after conversion
                    nan_count = self.data_raw[field].isna().sum()
                    if nan_count > 0:
                        parse_errors[field] = f"{nan_count} NaN values after conversion"
                except Exception as e:
                    parse_errors[field] = str(e)
        
        self.validation_report['parse_errors'] = parse_errors

    def _validate_data_quality(self):
        """Check for data quality issues"""
        quality_issues = {}
        
        # Check for empty rows
        empty_rows = self.data_raw.isnull().all(axis=1).sum()
        if empty_rows > 0:
            quality_issues['empty_rows'] = empty_rows
        
        # Check for duplicate rows
        duplicate_rows = self.data_raw.duplicated().sum()
        if duplicate_rows > 0:
            quality_issues['duplicate_rows'] = duplicate_rows
        
        # Check for extreme values in numeric fields
        numeric_columns = self.data_raw.select_dtypes(include=['number']).columns
        for col in numeric_columns:
            if col in self.data_raw.columns:
                q99 = self.data_raw[col].quantile(0.99)
                q01 = self.data_raw[col].quantile(0.01)
                if q99 > 0 and q01 < 0:
                    quality_issues[f'extreme_values_{col}'] = f"Q99: {q99:.2f}, Q01: {q01:.2f}"
        
        self.validation_report['quality_issues'] = quality_issues

    def _generate_validation_summary(self):
        """Generate comprehensive validation summary"""
        # Normalized types
        for col in self.data_raw.columns:
            self.normalized_types[col] = str(self.data_raw[col].dtype)
        
        # Validation status
        critical_issues = len(self.validation_report.get('missing_fields', []))
        parse_issues = len(self.validation_report.get('parse_errors', {}))
        quality_issues = len(self.validation_report.get('quality_issues', {}))
        
        if critical_issues == 0 and parse_issues == 0 and quality_issues == 0:
            self.validation_report['status'] = 'PASSED'
        elif critical_issues > 0:
            self.validation_report['status'] = 'CRITICAL_FAILURE'
        elif parse_issues > 0 or quality_issues > 0:
            self.validation_report['status'] = 'WARNINGS'
        else:
            self.validation_report['status'] = 'UNKNOWN'

    def get_validation_summary(self) -> str:
        """Return a human-readable validation summary"""
        status = self.validation_report.get('status', 'UNKNOWN')
        total_rows = self.validation_report.get('total_rows', 0)
        total_cols = self.validation_report.get('total_columns', 0)
        missing_fields = len(self.validation_report.get('missing_fields', []))
        parse_errors = len(self.validation_report.get('parse_errors', {}))
        quality_issues = len(self.validation_report.get('quality_issues', {}))
        
        summary = f"""
        CSV Validation Summary:
        Status: {status}
        Total Rows: {total_rows}
        Total Columns: {total_cols}
        Missing Critical Fields: {missing_fields}
        Parse Errors: {parse_errors}
        Quality Issues: {quality_issues}
        """
        return summary

if __name__ == "__main__":
    import sys
    csv_path = sys.argv[1] if len(sys.argv) > 1 else config.DATA_FILE
    
    agent = IngestionValidationAgent(csv_path)
    data_raw, validation_report, normalized_types = agent.load_and_validate()
    
    # Save outputs
    with open(f"{config.OUTPUT_DIR}/ingestion_validation_report.json", "w") as f:
        json.dump({
            "validation_report": validation_report,
            "normalized_types": normalized_types
        }, f, indent=2)
    
    print(agent.get_validation_summary())
    print(f"Validation report saved to {config.OUTPUT_DIR}/ingestion_validation_report.json")
