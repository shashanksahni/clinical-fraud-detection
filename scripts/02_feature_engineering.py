"""
Feature Engineering Script for Clinical Fraud Detection System

This script extracts fraud indicators and creates ML-ready features from consolidated claims data.

Features Created:
1. Temporal Features (days_to_claim, claim_latency, etc.)
2. Amount Features (claim deviation, approval ratio, etc.)
3. Provider Risk Features (complaints, status, specialty match, etc.)
4. Patient Risk Features (age, enrollment duration, claim frequency, etc.)
5. Diagnosis-Procedure Features (medical logic matching, etc.)
6. Behavioral Features (patterns, anomalies, etc.)

Author: Clinical Fraud Detection Team
Date: 2024-01-28
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FeatureEngineeringPipeline:
    """
    Extracts fraud indicators and creates ML-ready features.
    """
    
    def __init__(self, consolidated_data_path):
        """
        Initialize the feature engineering pipeline.
        
        Args:
            consolidated_data_path (str): Path to consolidated_claims.csv
        """
        self.data_path = Path(consolidated_data_path)
        self.df = None
        self.features_df = None
        
        logger.info(f"Initialized FeatureEngineeringPipeline")
    
    def load_consolidated_data(self):
        """Load the consolidated claims dataset."""
        logger.info("=" * 80)
        logger.info("STEP 1: LOADING CONSOLIDATED DATA")
        logger.info("=" * 80)
        
        try:
            self.df = pd.read_csv(self.data_path)
            logger.info(f"✓ Loaded consolidated data: {len(self.df)} rows, {len(self.df.columns)} columns")
            
            # Convert date columns
            self.df['claim_date'] = pd.to_datetime(self.df['claim_date'], errors='coerce')
            self.df['service_date'] = pd.to_datetime(self.df['service_date'], errors='coerce')
            self.df['enrollment_date'] = pd.to_datetime(self.df['enrollment_date'], errors='coerce')
            
            logger.info("✓ Date columns converted successfully")
            
        except Exception as e:
            logger.error(f"❌ Error loading data: {e}")
            raise
    
    def create_temporal_features(self):
        """Create time-based fraud indicators."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 2: CREATING TEMPORAL FEATURES")
        logger.info("=" * 80)
        
        try:
            # Days between service and claim (negative = fraud red flag!)
            self.df['days_to_claim'] = (self.df['claim_date'] - self.df['service_date']).dt.days
            logger.info("✓ days_to_claim: Service-to-claim lag")
            
            # Is claim backdated? (submitted before service)
            self.df['is_backdated'] = (self.df['days_to_claim'] < 0).astype(int)
            logger.info("✓ is_backdated: Claims before service")
            
            # Days between patient enrollment and claim
            self.df['days_since_enrollment'] = (self.df['claim_date'] - self.df['enrollment_date']).dt.days
            logger.info("✓ days_since_enrollment: Patient tenure")
            
            # Is claim submitted very quickly? (0 days = same day = suspicious)
            self.df['same_day_claim'] = (self.df['days_to_claim'] == 0).astype(int)
            logger.info("✓ same_day_claim: Same-day submissions")
            
            # Is claim submitted too late? (> 30 days = unusual)
            self.df['late_claim'] = (self.df['days_to_claim'] > 30).astype(int)
            logger.info("✓ late_claim: Delayed submissions")
            
            # Claim month (to detect seasonal patterns)
            self.df['claim_month'] = self.df['claim_date'].dt.month
            logger.info("✓ claim_month: Seasonality indicator")
            
            # Claim day of week (to detect weekend claims - unusual)
            self.df['claim_dow'] = self.df['claim_date'].dt.dayofweek
            logger.info("✓ claim_dow: Day of week pattern")
            
        except Exception as e:
            logger.error(f"❌ Error creating temporal features: {e}")
            raise
    
    def create_amount_features(self):
        """Create amount-based fraud indicators."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 3: CREATING AMOUNT FEATURES")
        logger.info("=" * 80)
        
        try:
            # Claim amount vs provider average
            self.df['provider_avg_claim'] = self.df.groupby('provider_id')['claim_amount'].transform('mean')
            self.df['amount_deviation_from_provider_avg'] = (
                (self.df['claim_amount'] - self.df['provider_avg_claim']) / 
                (self.df['provider_avg_claim'] + 1)  # +1 to avoid division by zero
            ).abs()
            logger.info("✓ amount_deviation_from_provider_avg: Unusual amounts for provider")
            
            # Claim amount vs patient average
            self.df['patient_avg_claim'] = self.df.groupby('patient_id')['claim_amount'].transform('mean')
            self.df['amount_deviation_from_patient_avg'] = (
                (self.df['claim_amount'] - self.df['patient_avg_claim']) / 
                (self.df['patient_avg_claim'] + 1)
            ).abs()
            logger.info("✓ amount_deviation_from_patient_avg: Unusual amounts for patient")
            
            # Approval ratio (approved vs claimed)
            self.df['approval_ratio'] = self.df['approved_amount'] / (self.df['claim_amount'] + 1)
            logger.info("✓ approval_ratio: Claim approval percentage")
            
            # Was claim partially/fully denied?
            self.df['claim_denied'] = (self.df['approved_amount'] < self.df['claim_amount']).astype(int)
            self.df['claim_fully_denied'] = (self.df['approved_amount'] == 0).astype(int)
            logger.info("✓ claim_denied/claim_fully_denied: Denial indicators")
            
            # Amount exceeds reasonable range (>3 standard deviations)
            self.df['provider_std_claim'] = self.df.groupby('provider_id')['claim_amount'].transform('std')
            self.df['amount_outlier'] = (
                (self.df['claim_amount'] - self.df['provider_avg_claim']).abs() > 
                (3 * self.df['provider_std_claim'])
            ).astype(int)
            logger.info("✓ amount_outlier: Statistical outliers")
            
            # Extremely high amount indicator
            self.df['extreme_amount'] = (self.df['claim_amount'] > self.df['claim_amount'].quantile(0.95)).astype(int)
            logger.info("✓ extreme_amount: Top 5% highest claims")
            
        except Exception as e:
            logger.error(f"❌ Error creating amount features: {e}")
            raise
    
    def create_provider_risk_features(self):
        """Create provider-based fraud indicators."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 4: CREATING PROVIDER RISK FEATURES")
        logger.info("=" * 80)
        
        try:
            # Provider status risk score
            status_risk = {
                'active': 0.1,
                'suspended': 0.7,
                'revoked': 1.0
            }
            self.df['provider_status_risk'] = self.df['provider_status'].map(status_risk).fillna(0.5)
            logger.info("✓ provider_status_risk: License status indicator")
            
            # Provider complaint history (normalized)
            max_complaints = self.df['complaints_count'].max()
            self.df['provider_complaint_ratio'] = self.df['complaints_count'] / (max_complaints + 1)
            logger.info("✓ provider_complaint_ratio: Complaint frequency")
            
            # Is provider high-complaint?
            self.df['provider_high_complaints'] = (self.df['complaints_count'] > self.df['complaints_count'].quantile(0.75)).astype(int)
            logger.info("✓ provider_high_complaints: Top 25% most complained")
            
            # License inactive = fraud risk
            self.df['provider_license_inactive'] = (~self.df['license_active']).astype(int)
            logger.info("✓ provider_license_inactive: No valid license")
            
            # Provider claim frequency (claims per month)
            self.df['provider_claim_frequency_risk'] = (
                self.df['claim_frequency_per_month'] > self.df['claim_frequency_per_month'].quantile(0.90)
            ).astype(int)
            logger.info("✓ provider_claim_frequency_risk: Unusually high submission rate")
            
            # Provider specialty match with procedure
            # (simplified - in production, would use medical code databases)
            self.df['specialty_procedure_match'] = 1.0  # Placeholder
            logger.info("✓ specialty_procedure_match: Specialty alignment")
            
        except Exception as e:
            logger.error(f"❌ Error creating provider risk features: {e}")
            raise
    
    def create_patient_risk_features(self):
        """Create patient-based fraud indicators."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 5: CREATING PATIENT RISK FEATURES")
        logger.info("=" * 80)
        
        try:
            # Patient age (elderly are higher risk)
            self.df['patient_elderly'] = (self.df['age'] >= 65).astype(int)
            logger.info("✓ patient_elderly: Age 65+ indicator")
            
            # Patient very young (unusual patterns)
            self.df['patient_very_young'] = (self.df['age'] < 18).astype(int)
            logger.info("✓ patient_very_young: Pediatric indicator")
            
            # Enrollment duration (newer patients = higher risk)
            self.df['patient_new'] = (self.df['days_since_enrollment'] < 90).astype(int)
            logger.info("✓ patient_new: <90 days enrollment")
            
            # Patient claim frequency (high frequency = anomaly)
            self.df['patient_high_claim_frequency'] = (
                self.df['num_visits_annual'] > self.df['num_visits_annual'].quantile(0.90)
            ).astype(int)
            logger.info("✓ patient_high_claim_frequency: >90th percentile visits")
            
            # Patient inactive (claims from inactive = fraud!)
            self.df['patient_inactive'] = (~self.df['is_active'].astype(bool)).astype(int)
            logger.info("✓ patient_inactive: Inactive patient claims")
            
            # Patient risk score from baseline
            self.df['patient_baseline_risk'] = self.df['risk_score']
            logger.info("✓ patient_baseline_risk: Historical risk score")
            
        except Exception as e:
            logger.error(f"❌ Error creating patient risk features: {e}")
            raise
    
    def create_diagnosis_procedure_features(self):
        """Create medical logic-based fraud indicators."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 6: CREATING DIAGNOSIS-PROCEDURE FEATURES")
        logger.info("=" * 80)
        
        try:
            # Diagnosis-procedure code relationship
            # (simplified - in production, would use medical code mappings)
            self.df['diagnosis_procedure_match_score'] = 1.0  # Placeholder
            logger.info("✓ diagnosis_procedure_match_score: Medical logic match")
            
            # Multiple procedures in one claim
            self.df['multiple_procedures'] = (self.df['num_procedures'] > 1).astype(int)
            logger.info("✓ multiple_procedures: Bundled procedures")
            
            # Excessive procedures (>3 in one claim)
            self.df['excessive_procedures'] = (self.df['num_procedures'] > 3).astype(int)
            logger.info("✓ excessive_procedures: >3 procedures per claim")
            
        except Exception as e:
            logger.error(f"❌ Error creating diagnosis-procedure features: {e}")
            raise
    
    def create_behavioral_features(self):
        """Create behavioral pattern features."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 7: CREATING BEHAVIORAL FEATURES")
        logger.info("=" * 80)
        
        try:
            # Claims per provider per month (fraud rings submit many claims)
            self.df['provider_claims_per_month'] = self.df.groupby('provider_id')['provider_id'].transform('size') / 3  # 3-month window
            logger.info("✓ provider_claims_per_month: Submission volume")
            
            # Claims per patient per month
            self.df['patient_claims_per_month'] = self.df.groupby('patient_id')['patient_id'].transform('size') / 3
            logger.info("✓ patient_claims_per_month: Patient submission volume")
            
            # Claim concentration on specific procedures
            procedure_count = self.df.groupby(['provider_id', 'procedure_code']).size()
            provider_count = self.df.groupby('provider_id').size()
            self.df['provider_procedure_concentration'] = self.df.apply(
                lambda row: procedure_count.get((row['provider_id'], row['procedure_code']), 0) / provider_count.get(row['provider_id'], 1),
                axis=1
            )
            logger.info("✓ provider_procedure_concentration: Procedure specialization")
            
        except Exception as e:
            logger.error(f"❌ Error creating behavioral features: {e}")
            raise
    
    def create_composite_fraud_score(self):
        """Create composite fraud risk score."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 8: CREATING COMPOSITE FRAUD SCORE")
        logger.info("=" * 80)
        
        try:
            fraud_score_components = []
            
            # Red flag: Backdated claim
            fraud_score_components.append(self.df['is_backdated'] * 25)
            
            # Red flag: Claim fully denied
            fraud_score_components.append(self.df['claim_fully_denied'] * 20)
            
            # Red flag: Provider suspended/revoked
            fraud_score_components.append(self.df['provider_status_risk'] * 20)
            
            # Red flag: Unusual amount
            fraud_score_components.append(self.df['amount_deviation_from_provider_avg'] * 15)
            
            # Red flag: Inactive patient
            fraud_score_components.append(self.df['patient_inactive'] * 15)
            
            # Red flag: Patient very young with high claims
            fraud_score_components.append(self.df['patient_very_young'] * 10)
            
            # Red flag: Multiple procedures
            fraud_score_components.append(self.df['excessive_procedures'] * 10)
            
            # Sum all components
            self.df['fraud_risk_score'] = sum(fraud_score_components)
            
            # Normalize to 0-100
            max_score = self.df['fraud_risk_score'].max()
            self.df['fraud_risk_score_normalized'] = (self.df['fraud_risk_score'] / (max_score + 1)) * 100
            
            logger.info("✓ fraud_risk_score: Composite fraud indicator")
            logger.info("✓ fraud_risk_score_normalized: Normalized 0-100 scale")
            
        except Exception as e:
            logger.error(f"❌ Error creating composite fraud score: {e}")
            raise
    
    def select_features_for_ml(self):
        """Select important features for ML model."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 9: SELECTING ML FEATURES")
        logger.info("=" * 80)
        
        try:
            # Select key features for ML model
            feature_columns = [
                # Target variable
                'is_fraud',
                
                # Temporal features
                'days_to_claim',
                'is_backdated',
                'days_since_enrollment',
                'same_day_claim',
                'late_claim',
                'claim_month',
                
                # Amount features
                'claim_amount',
                'approved_amount',
                'amount_deviation_from_provider_avg',
                'amount_deviation_from_patient_avg',
                'approval_ratio',
                'claim_denied',
                'claim_fully_denied',
                'amount_outlier',
                'extreme_amount',
                
                # Provider risk features
                'provider_status_risk',
                'provider_complaint_ratio',
                'provider_high_complaints',
                'provider_license_inactive',
                'provider_claim_frequency_risk',
                
                # Patient risk features
                'patient_elderly',
                'patient_very_young',
                'patient_new',
                'patient_high_claim_frequency',
                'patient_inactive',
                'patient_baseline_risk',
                
                # Behavioral features
                'num_procedures',
                'multiple_procedures',
                'excessive_procedures',
                
                # Composite score
                'fraud_risk_score_normalized',
            ]
            
            # Create features dataframe
            self.features_df = self.df[feature_columns].copy()
            
            logger.info(f"✓ Selected {len(feature_columns)} features for ML")
            logger.info(f"  - Target variable: is_fraud")
            logger.info(f"  - Temporal features: 6")
            logger.info(f"  - Amount features: 9")
            logger.info(f"  - Provider features: 5")
            logger.info(f"  - Patient features: 6")
            logger.info(f"  - Behavioral features: 3")
            logger.info(f"  - Composite score: 1")
            
        except Exception as e:
            logger.error(f"❌ Error selecting features: {e}")
            raise
    
    def generate_feature_statistics(self):
        """Generate statistics about created features."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 10: FEATURE STATISTICS")
        logger.info("=" * 80)
        
        try:
            # Fraud distribution
            fraud_counts = self.df['is_fraud'].value_counts()
            logger.info("\n📊 Fraud Distribution:")
            logger.info(f"  - Legitimate claims: {fraud_counts.get(0, 0)} ({fraud_counts.get(0, 0)/len(self.df)*100:.1f}%)")
            logger.info(f"  - Fraudulent claims: {fraud_counts.get(1, 0)} ({fraud_counts.get(1, 0)/len(self.df)*100:.1f}%)")
            
            # Red flag statistics
            logger.info("\n🚨 Red Flag Indicators:")
            logger.info(f"  - Backdated claims: {self.df['is_backdated'].sum()} ({self.df['is_backdated'].mean()*100:.1f}%)")
            logger.info(f"  - Claims fully denied: {self.df['claim_fully_denied'].sum()} ({self.df['claim_fully_denied'].mean()*100:.1f}%)")
            logger.info(f"  - Inactive patient claims: {self.df['patient_inactive'].sum()} ({self.df['patient_inactive'].mean()*100:.1f}%)")
            logger.info(f"  - Suspended providers: {self.df['provider_license_inactive'].sum()} ({self.df['provider_license_inactive'].mean()*100:.1f}%)")
            
            # Feature correlation with fraud
            logger.info("\n📈 Feature Correlation with Fraud:")
            correlations = self.features_df.corr()['is_fraud'].sort_values(ascending=False)
            for feature, corr in correlations.head(10).items():
                if feature != 'is_fraud':
                    logger.info(f"  - {feature}: {corr:.3f}")
            
        except Exception as e:
            logger.error(f"❌ Error generating statistics: {e}")
            raise
    
    def save_features(self, output_path):
        """Save feature-engineered dataset."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 11: SAVING FEATURES")
        logger.info("=" * 80)
        
        try:
            output_path = Path(output_path)
            self.features_df.to_csv(output_path, index=False)
            
            logger.info(f"✓ Features saved to: {output_path}")
            logger.info(f"  - Rows: {len(self.features_df)}")
            logger.info(f"  - Columns: {len(self.features_df.columns)}")
            logger.info(f"  - File size: {output_path.stat().st_size / 1024:.2f} KB")
            
        except Exception as e:
            logger.error(f"❌ Error saving features: {e}")
            raise
    
    def run_pipeline(self, output_path):
        """Execute complete feature engineering pipeline."""
        logger.info("\n" + "🔧 STARTING FEATURE ENGINEERING PIPELINE 🔧".center(80))
        logger.info("=" * 80)
        
        try:
            self.load_consolidated_data()
            self.create_temporal_features()
            self.create_amount_features()
            self.create_provider_risk_features()
            self.create_patient_risk_features()
            self.create_diagnosis_procedure_features()
            self.create_behavioral_features()
            self.create_composite_fraud_score()
            self.select_features_for_ml()
            self.generate_feature_statistics()
            self.save_features(output_path)
            
            logger.info("\n" + "=" * 80)
            logger.info("✅ FEATURE ENGINEERING COMPLETE")
            logger.info("=" * 80)
            
            return self.features_df
            
        except Exception as e:
            logger.error(f"\n❌ PIPELINE FAILED: {e}")
            raise


def main():
    """Main execution function."""
    # Define paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / 'data'
    consolidated_file = data_dir / 'consolidated_claims.csv'
    output_file = data_dir / 'features_for_ml.csv'
    
    # Run pipeline
    pipeline = FeatureEngineeringPipeline(consolidated_file)
    features_df = pipeline.run_pipeline(output_file)
    
    # Display sample features
    logger.info("\n" + "=" * 80)
    logger.info("SAMPLE OF FEATURE-ENGINEERED DATA (First 5 rows)")
    logger.info("=" * 80)
    
    display_cols = [
        'is_fraud', 'days_to_claim', 'is_backdated', 'claim_amount',
        'amount_deviation_from_provider_avg', 'provider_status_risk',
        'patient_inactive', 'fraud_risk_score_normalized'
    ]
    
    logger.info("\n" + features_df[display_cols].head().to_string())
    
    logger.info("\n" + "=" * 80)
    logger.info("✅ READY FOR MODEL TRAINING")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
