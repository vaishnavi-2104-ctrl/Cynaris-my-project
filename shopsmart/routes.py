"""
ShopSmart FastAPI routes — mounted into the main backend app.
Endpoints:
  POST /classifier/predict
  GET  /classifier/metrics
  GET  /classifier/categories
  GET  /classifier/health
  GET  /classifier/sample-products
"""

import os
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/classifier", tags=["ShopSmart Classifier"])

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")
METRICS_PATH = os.path.join(MODEL_DIR, "metrics.json")


# ---- Schemas ----

class PredictRequest(BaseModel):
    product_name: str = Field(..., min_length=1, max_length=500,
                               description="Product name")
    description: str = Field(default="", max_length=2000,
                              description="Product description (optional)")


class PredictResponse(BaseModel):
    predicted_category: str
    confidence: float
    top_3: list
    input_name: str
    input_description: str


# ---- Helpers ----

def _model_trained() -> bool:
    return os.path.exists(os.path.join(MODEL_DIR, "classifier.pkl"))


def _load_metrics() -> dict:
    if not os.path.exists(METRICS_PATH):
        return {}
    with open(METRICS_PATH) as f:
        return json.load(f)


# ---- Routes ----

@router.get("/health", summary="Classifier health check")
def classifier_health():
    trained = _model_trained()
    metrics = _load_metrics()
    return {
        "status": "ready" if trained else "not_trained",
        "model": "TF-IDF + Naive Bayes (MultinomialNB)",
        "accuracy": metrics.get("accuracy_pct"),
        "trained": trained,
        "message": "Model ready" if trained else
                   "Run: python shopsmart/classifier.py to train",
    }


@router.post("/predict", response_model=PredictResponse,
             summary="Predict product category")
def predict_category(request: PredictRequest):
    if not _model_trained():
        raise HTTPException(
            status_code=503,
            detail="Model not trained yet. Run: python shopsmart/classifier.py"
        )
    try:
        import sys
        sys.path.insert(0, os.path.dirname(BASE_DIR))
        from shopsmart.classifier import predict
        result = predict(request.product_name, request.description)
        return PredictResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/metrics", summary="Get classifier performance metrics")
def get_metrics():
    if not os.path.exists(METRICS_PATH):
        raise HTTPException(
            status_code=404,
            detail="Metrics not found. Train the model first."
        )
    metrics = _load_metrics()
    # Return without full confusion matrix for brevity
    return {
        "success": True,
        "accuracy": metrics.get("accuracy"),
        "accuracy_pct": metrics.get("accuracy_pct"),
        "total_samples": metrics.get("total_samples"),
        "train_samples": metrics.get("train_samples"),
        "test_samples": metrics.get("test_samples"),
        "num_categories": metrics.get("num_categories"),
        "categories": metrics.get("categories"),
        "model": "TF-IDF + Multinomial Naive Bayes",
    }


@router.get("/metrics/confusion-matrix", summary="Get confusion matrix data")
def get_confusion_matrix():
    metrics = _load_metrics()
    if not metrics:
        raise HTTPException(status_code=404, detail="Metrics not found.")
    return {
        "success": True,
        "categories": metrics.get("categories"),
        "confusion_matrix": metrics.get("confusion_matrix"),
    }


@router.get("/categories", summary="List all product categories")
def list_categories():
    categories = [
        "Electronics", "Clothing", "Home & Kitchen", "Books",
        "Sports & Outdoors", "Beauty & Personal Care", "Toys & Games",
        "Automotive", "Garden & Outdoor", "Health & Wellness",
    ]
    return {"success": True, "categories": categories, "count": len(categories)}


@router.get("/sample-products", summary="Get sample products for testing")
def sample_products():
    samples = [
        {"name": "Wireless Bluetooth Headphones",
         "description": "noise cancelling over ear bluetooth 30 hour battery"},
        {"name": "Men's Running Shoes",
         "description": "lightweight breathable mesh cushioned sole"},
        {"name": "Python Programming Book",
         "description": "learn python beginners data science automation"},
        {"name": "Air Fryer 5.8 Qt",
         "description": "digital air fryer 8 preset functions dishwasher safe"},
        {"name": "Vitamin C Serum",
         "description": "face brightening anti aging hyaluronic acid"},
        {"name": "LEGO Classic Bricks",
         "description": "790 pieces ages 4 and up creative building"},
        {"name": "Car Phone Mount",
         "description": "universal dashboard windshield vent strong suction"},
        {"name": "Yoga Mat Non-Slip",
         "description": "extra thick eco friendly carry strap exercise"},
        {"name": "Garden Hose 50ft",
         "description": "expandable lightweight no kink flexible watering"},
        {"name": "Blood Pressure Monitor",
         "description": "digital automatic upper arm cuff large display"},
    ]
    return {"success": True, "samples": samples}
