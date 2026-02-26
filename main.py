from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import os
import ml_engine

app = FastAPI(title="FairPrice AI", description="Real estate price passing backend with generic error bands and comparable listings")

# Setup startup event to ensure models are trained
@app.on_event("startup")
async def startup_event():
    print("Checking ML models...")
    must_have_files = [
        "models/price_model.pkl",
        "models/rent_model.pkl",
        "models/knn_model.pkl",
        "models/preprocessor.pkl"
    ]
    needs_training = False
    for f in must_have_files:
        if not os.path.exists(f):
            needs_training = True
            break
            
    if needs_training:
        print("Models not found. Starting training process on backend startup...")
        ml_engine.train_models()
    else:
        print("Models loaded successfully.")

class PropertyRequest(BaseModel):
    latitude: float = Field(..., description="Latitude of the location")
    longitude: float = Field(..., description="Longitude of the location")
    population: int = Field(..., ge=0, description="Population of the local area")
    location: str = Field(default="Unknown", description="Name of the location (for UI display only)")
    area_sqft: int = Field(..., gt=0, description="Area in square feet")
    bhk: int = Field(..., gt=0, description="Number of bedrooms")
    has_parking: int = Field(..., ge=0, le=1)
    has_gym: int = Field(..., ge=0, le=1)
    has_pool: int = Field(..., ge=0, le=1)
    has_power_backup: int = Field(..., ge=0, le=1)
    has_security: int = Field(..., ge=0, le=1)
    has_lift: int = Field(..., ge=0, le=1)
    has_balcony: int = Field(..., ge=0, le=1)
    age_years: int = Field(..., ge=0, description="Age of the property in years")
    floor_num: int = Field(..., ge=0, description="Floor number of the property")
    furnishing: str = Field(..., description="Unfurnished, Semi-Furnished, or Fully-Furnished")
    
@app.post("/api/predict")
async def predict_property(item: PropertyRequest):
    try:
        # Pydantic model dump to dict
        input_data = item.model_dump()
        result = ml_engine.predict(input_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Ensure frontend directory exists before mounting
os.makedirs("frontend", exist_ok=True)
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
