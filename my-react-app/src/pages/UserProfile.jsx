import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { AUTH_API_URL } from '../config';

function UserProfile() {
  const { user, loading: authLoading } = useAuth();
  const [userData, setUserData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!user) return;

    const token = localStorage.getItem('token');
    fetch(`${AUTH_API_URL}/me`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => {
        if (!res.ok) throw new Error('Failed to fetch user details');
        return res.json();
      })
      .then((data) => {
        setUserData(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, [user]);

  if (authLoading || loading) return <div className="p-4">Loading...</div>;
  if (error) return <div className="p-4 text-red-600">Error: {error}</div>;

  return (
    <div className="max-w-md mx-auto bg-white rounded-xl shadow-md overflow-hidden md:max-w-2xl p-6">
      <h2 className="text-2xl font-bold mb-4">User Profile</h2>
      {userData && (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-500">Username</label>
            <p className="text-lg text-slate-900">{userData.username}</p>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-500">Email</label>
            <p className="text-lg text-slate-900">{userData.email || 'N/A'}</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default UserProfile;
