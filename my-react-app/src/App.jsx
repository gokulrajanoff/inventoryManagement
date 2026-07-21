import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import List from './List';
import Details from './Details';
import { API_URL } from './config';

function App() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch(API_URL)
      .then((response) => {
        if (!response.ok) {
          throw new Error('Unable to load items from the server');
        }
        return response.json();
      })
      .then((data) => {
        setItems(data);
        setError('');
      })
      .catch((err) => {
        setError(err.message);
      })
      .finally(() => {
        setLoading(false);
      });
  }, []);

  const refreshItems = async () => {
    setLoading(true);
    try {
      const response = await fetch(API_URL);
      if (!response.ok) {
        throw new Error('Unable to load items from the server');
      }
      const data = await response.json();
      setItems(data);
      setError('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Router>
      <div className="min-h-screen bg-slate-50">
        <nav className="bg-white border-b border-slate-200 px-4 py-3">
          <div className="max-w-5xl mx-auto flex justify-between items-center">
            <Link to="/" className="text-xl font-bold text-indigo-600 tracking-tight">
              Inventory<span className="text-slate-400 font-light">Manager</span>
            </Link>
            <div className="space-x-4">
              <Link to="/" className="text-sm font-medium text-slate-600 hover:text-indigo-600 transition-colors">
                Item List
              </Link>
              <Link 
                to="/create" 
                className="text-sm bg-indigo-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-indigo-700 transition-colors shadow-sm shadow-indigo-200"
              >
                + New Item
              </Link>
            </div>
          </div>
        </nav>

        <main className="max-w-5xl mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<List items={items} loading={loading} error={error} onRefresh={refreshItems} />} />
            <Route path="/create" element={<CreateItemPage onCreated={refreshItems} />} />
            <Route path="/details/:id" element={<Details onDeleted={(itemId) => setItems(prev => prev.filter(item => item.id !== itemId))} />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

function CreateItemPage({ onCreated }) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [onSale, setOnSale] = useState(false);
  const [status, setStatus] = useState({ type: '', message: '' });
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSave = async (e) => {
    e.preventDefault();
    if (!name || !price) {
      setStatus({ type: 'error', message: 'Name and price are required' });
      return;
    }

    setIsSubmitting(true);
    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name,
          description,
          price: parseFloat(price),
          on_sale: onSale,
        }),
      });

      if (!response.ok) {
        throw new Error('Unable to create item');
      }

      setStatus({ type: 'success', message: 'Item created successfully!' });
      setName('');
      setDescription('');
      setPrice('');
      setOnSale(false);
      onCreated();
    } catch (err) {
      setStatus({ type: 'error', message: err.message });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-slate-900">Create New Item</h2>
        <p className="text-slate-500">Add a new product to your inventory catalog.</p>
      </div>

      <div className="bg-white rounded-2xl shadow-sm border border-slate-200 p-6 md:p-8">
        <form onSubmit={handleSave} className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-2">
              <label className="text-sm font-semibold text-slate-700">Item Name</label>
              <input 
                type="text" 
                placeholder="e.g. Wireless Headphones" 
                className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                value={name} 
                onChange={(e) => setName(e.target.value)} 
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-semibold text-slate-700">Price ($)</label>
              <input 
                type="number" 
                step="0.01"
                placeholder="0.00" 
                className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all"
                value={price} 
                onChange={(e) => setPrice(e.target.value)} 
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-700">Description</label>
            <textarea 
              placeholder="Provide detailed specifications..." 
              rows="4"
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition-all resize-none"
              value={description} 
              onChange={(e) => setDescription(e.target.value)} 
            />
          </div>

          <div className="flex items-center space-x-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
            <input 
              type="checkbox" 
              id="onSale"
              className="w-4 h-4 text-indigo-600 border-slate-300 rounded focus:ring-indigo-500" 
              checked={onSale} 
              onChange={(e) => setOnSale(e.target.checked)} 
            />
            <label htmlFor="onSale" className="text-sm font-medium text-slate-700 cursor-pointer">
              Mark as "On Sale"
            </label>
          </div>

          <div className="flex items-center justify-end space-x-4 pt-4">
            <Link to="/" className="text-sm text-slate-500 hover:text-slate-700 font-medium">Cancel</Link>
            <button 
              type="submit" 
              disabled={isSubmitting}
              className="px-6 py-2 bg-indigo-600 text-white rounded-lg font-semibold hover:bg-indigo-700 disabled:bg-indigo-300 transition-all shadow-md shadow-indigo-100"
            >
              {isSubmitting ? 'Saving...' : 'Save Item'}
            </button>
          </div>

          {status.message && (
            <div className={`p-4 rounded-lg text-sm font-medium ${
              status.type === 'success' ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-700 border border-red-200'
            }`}>
              {status.message}
            </div>
          )}
        </form>
      </div>
    </div>
  );
}

export default App;
