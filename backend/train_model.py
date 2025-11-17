"""
ML Model Training Script for Hostel Food Finder
Trains a TF-IDF + Logistic Regression model to predict recipe suitability
"""

import json
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import numpy as np

def load_recipes():
    """Load recipes from JSON"""
    with open('recipes.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def load_annotations():
    """Load annotations from JSON"""
    with open('annotations.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def prepare_training_data(recipes, annotations):
    """
    Prepare training data from recipes
    X: ingredient text
    y: binary label (1 for quick/easy recipes, 0 for others)
    """
    X = []
    y = []
    
    for recipe in recipes:
        # Combine ingredients into text
        ingredient_text = ' '.join(recipe.get('ingredients', []))
        X.append(ingredient_text)
        
        # Label: 1 if quick recipe (< 20 min), 0 otherwise
        time = recipe.get('time_minutes', 30)
        label = 1 if time < 20 else 0
        y.append(label)
    
    return X, y

def train_model(X, y):
    """
    Train TF-IDF + Logistic Regression pipeline
    Returns trained model
    """
    # Create pipeline
    model = Pipeline([
        ('tfidf', TfidfVectorizer(
            max_features=100,
            ngram_range=(1, 2),
            lowercase=True
        )),
        ('classifier', LogisticRegression(
            random_state=42,
            max_iter=200
        ))
    ])
    
    # Train
    print("Training model...")
    model.fit(X, y)
    
    # Calculate accuracy
    accuracy = model.score(X, y)
    print(f"Training accuracy: {accuracy:.2%}")
    
    return model

def main():
    """Main training function"""
    print("=" * 50)
    print("Hostel Food Finder - ML Model Training")
    print("=" * 50)
    
    # Load data
    print("\n1. Loading data...")
    recipes = load_recipes()
    annotations = load_annotations()
    print(f"   Loaded {len(recipes)} recipes")
    
    # Prepare training data
    print("\n2. Preparing training data...")
    X, y = prepare_training_data(recipes, annotations)
    print(f"   Prepared {len(X)} training examples")
    print(f"   Quick recipes: {sum(y)}, Others: {len(y) - sum(y)}")
    
    # Train model
    print("\n3. Training model...")
    model = train_model(X, y)
    
    # Save model
    print("\n4. Saving model...")
    joblib.dump(model, 'model.joblib')
    print("   Model saved to model.joblib")
    
    # Test prediction
    print("\n5. Testing predictions...")
    test_ingredients = ["egg bread", "rice dal", "maggi water"]
    predictions = model.predict(test_ingredients)
    probabilities = model.predict_proba(test_ingredients)
    
    for ing, pred, prob in zip(test_ingredients, predictions, probabilities):
        label = "Quick" if pred == 1 else "Regular"
        confidence = prob[pred]
        print(f"   '{ing}' -> {label} (confidence: {confidence:.2%})")
    
    print("\n" + "=" * 50)
    print("✓ Training complete!")
    print("=" * 50)

if __name__ == "__main__":
    main()