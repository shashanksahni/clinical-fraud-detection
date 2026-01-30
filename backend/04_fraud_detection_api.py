"""
FastAPI Server for Clinical Fraud Detection Model

This API serves predictions from the trained Random Forest model.
Endpoints:
- POST /predict - Single claim prediction
- POST /predict/batch - Batch predictions for multiple claims
- GET /health - Health check
- GET /model/info - Model information

Run: uvicorn 04_fraud_detection_api:app --reload --host 0.0.0.0 --port 8000

Author: Clinical Fraud Detection Team
Date: 2026-01-29
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
import logging
from datetime import datetime
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Clinical Fraud Detection API",
    description="ML-powered fraud detection for clinical claims",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
MODEL = None
MODEL_INFO = {}
FEATURE_NAMES = []

# ============================================================================
# Pydantic Models for Request/Response
# ============================================================================

class ClaimInput(BaseModel):
    """Single claim input for prediction."""
    
    # Temporal features
    days_to_claim: float = Field(..., description="Days between service and claim")
    is_backdated: int = Field(..., description="Claim before service (0/1)")
    days_since_enrollment: float = Field(..., description="Days since patient enrollment")
    same_day_claim: int = Field(..., description="Service and claim same day (0/1)")
    late_claim: int = Field(..., description="Claim >30 days late (0/1)")
    claim_month: int = Field(..., description="Month of claim (1-12)")
    
    # Amount features
    claim_amount: float = Field(..., description="Original claim amount ($)")
    approved_amount: float = Field(..., description="Approved amount ($)")
    amount_deviation_from_provider_avg: float = Field(..., description="Deviation from provider average")
    amount_deviation_from_patient_avg: float = Field(..., description="Deviation from patient average")
    approval_ratio: float = Field(..., description="Approved / Claimed ratio")
    claim_denied: int = Field(..., description="Partial/full denial (0/1)")
    claim_fully_denied: int = Field(..., description="100% denial (0/1)")
    amount_outlier: int = Field(..., description=">3 std dev from average (0/1)")
    extreme_amount: int = Field(..., description="Top 5% highest claims (0/1)")
    
    # Provider risk features
    provider_status_risk: float = Field(..., description="Provider license status risk (0-1)")
    provider_complaint_ratio: float = Field(..., description="Provider complaint ratio (0-1)")
    provider_high_complaints: int = Field(..., description="Top 25% complained (0/1)")
    provider_license_inactive: int = Field(..., description="No valid license (0/1)")
    provider_claim_frequency_risk: int = Field(..., description=">90th percentile claims (0/1)")
    
    # Patient risk features
    patient_elderly: int = Field(..., description="Age 65+ (0/1)")
    patient_very_young: int = Field(..., description="Age <18 (0/1)")
    patient_new: int = Field(..., description="<90 days enrollment (0/1)")
    patient_high_claim_frequency: int = Field(..., description=">90th percentile visits (0/1)")
    patient_inactive: int = Field(..., description="Inactive patient (0/1)")
    patient_baseline_risk: float = Field(..., description="Historical risk score")
    
    # Behavioral features
    num_procedures: int = Field(..., description="Number of procedures")
    multiple_procedures: int = Field(..., description=">1 procedure (0/1)")
    excessive_procedures: int = Field(..., description=">3 procedures (0/1)")
    
    # Composite score
    fraud_risk_score_normalized: float = Field(..., description="Normalized fraud score (0-100)")


class PredictionResponse(BaseModel):
    """API response for prediction."""
    claim_id: Optional[str] = None
    fraud_probability: float = Field(..., description="Probability of fraud (0-1)")
    fraud_prediction: int = Field(..., description="Binary prediction (0=Legitimate, 1=Fraud)")
    risk_level: str = Field(..., description="Risk level (LOW, MEDIUM, HIGH, CRITICAL)")
    confidence: float = Field(..., description="Model confidence in prediction (0-1)")
    timestamp: str = Field(..., description="Prediction timestamp")
    explanation: str = Field(..., description="Plain English explanation")


class BatchPredictionRequest(BaseModel):
    """Request for batch predictions."""
    claims: List[ClaimInput]
    threshold: float = Field(0.5, description="Fraud probability threshold (0-1)")


class BatchPredictionResponse(BaseModel):
    """Response for batch predictions."""
    total_claims: int
    fraud_count: int
    legitimate_count: int
    avg_fraud_probability: float
    predictions: List[PredictionResponse]
    timestamp: str


class ModelInfo(BaseModel):
    """Model information."""
    model_name: str
    model_type: str
    training_date: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    auc_roc: float
    num_features: int
    feature_names: List[str]
    top_10_features: Dict[str, float]


# ============================================================================
# Utility Functions
# ============================================================================

def load_model():
    """Load trained Random Forest model."""
    global MODEL, MODEL_INFO, FEATURE_NAMES
    
    try:
        project_root = Path(__file__).parent.parent
        model_path = project_root / 'data' / 'models' / 'random_forest_model.pkl'
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        MODEL = joblib.load(model_path)
        
        # Set feature names (same order as training)
        FEATURE_NAMES = [
            'days_to_claim', 'is_backdated', 'days_since_enrollment', 'same_day_claim',
            'late_claim', 'claim_month', 'claim_amount', 'approved_amount',
            'amount_deviation_from_provider_avg', 'amount_deviation_from_patient_avg',
            'approval_ratio', 'claim_denied', 'claim_fully_denied', 'amount_outlier',
            'extreme_amount', 'provider_status_risk', 'provider_complaint_ratio',
            'provider_high_complaints', 'provider_license_inactive', 'provider_claim_frequency_risk',
            'patient_elderly', 'patient_very_young', 'patient_new', 'patient_high_claim_frequency',
            'patient_inactive', 'patient_baseline_risk', 'num_procedures', 'multiple_procedures',
            'excessive_procedures', 'fraud_risk_score_normalized'
        ]
        
        # Load model information from training results
        excel_path = project_root / 'data' / 'models' / 'model_comparison_results.xlsx'
        if excel_path.exists():
            try:
                df = pd.read_excel(excel_path, sheet_name='Latest Run')
                rf_results = df[df['model_name'] == 'Random Forest'].iloc[-1]
                
                MODEL_INFO = {
                    'model_name': 'Random Forest',
                    'model_type': 'Ensemble (Decision Trees)',
                    'training_date': str(rf_results.get('timestamp', 'Unknown')),
                    'accuracy': float(rf_results.get('accuracy', 0)),
                    'precision': float(rf_results.get('precision', 0)),
                    'recall': float(rf_results.get('recall', 0)),
                    'f1_score': float(rf_results.get('f1_score', 0)),
                    'auc_roc': float(rf_results.get('auc_roc', 0)),
                    'num_features': len(FEATURE_NAMES)
                }
            except Exception as e:
                logger.warning(f"Could not load model info from Excel: {e}")
                MODEL_INFO = {
                    'model_name': 'Random Forest',
                    'model_type': 'Ensemble (Decision Trees)',
                    'training_date': 'Unknown',
                    'accuracy': 0,
                    'precision': 0,
                    'recall': 0,
                    'f1_score': 0,
                    'auc_roc': 0,
                    'num_features': len(FEATURE_NAMES)
                }
        
        logger.info(f"✓ Model loaded successfully: {model_path}")
        logger.info(f"✓ Model type: {MODEL.estimators_.__class__.__name__}")
        logger.info(f"✓ Number of trees: {MODEL.n_estimators}")
        logger.info(f"✓ Number of features: {len(FEATURE_NAMES)}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error loading model: {e}")
        raise


def prepare_features(claim: ClaimInput) -> np.ndarray:
    """Convert claim input to feature array."""
    try:
        # Create dictionary from claim
        claim_dict = claim.dict()
        
        # Ensure all features are in correct order
        features = np.array([[claim_dict[fname] for fname in FEATURE_NAMES]])
        
        return features
        
    except Exception as e:
        logger.error(f"❌ Error preparing features: {e}")
        raise


def get_risk_level(probability: float) -> str:
    """Convert fraud probability to risk level."""
    if probability >= 0.75:
        return "CRITICAL"
    elif probability >= 0.50:
        return "HIGH"
    elif probability >= 0.30:
        return "MEDIUM"
    else:
        return "LOW"


def generate_explanation(claim: ClaimInput, probability: float) -> str:
    """Generate plain English explanation of prediction."""
    risk_factors = []
    
    if claim.is_backdated == 1:
        risk_factors.append("claim submitted before service date")
    
    if claim.claim_fully_denied == 1:
        risk_factors.append("claim fully denied by insurer")
    
    if claim.provider_license_inactive == 1:
        risk_factors.append("provider license is inactive")
    
    if claim.patient_inactive == 1:
        risk_factors.append("claim from inactive patient")
    
    if claim.amount_deviation_from_provider_avg > 2:
        risk_factors.append("claim amount significantly differs from provider average")
    
    if claim.extreme_amount == 1:
        risk_factors.append("extremely high claim amount (top 5%)")
    
    if claim.amount_outlier == 1:
        risk_factors.append("amount is statistical outlier")
    
    if risk_factors:
        explanation = f"Fraud risk detected. Risk factors: {', '.join(risk_factors)}. Fraud probability: {probability:.1%}"
    else:
        explanation = f"Claim appears legitimate. Fraud probability: {probability:.1%}"
    
    return explanation


# ============================================================================
# Startup/Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Load model on startup."""
    logger.info("=" * 80)
    logger.info("🚀 STARTING FRAUD DETECTION API")
    logger.info("=" * 80)
    
    try:
        load_model()
        logger.info("✓ API Ready for predictions")
    except Exception as e:
        logger.error(f"❌ Failed to start API: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("🛑 Shutting down API")


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": MODEL is not None,
        "timestamp": datetime.now().isoformat(),
        "api_version": "1.0.0"
    }


@app.get("/model/info", response_model=ModelInfo, tags=["Model"])
async def get_model_info():
    """Get model information."""
    try:
        if MODEL is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Get feature importance
        feature_importance = dict(zip(FEATURE_NAMES, MODEL.feature_importances_))
        top_10 = dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:10])
        
        return ModelInfo(
            model_name=MODEL_INFO.get('model_name', 'Unknown'),
            model_type=MODEL_INFO.get('model_type', 'Unknown'),
            training_date=MODEL_INFO.get('training_date', 'Unknown'),
            accuracy=MODEL_INFO.get('accuracy', 0),
            precision=MODEL_INFO.get('precision', 0),
            recall=MODEL_INFO.get('recall', 0),
            f1_score=MODEL_INFO.get('f1_score', 0),
            auc_roc=MODEL_INFO.get('auc_roc', 0),
            num_features=len(FEATURE_NAMES),
            feature_names=FEATURE_NAMES,
            top_10_features=top_10
        )
    except Exception as e:
        logger.error(f"❌ Error getting model info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/predict", response_model=PredictionResponse, tags=["Prediction"])
async def predict_single(claim: ClaimInput, claim_id: Optional[str] = None):
    """
    Predict fraud for a single claim.
    
    Returns:
    - fraud_probability: Probability of fraud (0-1)
    - fraud_prediction: Binary prediction (0 or 1)
    - risk_level: LOW, MEDIUM, HIGH, CRITICAL
    - confidence: Model confidence in prediction
    """
    try:
        if MODEL is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        # Prepare features
        features = prepare_features(claim)
        
        # Get prediction probability
        fraud_proba = MODEL.predict_proba(features)[0][1]  # Probability of fraud (class 1)
        fraud_pred = MODEL.predict(features)[0]
        
        # Calculate confidence (distance from 0.5)
        confidence = abs(fraud_proba - 0.5) * 2
        
        # Get risk level
        risk_level = get_risk_level(fraud_proba)
        
        # Generate explanation
        explanation = generate_explanation(claim, fraud_proba)
        
        logger.info(f"✓ Prediction: claim_id={claim_id}, fraud_prob={fraud_proba:.3f}, risk={risk_level}")
        
        return PredictionResponse(
            claim_id=claim_id,
            fraud_probability=float(fraud_proba),
            fraud_prediction=int(fraud_pred),
            risk_level=risk_level,
            confidence=float(confidence),
            timestamp=datetime.now().isoformat(),
            explanation=explanation
        )
        
    except Exception as e:
        logger.error(f"❌ Error in prediction: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/predict/batch", response_model=BatchPredictionResponse, tags=["Prediction"])
async def predict_batch(request: BatchPredictionRequest):
    """
    Predict fraud for multiple claims (batch).
    
    Threshold: Only return claims with fraud_probability >= threshold
    """
    try:
        if MODEL is None:
            raise HTTPException(status_code=503, detail="Model not loaded")
        
        if not request.claims:
            raise HTTPException(status_code=400, detail="No claims provided")
        
        predictions = []
        fraud_count = 0
        total_proba = 0
        
        for idx, claim in enumerate(request.claims):
            try:
                # Prepare features
                features = prepare_features(claim)
                
                # Get prediction
                fraud_proba = MODEL.predict_proba(features)[0][1]
                fraud_pred = MODEL.predict(features)[0]
                
                # Calculate confidence
                confidence = abs(fraud_proba - 0.5) * 2
                
                # Get risk level
                risk_level = get_risk_level(fraud_proba)
                
                # Generate explanation
                explanation = generate_explanation(claim, fraud_proba)
                
                # Only include if above threshold or fraud
                if fraud_proba >= request.threshold or fraud_pred == 1:
                    predictions.append(
                        PredictionResponse(
                            claim_id=f"claim_{idx}",
                            fraud_probability=float(fraud_proba),
                            fraud_prediction=int(fraud_pred),
                            risk_level=risk_level,
                            confidence=float(confidence),
                            timestamp=datetime.now().isoformat(),
                            explanation=explanation
                        )
                    )
                
                if fraud_pred == 1:
                    fraud_count += 1
                
                total_proba += fraud_proba
                
            except Exception as e:
                logger.error(f"❌ Error processing claim {idx}: {e}")
                continue
        
        avg_fraud_proba = total_proba / len(request.claims) if request.claims else 0
        
        logger.info(f"✓ Batch prediction: total={len(request.claims)}, fraud={fraud_count}, avg_prob={avg_fraud_proba:.3f}")
        
        return BatchPredictionResponse(
            total_claims=len(request.claims),
            fraud_count=fraud_count,
            legitimate_count=len(request.claims) - fraud_count,
            avg_fraud_probability=float(avg_fraud_proba),
            predictions=predictions,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"❌ Error in batch prediction: {e}")
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# Root Endpoint
# ============================================================================

@app.get("/", tags=["Info"])
async def root():
    """Root endpoint - API information."""
    return {
        "name": "Clinical Fraud Detection API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "GET /health",
            "model_info": "GET /model/info",
            "docs": "GET /api/docs",
            "predict_single": "POST /predict",
            "predict_batch": "POST /predict/batch"
        },
        "documentation": "Visit /api/docs for interactive documentation"
    }


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting FastAPI server...")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
