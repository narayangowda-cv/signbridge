'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, History as HistoryIcon, Download, Sparkles } from 'lucide-react';
import { fetchHistory } from '@/lib/api';

export default function HistoryPage() {
  const [historyItems, setHistoryItems] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchHistory()
      .then(data => {
        setHistoryItems(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const handleExport = () => {
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(historyItems, null, 2));
    const downloadAnchor = document.createElement('a');
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute("download", "signbridge_history.json");
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 bg-slate-900/80 px-4 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Link href="/" className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 transition">
            <ArrowLeft className="w-5 h-5 text-slate-300" />
          </Link>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-amber-400" />
            Conversation History & Logs
          </h1>
        </div>
        <button
          onClick={handleExport}
          className="flex items-center space-x-2 bg-amber-600 hover:bg-amber-500 text-white px-4 py-2 rounded-xl text-sm font-semibold transition shadow-lg shadow-amber-600/20"
        >
          <Download className="w-4 h-4" />
          <span>Export Logs</span>
        </button>
      </header>

      <main className="max-w-7xl mx-auto p-4 sm:p-6 lg:p-8 flex-grow w-full">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl">
          <h2 className="text-lg font-semibold text-white mb-6 flex items-center gap-2">
            <HistoryIcon className="w-5 h-5 text-amber-400" />
            Secure Translation Logs
          </h2>

          {loading ? (
            <div className="text-center py-12 text-slate-500">Loading history logs...</div>
          ) : historyItems.length === 0 ? (
            <div className="text-center py-12 text-slate-500">No history records found yet. Try translating some signs or speech!</div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-xs text-slate-500 uppercase tracking-wider">
                    <th className="py-3 px-4">ID</th>
                    <th className="py-3 px-4">Translation Text / Sign</th>
                    <th className="py-3 px-4">Type</th>
                    <th className="py-3 px-4">Confidence</th>
                    <th className="py-3 px-4">Timestamp</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800 text-sm">
                  {historyItems.map((item, idx) => (
                    <tr key={idx} className="hover:bg-slate-950/50 transition">
                      <td className="py-4 px-4 font-mono text-slate-400">#{item.id || idx + 1}</td>
                      <td className="py-4 px-4 font-semibold text-white">{item.text}</td>
                      <td className="py-4 px-4">
                        <span className="px-2.5 py-1 rounded-full bg-slate-800 text-amber-400 border border-slate-700 text-xs font-semibold uppercase">
                          {item.translation_type || 'sign-to-text'}
                        </span>
                      </td>
                      <td className="py-4 px-4 text-slate-300">
                        {item.confidence ? `${(item.confidence * 100).toFixed(1)}%` : 'N/A'}
                      </td>
                      <td className="py-4 px-4 text-slate-500 font-mono text-xs">
                        {item.timestamp || new Date().toISOString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
