"""
Data Consolidation Script for Clinical Fraud Detection System

This script consolidates data from multiple CSV files into a single, unified dataset
ready for feature engineering and machine learning model training.

Process:
1. Load clinical_claims.csv (legitimate claims)
2. Load suspicious_claims.csv (fraudulent claims)
3. Merge both claims datasets
4. Join with providers.csv (provider information)
5. Join with patients.csv (patient information)
6. Output consolidated dataset

Author: Clinical Fraud Detection Team
Date: 2024-01-27
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataConsolidationPipeline:
    """
    Consolidates multiple data sources into a single unified dataset.
    """
    
    def __init__(self, data_dir):
        """
        Initialize the consolidation pipeline.
        
        Args:
            data_dir (str): Path to data directory containing CSV files
        """
        self.data_dir = Path(data_dir)
        self.claims_df = None
        self.providers_df = None
        self.patients_df = None
        self.consolidated_df = None
        
        logger.info(f"Initialized DataConsolidationPipeline with data directory: {self.data_dir}")
    
    def load_data(self):
        """
        Load all required CSV files.
        """
        logger.info("=" * 80)
        logger.info("STEP 1: LOADING DATA FILES")
        logger.info("=" * 80)
        
        try:
            # Load legitimate claims
            clinical_claims_path = self.data_dir / 'clinical_claims.csv'
            clinical_claims = pd.read_csv(clinical_claims_path)
            logger.info(f"✓ Loaded clinical_claims.csv: {len(clinical_claims)} rows")
            
            # Load fraudulent claims
            suspicious_claims_path = self.data_dir / 'suspicious_claims.csv'
            suspicious_claims = pd.read_csv(suspicious_claims_path)
            logger.info(f"✓ Loaded suspicious_claims.csv: {len(suspicious_claims)} rows")
            
            # Merge both claims datasets
            self.claims_df = pd.concat([clinical_claims, suspicious_claims], 
                                       ignore_index=True)
            logger.info(f"✓ Merged claims: {len(self.claims_df)} total claims")
            
            # Load providers
            providers_path = self.data_dir / 'providers.csv'
            self.providers_df = pd.read_csv(providers_path)
            logger.info(f"✓ Loaded providers.csv: {len(self.providers_df)} providers")
            
            # Load patients
            patients_path = self.data_dir / 'patients.csv'
            self.patients_df = pd.read_csv(patients_path)
            logger.info(f"✓ Loaded patients.csv: {len(self.patients_df)} patients")
            
        except FileNotFoundError as e:
            logger.error(f"❌ File not found: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            raise
    
    def convert_data_types(self):
        """
        Convert data types to appropriate formats.
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 2: CONVERTING DATA TYPES")
        logger.info("=" * 80)
        
        try:
            # Claims data type conversions
            self.claims_df['claim_date'] = pd.to_datetime(self.claims_df['claim_date'], errors='coerce')
            self.claims_df['service_date'] = pd.to_datetime(self.claims_df['service_date'], errors='coerce')
            self.claims_df['claim_amount'] = pd.to_numeric(self.claims_df['claim_amount'], errors='coerce')
            self.claims_df['approved_amount'] = pd.to_numeric(self.claims_df['approved_amount'], errors='coerce')
            self.claims_df['is_fraud'] = self.claims_df['is_fraud'].astype(int)
            
            # Provider data type conversions
            self.providers_df['license_active'] = self.providers_df['license_active'].astype(bool)
            self.providers_df['complaints_count'] = pd.to_numeric(self.providers_df['complaints_count'], errors='coerce')
            self.providers_df['avg_claim_amount'] = pd.to_numeric(self.providers_df['avg_claim_amount'], errors='coerce')
            
            # Patient data type conversions
            self.patients_df['age'] = pd.to_numeric(self.patients_df['age'], errors='coerce')
            self.patients_df['enrollment_date'] = pd.to_datetime(self.patients_df['enrollment_date'], errors='coerce')
            self.patients_df['num_visits_annual'] = pd.to_numeric(self.patients_df['num_visits_annual'], errors='coerce')
            self.patients_df['total_claims_annual'] = pd.to_numeric(self.patients_df['total_claims_annual'], errors='coerce')
            self.patients_df['avg_claim_amount'] = pd.to_numeric(self.patients_df['avg_claim_amount'], errors='coerce')
            self.patients_df['is_active'] = self.patients_df['is_active'].astype(bool)
            self.patients_df['risk_score'] = pd.to_numeric(self.patients_df['risk_score'], errors='coerce')
            
            logger.info("✓ Data types converted successfully")
            
        except Exception as e:
            logger.error(f"❌ Error converting data types: {e}")
            raise
    
    def consolidate_data(self):
        """
        Join all datasets into a single consolidated dataframe.
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 3: CONSOLIDATING DATA")
        logger.info("=" * 80)
        
        try:
            # Merge claims with providers
            logger.info("Joining claims with providers...")
            consolidated = self.claims_df.merge(
                self.providers_df,
                on='provider_id',
                how='left',
                suffixes=('_claim', '_provider')
            )
            logger.info(f"✓ Joined claims with providers: {len(consolidated)} rows")
            
            # Merge with patients
            logger.info("Joining with patient data...")
            consolidated = consolidated.merge(
                self.patients_df,
                on='patient_id',
                how='left',
                suffixes=('', '_patient')
            )
            logger.info(f"✓ Joined with patients: {len(consolidated)} rows")
            
            self.consolidated_df = consolidated
            
        except Exception as e:
            logger.error(f"❌ Error consolidating data: {e}")
            raise
    
    def data_quality_check(self):
        """
        Perform data quality checks.
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 4: DATA QUALITY CHECKS")
        logger.info("=" * 80)
        
        try:
            # Check for missing values
            missing_values = self.consolidated_df.isnull().sum()
            if missing_values.sum() > 0:
                logger.warning("⚠️  Missing values detected:")
                logger.warning(missing_values[missing_values > 0])
            else:
                logger.info("✓ No missing values detected")
            
            # Check fraud distribution
            fraud_counts = self.consolidated_df['is_fraud'].value_counts()
            logger.info(f"✓ Fraud distribution:")
            logger.info(f"  - Legitimate claims: {fraud_counts.get(0, 0)} ({fraud_counts.get(0, 0)/len(self.consolidated_df)*100:.1f}%)")
            logger.info(f"  - Fraudulent claims: {fraud_counts.get(1, 0)} ({fraud_counts.get(1, 0)/len(self.consolidated_df)*100:.1f}%)")
            
            # Check provider status distribution
            logger.info(f"✓ Provider status distribution:")
            provider_status = self.consolidated_df['provider_status'].value_counts()
            for status, count in provider_status.items():
                logger.info(f"  - {status}: {count}")
            
            # Check data shape
            logger.info(f"✓ Consolidated dataset shape: {self.consolidated_df.shape}")
            logger.info(f"  - Rows (claims): {self.consolidated_df.shape[0]}")
            logger.info(f"  - Columns (features): {self.consolidated_df.shape[1]}")
            
        except Exception as e:
            logger.error(f"❌ Error in data quality check: {e}")
            raise
    
    def save_consolidated_data(self, output_path):
        """
        Save consolidated dataset to CSV.
        
        Args:
            output_path (str): Path to save consolidated CSV file
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 5: SAVING CONSOLIDATED DATA")
        logger.info("=" * 80)
        
        try:
            output_path = Path(output_path)
            self.consolidated_df.to_csv(output_path, index=False)
            logger.info(f"✓ Consolidated data saved to: {output_path}")
            logger.info(f"  - File size: {output_path.stat().st_size / 1024:.2f} KB")
            
        except Exception as e:
            logger.error(f"❌ Error saving consolidated data: {e}")
            raise
    
    def generate_summary_report(self):
        """
        Generate a summary report of the consolidated data.
        """
        logger.info("\n" + "=" * 80)
        logger.info("STEP 6: SUMMARY REPORT")
        logger.info("=" * 80)
        
        logger.info("\n📊 DATASET OVERVIEW")
        logger.info(f"Total Claims: {len(self.consolidated_df)}")
        logger.info(f"Total Columns: {len(self.consolidated_df.columns)}")
        logger.info(f"Date Range: {self.consolidated_df['claim_date'].min()} to {self.consolidated_df['claim_date'].max()}")
        
        logger.info("\n💰 FINANCIAL SUMMARY")
        logger.info(f"Total Claimed Amount: ${self.consolidated_df['claim_amount'].sum():,.2f}")
        logger.info(f"Total Approved Amount: ${self.consolidated_df['approved_amount'].sum():,.2f}")
        logger.info(f"Total Fraud Amount: ${self.consolidated_df[self.consolidated_df['is_fraud']==1]['claim_amount'].sum():,.2f}")
        logger.info(f"Average Claim Amount: ${self.consolidated_df['claim_amount'].mean():,.2f}")
        logger.info(f"Median Claim Amount: ${self.consolidated_df['claim_amount'].median():,.2f}")
        
        logger.info("\n👥 PROVIDER SUMMARY")
        logger.info(f"Total Unique Providers: {self.consolidated_df['provider_id'].nunique()}")
        logger.info(f"Active Providers: {(self.consolidated_df['provider_status']=='active').sum()}")
        logger.info(f"Suspended Providers: {(self.consolidated_df['provider_status']=='suspended').sum()}")
        logger.info(f"Revoked Providers: {(self.consolidated_df['provider_status']=='revoked').sum()}")
        
        logger.info("\n👨‍⚕️ PATIENT SUMMARY")
        logger.info(f"Total Unique Patients: {self.consolidated_df['patient_id'].nunique()}")
        logger.info(f"Average Patient Age: {self.consolidated_df['age'].mean():.1f} years")
        logger.info(f"Age Range: {self.consolidated_df['age'].min()}-{self.consolidated_df['age'].max()} years")
        
        logger.info("\n⚠️ FRAUD INDICATORS")
        logger.info(f"Legitimate Claims: {(self.consolidated_df['is_fraud']==0).sum()}")
        logger.info(f"Fraudulent Claims: {(self.consolidated_df['is_fraud']==1).sum()}")
        logger.info(f"Fraud Rate: {(self.consolidated_df['is_fraud']==1).sum()/len(self.consolidated_df)*100:.2f}%")
        
        # Fraud characteristics
        fraud_data = self.consolidated_df[self.consolidated_df['is_fraud']==1]
        logger.info(f"\nFraud Characteristics:")
        logger.info(f"  - Avg fraud claim amount: ${fraud_data['claim_amount'].mean():,.2f}")
        logger.info(f"  - Avg legitimate claim amount: ${self.consolidated_df[self.consolidated_df['is_fraud']==0]['claim_amount'].mean():,.2f}")
        logger.info(f"  - Suspended providers in fraud: {(fraud_data['provider_status']=='suspended').sum()} claims")
        logger.info(f"  - Revoked providers in fraud: {(fraud_data['provider_status']=='revoked').sum()} claims")
        
        logger.info("\n" + "=" * 80)
        logger.info("✅ DATA CONSOLIDATION COMPLETE")
        logger.info("=" * 80)
    
    def run_pipeline(self, output_path):
        """
        Execute the complete consolidation pipeline.
        
        Args:
            output_path (str): Path to save consolidated dataset
        """
        logger.info("\n" + "🔄 STARTING DATA CONSOLIDATION PIPELINE 🔄".center(80))
        logger.info("=" * 80)
        
        try:
            self.load_data()
            self.convert_data_types()
            self.consolidate_data()
            self.data_quality_check()
            self.save_consolidated_data(output_path)
            self.generate_summary_report()
            
            return self.consolidated_df
            
        except Exception as e:
            logger.error(f"\n❌ PIPELINE FAILED: {e}")
            raise


def main():
    """
    Main execution function.
    """
    # Define paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / 'data'
    output_file = data_dir / 'consolidated_claims.csv'
    
    # Run pipeline
    pipeline = DataConsolidationPipeline(data_dir)
    consolidated_df = pipeline.run_pipeline(output_file)
    
    # Display first few rows
    logger.info("\n" + "=" * 80)
    logger.info("SAMPLE OF CONSOLIDATED DATA (First 5 rows)")
    logger.info("=" * 80)
    
    # Select important columns to display
    display_cols = [
        'claim_id', 'patient_id', 'provider_id', 'claim_amount', 
        'approved_amount', 'days_to_claim', 'provider_status', 
        'patient_age', 'is_fraud'
    ]
    
    logger.info("\n" + consolidated_df[display_cols].head().to_string())
    
    logger.info("\n" + "=" * 80)
    logger.info("COLUMN INFORMATION")
    logger.info("=" * 80)
    logger.info(f"\nTotal columns: {len(consolidated_df.columns)}")
    logger.info("\nAll columns:")
    for i, col in enumerate(consolidated_df.columns, 1):
        dtype = consolidated_df[col].dtype
        non_null = consolidated_df[col].notna().sum()
        logger.info(f"{i:2d}. {col:30s} ({str(dtype):15s}) - {non_null} non-null")


if __name__ == "__main__":
    main()
