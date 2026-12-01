'use client';
import React, { useState } from 'react';
import Link from 'next/link';
import { ArrowLeft } from 'lucide-react';
import { adminLogin, adminUpsertPhrase } from '@/lib/api';

export default function AdminPage() {
  const [username, setUsername] = useState('admin_educator');
  const [token, setToken] = useState('');
  const [authMsg, setAuthMsg] = useState('Not authenticated');
  const [signKey, setSignKey] = useState('');
  const [englishText, setEnglishText] = useState('');
  const [category] = useState('general');

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthMsg('Authenticating...');
    try {
      const res = await adminLogin(username, 'admin');
      if (res && res.access_token) {
        setToken(res.access_token);
        setAuthMsg(`Authenticated as ${res.email || username} (${res.role || 'admin'})`);
      } else {
        setAuthMsg(`Unexpected response: ${JSON.stringify(res)}`);
      }
    } catch (err: any) {
      setAuthMsg(`Auth failed: ${err?.message || 'Check backend port 8002'}`);
    }
  };

  const handleUpsert = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) {
      alert('Please click Authenticate first!');
      return;
    }
    try {
      const res = await adminUpsertPhrase({ sign_key: signKey.trim(), english_text: englishText.trim(), category }, token);
      alert(res?.message || `Upserted ${signKey}`);
      setSignKey('');
      setEnglishText('');
    } catch (err: any) {
      alert(`Upsert failed: ${err?.message || 'Error'}`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 p-4">
        <div className="max-w-7xl mx-auto flex items-center gap-4">
          <Link href="/" className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800">
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <h1 className="text-xl font-bold text-white">Admin RBAC Portal</h1>
        </div>
      </header>
      <main className="max-w-7xl mx-auto p-6 flex-grow grid grid-cols-1 lg:grid-cols-2 gap-8 w-full">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4">JWT Auth</h2>
          <form onSubmit={handleLogin} className="space-y-4 mb-4">
            <input type="text" value={username} onChange={e => setUsername(e.target.value)} className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-white" />
            <button type="submit" className="w-full bg-cyan-600 hover:bg-cyan-500 text-white font-semibold py-3 rounded-xl">Authenticate</button>
          </form>
          <div className="text-sm text-cyan-400">{authMsg}</div>
        </div>
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h2 className="text-lg font-semibold text-white mb-4">Upsert Phrase</h2>
          <form onSubmit={handleUpsert} className="space-y-4">
            <input type="text" value={signKey} onChange={e => setSignKey(e.target.value)} placeholder="sign_key (e.g. thank_you)" className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-white" required />
            <input type="text" value={englishText} onChange={e => setEnglishText(e.target.value)} placeholder="English text (e.g. Thank you)" className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-white" required />
            <button type="submit" disabled={!token} className="w-full bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-800 disabled:text-slate-500 text-white font-semibold py-3 rounded-xl">Upsert</button>
          </form>
        </div>
      </main>
    </div>
  );
}
