"""
Model Training & Evaluation Script for Clinical Fraud Detection

This script trains both Random Forest and XGBoost models, evaluates them,
and saves all results to Excel for historical tracking and comparison.

Output:
- Console: Real-time training logs
- Excel: model_comparison_results.xlsx with all metrics, parameters, and feature importance

Author: Clinical Fraud Detection Team
Date: 2026-01-29
"""

import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
import json
import joblib
import pickle
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, confusion_matrix, classification_report, roc_curve
)
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ModelTrainingPipeline:
    """
    Trains and evaluates multiple ML models for fraud detection.
    Saves results to Excel for historical tracking.
    """
    
    def __init__(self, features_path, output_dir):
        """
        Initialize the model training pipeline.
        
        Args:
            features_path (str): Path to features_for_ml.csv
            output_dir (str): Directory to save model artifacts
        """
        self.features_path = Path(features_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.df = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
        self.models = {}
        self.results = []
        self.feature_importance = {}
        
        logger.info(f"Initialized ModelTrainingPipeline")
    
    def load_features(self):
        """Load feature-engineered dataset."""
        logger.info("=" * 80)
        logger.info("STEP 1: LOADING FEATURES")
        logger.info("=" * 80)
        
        try:
            self.df = pd.read_csv(self.features_path)
            logger.info(f"✓ Loaded features: {len(self.df)} rows, {len(self.df.columns)} columns")
            
            # Check for missing values
            missing = self.df.isnull().sum().sum()
            logger.info(f"✓ Missing values: {missing}")
            
            # Drop rows with missing target
            self.df = self.df.dropna(subset=['is_fraud'])
            logger.info(f"✓ Final dataset: {len(self.df)} rows")
            
        except Exception as e:
            logger.error(f"❌ Error loading features: {e}")
            raise
    
    def prepare_data(self):
        """Prepare data for model training."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 2: PREPARING DATA")
        logger.info("=" * 80)
        
        try:
            # Separate features and target
            X = self.df.drop('is_fraud', axis=1)
            y = self.df['is_fraud']
            
            logger.info(f"✓ Features shape: {X.shape}")
            logger.info(f"✓ Target shape: {y.shape}")
            
            # Check class distribution
            class_dist = y.value_counts()
            logger.info(f"\n📊 Class Distribution:")
            logger.info(f"  - Legitimate (0): {class_dist.get(0, 0)} ({class_dist.get(0, 0)/len(y)*100:.1f}%)")
            logger.info(f"  - Fraudulent (1): {class_dist.get(1, 0)} ({class_dist.get(1, 0)/len(y)*100:.1f}%)")
            
            # Train-test split (70-30 with stratification)
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=0.30, random_state=42, stratify=y
            )
            
            logger.info(f"\n✓ Train set: {len(self.X_train)} rows")
            logger.info(f"✓ Test set: {len(self.X_test)} rows")
            
            # Fill any remaining NaN with 0
            self.X_train = self.X_train.fillna(0)
            self.X_test = self.X_test.fillna(0)
            
            logger.info("✓ Data prepared successfully")
            
        except Exception as e:
            logger.error(f"❌ Error preparing data: {e}")
            raise
    
    def train_random_forest(self):
        """Train Random Forest model."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 3: TRAINING RANDOM FOREST")
        logger.info("=" * 80)
        
        try:
            # Hyperparameters
            params = {
                'n_estimators': 100,
                'max_depth': 15,
                'min_samples_split': 5,
                'min_samples_leaf': 2,
                'random_state': 42,
                'n_jobs': -1,
                'class_weight': 'balanced'  # Handle class imbalance
            }
            
            logger.info(f"\n🔧 Hyperparameters:")
            for key, value in params.items():
                logger.info(f"  - {key}: {value}")
            
            # Train model
            logger.info(f"\n🚀 Training Random Forest...")
            import time
            start_time = time.time()
            
            rf_model = RandomForestClassifier(**params)
            rf_model.fit(self.X_train, self.y_train)
            
            training_time = time.time() - start_time
            logger.info(f"✓ Training completed in {training_time:.2f} seconds")
            
            # Store model
            self.models['Random Forest'] = rf_model
            
            # Store feature importance
            feature_importance = pd.DataFrame({
                'feature': self.X_train.columns,
                'importance': rf_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            self.feature_importance['Random Forest'] = feature_importance
            
            logger.info(f"\n📊 Top 10 Important Features (Random Forest):")
            for idx, row in feature_importance.head(10).iterrows():
                logger.info(f"  {row['feature']}: {row['importance']:.4f}")
            
            return rf_model, params, training_time
            
        except Exception as e:
            logger.error(f"❌ Error training Random Forest: {e}")
            raise
    
    def train_xgboost(self):
        """Train XGBoost model."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 4: TRAINING XGBOOST")
        logger.info("=" * 80)
        
        try:
            # Hyperparameters
            params = {
                'n_estimators': 100,
                'max_depth': 6,
                'learning_rate': 0.1,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'random_state': 42,
                'scale_pos_weight': (len(self.y_train) - self.y_train.sum()) / self.y_train.sum(),
                'eval_metric': 'logloss'
            }
            
            logger.info(f"\n🔧 Hyperparameters:")
            for key, value in params.items():
                if key != 'eval_metric':
                    logger.info(f"  - {key}: {value}")
            
            # Train model
            logger.info(f"\n🚀 Training XGBoost...")
            import time
            start_time = time.time()
            
            xgb_model = XGBClassifier(**params)
            xgb_model.fit(self.X_train, self.y_train, verbose=False)
            
            training_time = time.time() - start_time
            logger.info(f"✓ Training completed in {training_time:.2f} seconds")
            
            # Store model
            self.models['XGBoost'] = xgb_model
            
            # Store feature importance
            feature_importance = pd.DataFrame({
                'feature': self.X_train.columns,
                'importance': xgb_model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            self.feature_importance['XGBoost'] = feature_importance
            
            logger.info(f"\n📊 Top 10 Important Features (XGBoost):")
            for idx, row in feature_importance.head(10).iterrows():
                logger.info(f"  {row['feature']}: {row['importance']:.4f}")
            
            return xgb_model, params, training_time
            
        except Exception as e:
            logger.error(f"❌ Error training XGBoost: {e}")
            raise
    
    def evaluate_model(self, model, model_name):
        """
        Evaluate model on test set.
        
        Args:
            model: Trained model
            model_name: Name of model
            
        Returns:
            Dictionary with evaluation metrics
        """
        try:
            # Predictions
            y_pred = model.predict(self.X_test)
            y_pred_proba = model.predict_proba(self.X_test)[:, 1]
            
            # Metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            precision = precision_score(self.y_test, y_pred, zero_division=0)
            recall = recall_score(self.y_test, y_pred, zero_division=0)
            f1 = f1_score(self.y_test, y_pred, zero_division=0)
            auc_roc = roc_auc_score(self.y_test, y_pred_proba)
            
            # Confusion matrix
            tn, fp, fn, tp = confusion_matrix(self.y_test, y_pred).ravel()
            specificity = tn / (tn + fp)
            
            metrics = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'auc_roc': auc_roc,
                'specificity': specificity,
                'true_positives': int(tp),
                'true_negatives': int(tn),
                'false_positives': int(fp),
                'false_negatives': int(fn)
            }
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ Error evaluating {model_name}: {e}")
            raise
    
    def evaluate_all_models(self, rf_model, rf_params, rf_time, xgb_model, xgb_params, xgb_time):
        """Evaluate all models and log results."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 5: MODEL EVALUATION")
        logger.info("=" * 80)
        
        try:
            # Evaluate Random Forest
            logger.info("\n📊 RANDOM FOREST RESULTS:")
            rf_metrics = self.evaluate_model(rf_model, 'Random Forest')
            
            logger.info(f"  - Accuracy: {rf_metrics['accuracy']:.4f}")
            logger.info(f"  - Precision: {rf_metrics['precision']:.4f}")
            logger.info(f"  - Recall: {rf_metrics['recall']:.4f}")
            logger.info(f"  - F1-Score: {rf_metrics['f1_score']:.4f}")
            logger.info(f"  - AUC-ROC: {rf_metrics['auc_roc']:.4f}")
            logger.info(f"  - Specificity: {rf_metrics['specificity']:.4f}")
            logger.info(f"  - TP: {rf_metrics['true_positives']}, TN: {rf_metrics['true_negatives']}")
            logger.info(f"  - FP: {rf_metrics['false_positives']}, FN: {rf_metrics['false_negatives']}")
            
            # Store Random Forest results
            rf_result = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'model_name': 'Random Forest',
                'n_estimators': rf_params['n_estimators'],
                'max_depth': rf_params['max_depth'],
                'min_samples_split': rf_params['min_samples_split'],
                'min_samples_leaf': rf_params['min_samples_leaf'],
                'class_weight': rf_params['class_weight'],
                'training_time_seconds': round(rf_time, 2),
                'accuracy': round(rf_metrics['accuracy'], 4),
                'precision': round(rf_metrics['precision'], 4),
                'recall': round(rf_metrics['recall'], 4),
                'f1_score': round(rf_metrics['f1_score'], 4),
                'auc_roc': round(rf_metrics['auc_roc'], 4),
                'specificity': round(rf_metrics['specificity'], 4),
                'true_positives': rf_metrics['true_positives'],
                'true_negatives': rf_metrics['true_negatives'],
                'false_positives': rf_metrics['false_positives'],
                'false_negatives': rf_metrics['false_negatives'],
                'train_size': len(self.X_train),
                'test_size': len(self.X_test)
            }
            self.results.append(rf_result)
            
            # Evaluate XGBoost
            logger.info("\n📊 XGBOOST RESULTS:")
            xgb_metrics = self.evaluate_model(xgb_model, 'XGBoost')
            
            logger.info(f"  - Accuracy: {xgb_metrics['accuracy']:.4f}")
            logger.info(f"  - Precision: {xgb_metrics['precision']:.4f}")
            logger.info(f"  - Recall: {xgb_metrics['recall']:.4f}")
            logger.info(f"  - F1-Score: {xgb_metrics['f1_score']:.4f}")
            logger.info(f"  - AUC-ROC: {xgb_metrics['auc_roc']:.4f}")
            logger.info(f"  - Specificity: {xgb_metrics['specificity']:.4f}")
            logger.info(f"  - TP: {xgb_metrics['true_positives']}, TN: {xgb_metrics['true_negatives']}")
            logger.info(f"  - FP: {xgb_metrics['false_positives']}, FN: {xgb_metrics['false_negatives']}")
            
            # Store XGBoost results
            xgb_result = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'model_name': 'XGBoost',
                'n_estimators': xgb_params['n_estimators'],
                'max_depth': xgb_params['max_depth'],
                'learning_rate': xgb_params['learning_rate'],
                'subsample': xgb_params['subsample'],
                'colsample_bytree': xgb_params['colsample_bytree'],
                'scale_pos_weight': round(xgb_params['scale_pos_weight'], 2),
                'training_time_seconds': round(xgb_time, 2),
                'accuracy': round(xgb_metrics['accuracy'], 4),
                'precision': round(xgb_metrics['precision'], 4),
                'recall': round(xgb_metrics['recall'], 4),
                'f1_score': round(xgb_metrics['f1_score'], 4),
                'auc_roc': round(xgb_metrics['auc_roc'], 4),
                'specificity': round(xgb_metrics['specificity'], 4),
                'true_positives': xgb_metrics['true_positives'],
                'true_negatives': xgb_metrics['true_negatives'],
                'false_positives': xgb_metrics['false_positives'],
                'false_negatives': xgb_metrics['false_negatives'],
                'train_size': len(self.X_train),
                'test_size': len(self.X_test)
            }
            self.results.append(xgb_result)
            
            # Comparison
            logger.info("\n" + "=" * 80)
            logger.info("🏆 MODEL COMPARISON")
            logger.info("=" * 80)
            
            winner_accuracy = 'XGBoost' if xgb_metrics['accuracy'] > rf_metrics['accuracy'] else 'Random Forest'
            winner_f1 = 'XGBoost' if xgb_metrics['f1_score'] > rf_metrics['f1_score'] else 'Random Forest'
            winner_recall = 'XGBoost' if xgb_metrics['recall'] > rf_metrics['recall'] else 'Random Forest'
            
            logger.info(f"\n🥇 Best Accuracy: {winner_accuracy} ({max(xgb_metrics['accuracy'], rf_metrics['accuracy']):.4f})")
            logger.info(f"🥇 Best F1-Score: {winner_f1} ({max(xgb_metrics['f1_score'], rf_metrics['f1_score']):.4f})")
            logger.info(f"🥇 Best Recall: {winner_recall} ({max(xgb_metrics['recall'], rf_metrics['recall']):.4f})")
            
        except Exception as e:
            logger.error(f"❌ Error evaluating models: {e}")
            raise
    
    def save_to_excel(self):
        """Save results to Excel with historical tracking."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 6: SAVING RESULTS TO EXCEL")
        logger.info("=" * 80)
        
        try:
            excel_path = self.output_dir / 'model_comparison_results.xlsx'
            
            # Convert results to DataFrame
            results_df = pd.DataFrame(self.results)
            
            # Check if file exists to append
            if excel_path.exists():
                # Read existing data
                existing_df = pd.read_excel(excel_path, sheet_name='Model Results')
                # Append new results
                results_df = pd.concat([existing_df, results_df], ignore_index=True)
                logger.info("✓ Appended results to existing Excel file")
            
            # Create Excel writer
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                # Sheet 1: Model Results (all runs)
                results_df.to_excel(writer, sheet_name='Model Results', index=False)
                
                # Sheet 2: Latest Run Comparison
                latest_results = pd.DataFrame(self.results)
                latest_results.to_excel(writer, sheet_name='Latest Run', index=False)
                
                # Sheet 3: Random Forest Feature Importance
                if 'Random Forest' in self.feature_importance:
                    rf_importance = self.feature_importance['Random Forest'].head(20)
                    rf_importance.to_excel(writer, sheet_name='RF Feature Importance', index=False)
                
                # Sheet 4: XGBoost Feature Importance
                if 'XGBoost' in self.feature_importance:
                    xgb_importance = self.feature_importance['XGBoost'].head(20)
                    xgb_importance.to_excel(writer, sheet_name='XGB Feature Importance', index=False)
            
            logger.info(f"✓ Results saved to: {excel_path}")
            logger.info(f"✓ Sheets created:")
            logger.info(f"  - Model Results (historical tracking)")
            logger.info(f"  - Latest Run (current run)")
            logger.info(f"  - RF Feature Importance (top 20)")
            logger.info(f"  - XGB Feature Importance (top 20)")
            
        except Exception as e:
            logger.error(f"❌ Error saving to Excel: {e}")
            raise
    
    def save_models(self):
        """Save trained models for later use."""
        logger.info("\n" + "=" * 80)
        logger.info("STEP 7: SAVING MODELS")
        logger.info("=" * 80)
        
        try:
            for model_name, model in self.models.items():
                model_path = self.output_dir / f'{model_name.lower().replace(" ", "_")}_model.pkl'
                joblib.dump(model, model_path)
                logger.info(f"✓ Saved {model_name} model to: {model_path}")
            
        except Exception as e:
            logger.error(f"❌ Error saving models: {e}")
            raise
    
    def run_pipeline(self):
        """Execute complete model training pipeline."""
        logger.info("\n" + "🤖 STARTING MODEL TRAINING PIPELINE 🤖".center(80))
        logger.info("=" * 80)
        
        try:
            self.load_features()
            self.prepare_data()
            
            # Train models
            rf_model, rf_params, rf_time = self.train_random_forest()
            xgb_model, xgb_params, xgb_time = self.train_xgboost()
            
            # Evaluate models
            self.evaluate_all_models(rf_model, rf_params, rf_time, xgb_model, xgb_params, xgb_time)
            
            # Save results
            self.save_to_excel()
            self.save_models()
            
            logger.info("\n" + "=" * 80)
            logger.info("✅ MODEL TRAINING COMPLETE")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"\n❌ PIPELINE FAILED: {e}")
            raise


def main():
    """Main execution function."""
    # Define paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / 'data'
    features_file = data_dir / 'features_for_ml.csv'
    output_dir = data_dir / 'models'
    
    # Run pipeline
    pipeline = ModelTrainingPipeline(features_file, output_dir)
    pipeline.run_pipeline()
    
    logger.info("\n" + "=" * 80)
    logger.info("📊 CHECK EXCEL FILE FOR DETAILED RESULTS")
    logger.info(f"📁 Location: {output_dir / 'model_comparison_results.xlsx'}")
    logger.info("=" * 80)


if __name__ == '__main__':
    main()
