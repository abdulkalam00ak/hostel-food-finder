import { useState } from 'react';

function RecipeCard({ recipe }) {
  const [showSteps, setShowSteps] = useState(false);

  // Calculate match percentage
  const matchPercentage = Math.round(recipe.score * 100);

  // Get score color
  const getScoreColor = () => {
    if (recipe.score >= 0.8) return 'score-high';
    if (recipe.score >= 0.5) return 'score-medium';
    return 'score-low';
  };

  return (
    <div className="recipe-card">
      {/* Header */}
      <div className="recipe-header">
        <h3 className="recipe-title">{recipe.title}</h3>
        <div className={`recipe-score ${getScoreColor()}`}>
          {matchPercentage}% Match
        </div>
      </div>

      {/* Info Bar */}
      <div className="recipe-info-bar">
        <span className="recipe-info-item">
          ⏱️ {recipe.time_minutes} min
        </span>
        <span className="recipe-info-item">
          👥 Serves {recipe.serves}
        </span>
      </div>

      {/* Tags */}
      {recipe.tags && recipe.tags.length > 0 && (
        <div className="recipe-tags">
          {recipe.tags.map((tag, idx) => (
            <span key={idx} className="recipe-tag">
              {tag}
            </span>
          ))}
        </div>
      )}

      {/* Ingredients Section */}
      <div className="recipe-section">
        <h4 className="section-title">Required Ingredients:</h4>
        <ul className="ingredient-list">
          {recipe.required_ingredients.map((ing, idx) => {
            const isMissing = recipe.missing_ingredients.includes(ing);
            return (
              <li 
                key={idx} 
                className={isMissing ? 'ingredient-missing' : 'ingredient-available'}
              >
                {isMissing ? '❌' : '✓'} {ing}
              </li>
            );
          })}
        </ul>
      </div>

      {/* Missing Ingredients Alert */}
      {recipe.missing_ingredients.length > 0 && (
        <div className="missing-alert">
          <strong>Missing:</strong> {recipe.missing_ingredients.join(', ')}
        </div>
      )}

      {/* Steps Section */}
      <div className="recipe-section">
        <button 
          className="steps-toggle"
          onClick={() => setShowSteps(!showSteps)}
        >
          {showSteps ? '▼' : '▶'} Cooking Steps ({recipe.steps.length})
        </button>
        
        {showSteps && (
          <ol className="steps-list">
            {recipe.steps.map((step, idx) => (
              <li key={idx} className="step-item">
                {step}
              </li>
            ))}
          </ol>
        )}
      </div>
    </div>
  );
}

export default RecipeCard;