import { useState, useEffect } from 'react';

function Annotate({ apiBase }) {
  const [annotations, setAnnotations] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  // Form state
  const [kind, setKind] = useState('synonym');
  const [key, setKey] = useState('');
  const [value, setValue] = useState('');

  // Load annotations on mount
  useEffect(() => {
    fetchAnnotations();
  }, []);

  const fetchAnnotations = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await fetch(`${apiBase}/annotations`);
      if (!response.ok) throw new Error('Failed to fetch annotations');
      const data = await response.json();
      setAnnotations(data);
    } catch (err) {
      setError(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    if (!key.trim()) {
      setError('Please enter a key');
      return;
    }

    // Parse value for synonyms (comma-separated)
    let parsedValue = value;
    if (kind === 'synonym') {
      parsedValue = value.split(',').map(v => v.trim()).filter(v => v);
      if (parsedValue.length === 0) {
        setError('Please enter at least one synonym');
        return;
      }
    }

    try {
      const response = await fetch(`${apiBase}/annotate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          kind: kind,
          key: key.trim(),
          value: parsedValue
        })
      });

      if (!response.ok) throw new Error('Failed to save annotation');
      
      const data = await response.json();
      setAnnotations(data.data);
      setSuccess(`Successfully added ${kind} for "${key}"`);
      
      // Clear form
      setKey('');
      setValue('');
    } catch (err) {
      setError(`Error: ${err.message}`);
    }
  };

  if (loading) {
    return <div className="annotate-loading">Loading annotations...</div>;
  }

  return (
    <div className="annotate-container">
      <h2 className="annotate-title">Manage Annotations</h2>
      <p className="annotate-subtitle">Add synonyms to improve ingredient matching</p>

      {/* Form */}
      <form onSubmit={handleSubmit} className="annotate-form">
        <div className="form-group">
          <label htmlFor="kind">Type:</label>
          <select 
            id="kind"
            value={kind} 
            onChange={(e) => setKind(e.target.value)}
            className="form-select"
          >
            <option value="synonym">Synonym</option>
            <option value="tag">Tag</option>
            <option value="note">Note</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="key">Ingredient/Key:</label>
          <input
            id="key"
            type="text"
            value={key}
            onChange={(e) => setKey(e.target.value)}
            placeholder="e.g., maggi"
            className="form-input"
          />
        </div>

        <div className="form-group">
          <label htmlFor="value">
            {kind === 'synonym' ? 'Synonyms (comma-separated):' : 'Value:'}
          </label>
          <input
            id="value"
            type="text"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder={kind === 'synonym' ? 'e.g., noodles, instant noodles' : 'Enter value'}
            className="form-input"
          />
        </div>

        <button type="submit" className="btn btn-primary">
          Add {kind.charAt(0).toUpperCase() + kind.slice(1)}
        </button>
      </form>

      {/* Messages */}
      {error && <div className="message message-error">{error}</div>}
      {success && <div className="message message-success">{success}</div>}

      {/* Current Annotations */}
      {annotations && (
        <div className="annotations-display">
          <h3 className="annotations-section-title">Current Synonyms:</h3>
          <div className="synonyms-grid">
            {Object.entries(annotations.synonyms || {}).map(([key, values]) => (
              <div key={key} className="synonym-item">
                <strong>{key}</strong>
                <div className="synonym-values">
                  {Array.isArray(values) 
                    ? values.join(', ') 
                    : values}
                </div>
              </div>
            ))}
          </div>

          {annotations.tags && Object.keys(annotations.tags).length > 0 && (
            <>
              <h3 className="annotations-section-title">Tags:</h3>
              <div className="tags-grid">
                {Object.entries(annotations.tags).map(([key, value]) => (
                  <div key={key} className="tag-item">
                    <strong>{key}:</strong> {value}
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default Annotate;