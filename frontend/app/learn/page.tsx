'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, BookOpen, CheckCircle, Sparkles, Play } from 'lucide-react';
import { fetchPhrases, PhraseItem } from '@/lib/api';

export default function LearnPage() {
  const [phrases, setPhrases] = useState<PhraseItem[]>([]);
  const [selectedPhrase, setSelectedPhrase] = useState<PhraseItem | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPhrases()
      .then(data => {
        setPhrases(data);
        if (data.length > 0) setSelectedPhrase(data[0]);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 bg-slate-900/80 px-4 py-4 flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Link href="/" className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 transition">
            <ArrowLeft className="w-5 h-5 text-slate-300" />
          </Link>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-emerald-400" />
            Learn & Vocabulary Trainer
          </h1>
        </div>
        <div className="text-sm px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-semibold">
          Interactive ISL
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-4 sm:p-6 lg:p-8 flex-grow grid grid-cols-1 lg:grid-cols-3 gap-8 w-full">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col h-[600px]">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-emerald-400" />
            Vocabulary Catalog
          </h2>
          {loading ? (
            <div className="text-center py-12 text-slate-500">Loading catalog...</div>
          ) : (
            <div className="overflow-y-auto space-y-3 pr-2 flex-grow">
              {phrases.map((phrase, idx) => (
                <button
                  key={idx}
                  onClick={() => setSelectedPhrase(phrase)}
                  className={`w-full text-left p-4 rounded-xl border transition flex items-center justify-between ${
                    selectedPhrase?.sign_key === phrase.sign_key
                      ? 'bg-emerald-600/20 border-emerald-500/50 text-white'
                      : 'bg-slate-950 border-slate-800 hover:border-slate-700 text-slate-300'
                  }`}
                >
                  <div>
                    <div className="font-bold uppercase tracking-wide">{phrase.sign_key}</div>
                    <div className="text-xs text-slate-400 mt-0.5">{phrase.english_text}</div>
                  </div>
                  <span className="text-xs px-2 py-1 rounded bg-slate-900 text-slate-400 border border-slate-800 uppercase">
                    {phrase.difficulty || 'Easy'}
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col justify-between">
          {selectedPhrase ? (
            <div>
              <div className="flex justify-between items-start mb-6">
                <div>
                  <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 uppercase tracking-wider">
                    {selectedPhrase.category}
                  </span>
                  <h2 className="text-3xl font-extrabold text-white mt-2 uppercase tracking-wide">
                    {selectedPhrase.sign_key}
                  </h2>
                  <p className="text-slate-400 text-lg mt-1">{selectedPhrase.english_text}</p>
                </div>
                <span className="text-sm px-3 py-1 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 font-medium">
                  Difficulty: {selectedPhrase.difficulty || 'Easy'}
                </span>
              </div>

              <div className="aspect-video bg-slate-950 rounded-2xl border border-slate-800 flex flex-col items-center justify-center p-8 text-center mb-6 shadow-inner">
                <div className="w-20 h-20 bg-emerald-600/20 border border-emerald-500/30 rounded-full flex items-center justify-center mb-4 text-emerald-400">
                  <Play className="w-8 h-8 ml-1" />
                </div>
                <p className="text-slate-300 font-medium mb-1">Interactive Sign Guide</p>
                <p className="text-xs text-slate-500 max-w-sm">
                  Follow hand positioning and movement guides to master ISL sign for "{selectedPhrase.english_text}".
                </p>
              </div>

              <div className="bg-slate-950 rounded-xl p-4 border border-slate-800 flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <CheckCircle className="w-5 h-5 text-emerald-400" />
                  <span className="text-sm font-medium text-slate-300">Practice Mode with AI Feedback</span>
                </div>
                <Link
                  href="/sign-to-text"
                  className="bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-semibold px-4 py-2 rounded-lg transition"
                >
                  Test Sign in Camera
                </Link>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-center h-full text-slate-500">
              Select a phrase from the catalog to start learning.
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
