import { useState } from 'react';
import RecipeCard from './RecipeCard';
import Annotate from './Annotate';

const API_BASE = 'http://localhost:8000';

function App() {
  // State management
  const [ingredients, setIngredients] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searchInfo, setSearchInfo] = useState(null);
  const [showAnnotate, setShowAnnotate] = useState(false);

  // Handle search
  const handleSearch = async () => {
    if (!ingredients.trim()) {
      setError('Please enter at least one ingredient');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);
    setSearchInfo(null);

    try {
      const response = await fetch(`${API_BASE}/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ingredients: ingredients,
          top_k: 10,
          threshold: 0.0
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setResults(data.results);
      setSearchInfo({
        query: data.query,
        count: data.count
      });

      if (data.count === 0) {
        setError('No recipes found with those ingredients. Try adding more common ingredients!');
      }
    } catch (err) {
      setError(`Failed to search: ${err.message}. Make sure backend is running at ${API_BASE}`);
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  // Handle key press
  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div className="container">
          <h1 className="title">🍳 Hostel Food Finder</h1>
          <p className="subtitle">Find delicious recipes with ingredients you have!</p>
        </div>
      </header>

      {/* Main Content */}
      <main className="container main-content">
        {/* Search Section */}
        <div className="search-section">
          <div className="search-box">
            <label htmlFor="ingredients" className="search-label">
              What ingredients do you have?
            </label>
            <textarea
              id="ingredients"
              className="search-input"
              placeholder="Enter ingredients separated by commas (e.g., egg, bread, onion)"
              value={ingredients}
              onChange={(e) => setIngredients(e.target.value)}
              onKeyPress={handleKeyPress}
              rows="3"
            />
            <div className="search-actions">
              <button 
                className="btn btn-primary"
                onClick={handleSearch}
                disabled={loading}
              >
                {loading ? 'Searching...' : 'Find Recipes'}
              </button>
              <button 
                className="btn btn-secondary"
                onClick={() => setShowAnnotate(!showAnnotate)}
              >
                {showAnnotate ? 'Hide Annotations' : 'Manage Synonyms'}
              </button>
            </div>
          </div>

          {/* Sample Searches */}
          <div className="sample-searches">
            <p className="sample-label">Quick searches:</p>
            <div className="sample-buttons">
              {['maggi, egg', 'bread, butter', 'rice, dal', 'potato, onion'].map((sample) => (
                <button
                  key={sample}
                  className="btn-sample"
                  onClick={() => setIngredients(sample)}
                >
                  {sample}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Annotation Panel */}
        {showAnnotate && (
          <div className="annotation-panel">
            <Annotate apiBase={API_BASE} />
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="error-box">
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Search Info */}
        {searchInfo && (
          <div className="search-info">
            <p>
              Found <strong>{searchInfo.count}</strong> recipe{searchInfo.count !== 1 ? 's' : ''} 
              {' '}for: <em>{searchInfo.query}</em>
            </p>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="loading">
            <div className="spinner"></div>
            <p>Searching for recipes...</p>
          </div>
        )}

        {/* Results */}
        {!loading && results.length > 0 && (
          <div className="results-section">
            <h2 className="results-title">
              Recipe Results ({results.length})
            </h2>
            <div className="results-grid">
              {results.map((recipe) => (
                <RecipeCard key={recipe.id} recipe={recipe} />
              ))}
            </div>
          </div>
        )}

        {/* Empty State */}
        {!loading && !error && results.length === 0 && !searchInfo && (
          <div className="empty-state">
            <div className="empty-icon">🔍</div>
            <h3>Start Your Search</h3>
            <p>Enter the ingredients you have available in your hostel kitchen</p>
            <p className="empty-hint">Try: maggi, egg, bread, rice, potato, onion</p>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="container">
          <p>Hostel Food Finder • Local Offline Project • Backend API: {API_BASE}</p>
        </div>
      </footer>
    </div>
  );
}

export default App;