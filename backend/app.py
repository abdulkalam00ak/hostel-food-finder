"""
Hostel Food Finder - FastAPI Backend
Provides recipe search based on available ingredients with ML scoring
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import json
import re
import os
from pathlib import Path
import joblib

# Initialize FastAPI app
app = FastAPI(title="Hostel Food Finder API")

# CORS configuration - localhost only for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global data storage
recipes_data = []
annotations_data = {"synonyms": {}, "tags": {}, "notes": {}}
ml_model = None

# File paths
RECIPES_FILE = "recipes.json"
ANNOTATIONS_FILE = "annotations.json"
MODEL_FILE = "model.joblib"

# ============== Data Models ==============

class SearchRequest(BaseModel):
    ingredients: str
    top_k: int = Field(default=10, ge=1, le=50)
    threshold: float = Field(default=0.0, ge=0.0, le=1.0)

class AnnotateRequest(BaseModel):
    kind: str  # "synonym", "tag", or "note"
    key: str
    value: Any

class RecipeResult(BaseModel):
    id: int
    title: str
    score: float
    required_ingredients: List[str]
    missing_ingredients: List[str]
    time_minutes: int
    serves: int
    steps: List[str]
    tags: Optional[List[str]] = []

class SearchResponse(BaseModel):
    query: str
    count: int
    results: List[RecipeResult]

# ============== Helper Functions ==============

def normalize_text(text: str) -> str:
    """Normalize ingredient text: lowercase, remove punctuation"""
    text = text.lower().strip()
    # Remove punctuation except spaces and commas
    text = re.sub(r'[^\w\s,]', '', text)
    return text

def expand_synonyms(ingredient: str, synonyms_dict: Dict) -> List[str]:
    """Expand ingredient using synonyms from annotations"""
    normalized = normalize_text(ingredient)
    expanded = [normalized]
    
    # Check if this ingredient has synonyms
    for key, synonyms in synonyms_dict.items():
        if normalized == normalize_text(key):
            expanded.extend([normalize_text(s) for s in synonyms])
        elif normalized in [normalize_text(s) for s in synonyms]:
            expanded.append(normalize_text(key))
            expanded.extend([normalize_text(s) for s in synonyms])
    
    return list(set(expanded))

def calculate_score(user_ingredients: List[str], recipe_ingredients: List[str], synonyms: Dict) -> tuple:
    """
    Calculate match score between user ingredients and recipe requirements
    Score = matched_required / total_required
    Returns: (score, missing_ingredients)
    """
    # Expand user ingredients with synonyms
    expanded_user = []
    for ing in user_ingredients:
        expanded_user.extend(expand_synonyms(ing, synonyms))
    expanded_user = list(set(expanded_user))
    
    # Normalize recipe ingredients
    normalized_recipe = [normalize_text(ing) for ing in recipe_ingredients]
    
    # Find matches and missing
    matched = 0
    missing = []
    
    for recipe_ing in normalized_recipe:
        if any(user_ing in recipe_ing or recipe_ing in user_ing for user_ing in expanded_user):
            matched += 1
        else:
            missing.append(recipe_ing)
    
    # Calculate score
    total_required = len(normalized_recipe)
    score = matched / total_required if total_required > 0 else 0
    
    return score, missing

def load_recipes():
    """Load recipes from JSON file"""
    global recipes_data
    try:
        if os.path.exists(RECIPES_FILE):
            with open(RECIPES_FILE, 'r', encoding='utf-8') as f:
                recipes_data = json.load(f)
            print(f"✓ Loaded {len(recipes_data)} recipes")
        else:
            print(f"⚠ Warning: {RECIPES_FILE} not found")
            recipes_data = []
    except Exception as e:
        print(f"✗ Error loading recipes: {e}")
        recipes_data = []

def load_annotations():
    """Load annotations from JSON file"""
    global annotations_data
    try:
        if os.path.exists(ANNOTATIONS_FILE):
            with open(ANNOTATIONS_FILE, 'r', encoding='utf-8') as f:
                annotations_data = json.load(f)
            print(f"✓ Loaded annotations")
        else:
            # Create default annotations file
            annotations_data = {
                "synonyms": {
                    "maggi": ["noodles", "instant noodles"],
                    "atta": ["wheat flour", "flour"],
                    "dahi": ["yogurt", "curd"],
                    "dal": ["lentils"]
                },
                "tags": {},
                "notes": {}
            }
            save_annotations()
            print(f"✓ Created default annotations")
    except Exception as e:
        print(f"✗ Error loading annotations: {e}")

def save_annotations():
    """Save annotations to JSON file"""
    try:
        with open(ANNOTATIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(annotations_data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"✗ Error saving annotations: {e}")
        return False

def load_ml_model():
    """Load pre-trained ML model if available"""
    global ml_model
    try:
        if os.path.exists(MODEL_FILE):
            ml_model = joblib.load(MODEL_FILE)
            print(f"✓ Loaded ML model")
        else:
            print(f"ℹ No ML model found (optional)")
    except Exception as e:
        print(f"⚠ Could not load ML model: {e}")

# ============== API Endpoints ==============

@app.on_event("startup")
async def startup_event():
    """Initialize data on startup"""
    print("=" * 50)
    print("Starting Hostel Food Finder Backend")
    print("=" * 50)
    load_recipes()
    load_annotations()
    load_ml_model()
    print("=" * 50)
    print("✓ Server ready at http://localhost:8000")
    print("✓ API docs at http://localhost:8000/docs")
    print("=" * 50)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Hostel Food Finder API",
        "recipes_loaded": len(recipes_data),
        "ml_model_loaded": ml_model is not None
    }

@app.post("/search", response_model=SearchResponse)
async def search_recipes(request: SearchRequest):
    """
    Search for recipes based on available ingredients
    
    Args:
        ingredients: Comma-separated list of available ingredients
        top_k: Maximum number of results to return
        threshold: Minimum score threshold (0.0 to 1.0)
    
    Returns:
        SearchResponse with matching recipes sorted by score
    """
    if not recipes_data:
        raise HTTPException(status_code=503, detail="No recipes loaded")
    
    # Parse user ingredients
    user_ingredients = [ing.strip() for ing in request.ingredients.split(',') if ing.strip()]
    if not user_ingredients:
        raise HTTPException(status_code=400, detail="No ingredients provided")
    
    # Calculate scores for all recipes
    results = []
    for idx, recipe in enumerate(recipes_data):
        score, missing = calculate_score(
            user_ingredients, 
            recipe.get('ingredients', []),
            annotations_data.get('synonyms', {})
        )
        
        # Apply threshold filter
        if score >= request.threshold:
            results.append({
                'id': idx,
                'title': recipe.get('title', 'Untitled'),
                'score': round(score, 3),
                'required_ingredients': recipe.get('ingredients', []),
                'missing_ingredients': missing,
                'time_minutes': recipe.get('time_minutes', 0),
                'serves': recipe.get('serves', 1),
                'steps': recipe.get('steps', []),
                'tags': recipe.get('tags', [])
            })
    
    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    
    # Apply top_k limit
    results = results[:request.top_k]
    
    return SearchResponse(
        query=request.ingredients,
        count=len(results),
        results=results
    )

@app.get("/annotations")
async def get_annotations():
    """Get all annotations (synonyms, tags, notes)"""
    return annotations_data

@app.post("/annotate")
async def add_annotation(request: AnnotateRequest):
    """
    Add or update an annotation
    
    Args:
        kind: Type of annotation ("synonym", "tag", or "note")
        key: The key/ingredient to annotate
        value: The annotation value
    """
    valid_kinds = ["synonym", "tag", "note"]
    if request.kind not in valid_kinds:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid kind. Must be one of: {valid_kinds}"
        )
    
    # Map kind to plural form in annotations_data
    kind_map = {
        "synonym": "synonyms",
        "tag": "tags",
        "note": "notes"
    }
    
    annotation_type = kind_map[request.kind]
    
    # Update annotations
    if annotation_type not in annotations_data:
        annotations_data[annotation_type] = {}
    
    annotations_data[annotation_type][request.key] = request.value
    
    # Save to file
    if save_annotations():
        return {
            "status": "success",
            "message": f"Added {request.kind} for '{request.key}'",
            "data": annotations_data
        }
    else:
        raise HTTPException(status_code=500, detail="Failed to save annotations")

@app.post("/ml_predict")
async def ml_predict(request: SearchRequest):
    """
    Optional ML-based prediction endpoint
    Uses pre-trained model to score recipes
    """
    if ml_model is None:
        raise HTTPException(status_code=503, detail="ML model not loaded")
    
    try:
        # This is a placeholder - actual implementation depends on model training
        # The model would take ingredient vectors and predict recipe suitability
        prediction = {
            "status": "success",
            "message": "ML model prediction (demo)",
            "note": "Model trained on annotated recipe data"
        }
        return prediction
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML prediction failed: {str(e)}")

# ============== Main ==============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)