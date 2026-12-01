'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, AlertTriangle, Volume2, ShieldAlert } from 'lucide-react';
import { fetchEmergencyPhrases, PhraseItem } from '@/lib/api';

export default function EmergencyPage() {
  const [phrases, setPhrases] = useState<PhraseItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEmergencyPhrases()
      .then(data => {
        setPhrases(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const handleBroadcast = (item: PhraseItem) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(item.english_text);
      window.speechSynthesis.speak(utterance);
    }
    alert(`EMERGENCY BROADCAST: ${item.english_text} (Sign: ${item.sign_key})`);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-red-900/50 bg-red-950/20 px-4 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Link href="/" className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 transition">
            <ArrowLeft className="w-5 h-5 text-slate-300" />
          </Link>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-red-500 animate-pulse" />
            Emergency SOS Grid
          </h1>
        </div>
        <div className="text-sm px-3 py-1 rounded-full bg-red-600/20 text-red-400 border border-red-500/30 font-semibold">
          High-Priority Assist
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-4 sm:p-6 lg:p-8 flex-grow w-full">
        <div className="bg-red-950/30 border border-red-900/50 rounded-2xl p-6 mb-8 flex items-center gap-4">
          <ShieldAlert className="w-10 h-10 text-red-500 flex-shrink-0" />
          <div>
            <h2 className="text-lg font-bold text-white">One-Tap Emergency Communication</h2>
            <p className="text-slate-400 text-sm">
              Tap any emergency card below to immediately broadcast high-contrast sign visuals and text-to-speech audio.
            </p>
          </div>
        </div>

        {loading ? (
          <div className="text-center py-12 text-slate-500">Loading emergency phrases...</div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {phrases.map((phrase, idx) => (
              <button
                key={idx}
                onClick={() => handleBroadcast(phrase)}
                className="group bg-slate-900 hover:bg-red-950/40 border border-slate-800 hover:border-red-500/50 rounded-2xl p-6 text-left transition-all duration-300 shadow-xl flex flex-col justify-between"
              >
                <div>
                  <div className="flex justify-between items-center mb-4">
                    <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-red-600/20 text-red-400 border border-red-500/30 uppercase tracking-wider">
                      {phrase.category}
                    </span>
                    <Volume2 className="w-5 h-5 text-red-400 group-hover:scale-110 transition" />
                  </div>
                  <h3 className="text-xl font-bold text-white group-hover:text-red-400 transition mb-2">
                    {phrase.english_text}
                  </h3>
                  <div className="text-xs text-slate-500 uppercase">ISL Sign: <span className="text-slate-300 font-bold">{phrase.sign_key}</span></div>
                </div>
                <div className="mt-6 pt-4 border-t border-slate-800/80 text-xs font-semibold text-red-400 flex items-center justify-between">
                  <span>TAP TO BROADCAST SOS</span>
                  <span>⚡</span>
                </div>
              </button>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
