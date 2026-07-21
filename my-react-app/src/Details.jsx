import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { API_URL } from './config';

function Details() {
  const { id } = useParams();
  const itemId = id;
  const [item, setItem] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch(`${API_URL}/${encodeURIComponent(itemId)}`)
      .then((response) => {
        if (!response.ok) {
          throw new Error('Item not found');
        }
        return response.json();
      })
      .then((data) => setItem(data))
      .catch(() => setError('Item not found'));
  }, [itemId]);

  if (error) {
    return (
      <div className="max-w-2xl mx-auto text-center py-20">
        <div className="bg-red-50 border border-red-200 text-red-700 p-6 rounded-2xl inline-block">
          <p className="text-lg font-semibold mb-4">{error}</p>
          <Link to="/" className="text-sm font-bold text-red-800 underline hover:text-red-900">Back to Item List</Link>
        </div>
      </div>
    );
  }

  if (!item) {
    return (
      <div className="flex justify-center items-center py-20">
        <div className="w-8 h-8 border-4 border-slate-200 border-t-indigo-600 rounded-full animate-spin"></div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto">
      <nav className="mb-6">
        <Link to="/" className="text-sm font-medium text-slate-500 hover:text-indigo-600 transition-colors flex items-center gap-1">
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"/>
          </svg>
          Back to list
        </Link>
      </nav>

      <div className="bg-white rounded-3xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="p-8 md:p-12">
          <div className="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-8">
            <div>
              <div className="flex items-center gap-3 mb-3">
                <span className="text-xs font-bold text-slate-400 uppercase tracking-widest">Product ID #{item.id}</span>
                {item.on_sale && (
                  <span className="bg-emerald-100 text-emerald-700 text-xs font-bold px-2 py-0.5 rounded-full uppercase">On Sale</span>
                )}
              </div>
              <h1 className="text-4xl font-extrabold text-slate-900 tracking-tight">{item.name}</h1>
            </div>
            <div className="text-3xl font-bold text-slate-900 md:text-right">
              ${item.price.toFixed(2)}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
            <div className="md:col-span-2 space-y-6">
              <div>
                <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider mb-2">Description</h3>
                <p className="text-slate-600 leading-relaxed text-lg">
                  {item.description || 'No description available for this item. Please contact support for more information.'}
                </p>
              </div>
            </div>

            <div className="bg-slate-50 p-6 rounded-2xl border border-slate-100 space-y-4">
              <h3 className="text-sm font-bold text-slate-400 uppercase tracking-wider">Quick Specs</h3>
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Availability</span>
                  <span className="font-semibold text-slate-900">In Stock</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Shipping</span>
                  <span className="font-semibold text-slate-900">Free</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">Status</span>
                  <span className={`font-semibold ${item.on_sale ? 'text-emerald-600' : 'text-slate-600'}`}>
                    {item.on_sale ? 'Discounted' : 'Regular Price'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Details;