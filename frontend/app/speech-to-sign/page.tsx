'use client';
import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, Mic, MicOff, Play, Sparkles, Hand, Volume2, Globe } from 'lucide-react';
import { saveHistory } from '@/lib/api';

const LANGUAGES = [
  { code: 'en-IN', label: 'English (India)' },
  { code: 'hi-IN', label: 'Hindi (हिन्दी)' },
  { code: 'kn-IN', label: 'Kannada (ಕನ್ನಡ)' },
  { code: 'ta-IN', label: 'Tamil (தமிழ்)' },
  { code: 'te-IN', label: 'Telugu (తెలుగు)' },
  { code: 'es-ES', label: 'Spanish (Español)' },
  { code: 'fr-FR', label: 'French (Français)' },
];

const MULTILINGUAL_TO_GLOSS: Record<string, string> = {
  'नमस्ते': 'hello', 'ನಮಸ್ಕಾರ': 'hello', 'வணக்கம்': 'hello', 'నమస్కారం': 'hello', 'hola': 'hello', 'bonjour': 'hello',
  'पानी': 'water', 'ನೀರು': 'water', 'தண்ணீர்': 'water', 'నీరు': 'water', 'agua': 'water', 'eau': 'water',
  'खाना': 'food', 'ಆಹಾರ': 'food', 'உணவு': 'food', 'ఆహారం': 'food', 'comida': 'food', 'nourriture': 'food',
  'मदद': 'help', 'ಸಹಾಯ': 'help', 'உதவி': 'help', 'సహాయం': 'help', 'ayuda': 'help', 'aide': 'help',
  'हाँ': 'yes', 'ಹೌದು': 'yes', 'ஆம்': 'yes', 'అవును': 'yes', 'sí': 'yes', 'oui': 'yes',
  'नहीं': 'no', 'ಇಲ್ಲ': 'no', 'இல்லை': 'no', 'కాదు': 'no', 'non': 'no',
  'धन्यवाद': 'thank', 'ಧನ್ಯವಾದ': 'thank', 'நன்றி': 'thank', 'ధన్యవాదాలు': 'thank', 'gracias': 'thank', 'merci': 'thank',
};

const SIGN_HINTS: Record<string, { emoji: string; cue: string }> = {
  hello: { emoji: '👋', cue: 'Open palm wave near forehead outward' },
  water: { emoji: '💧', cue: 'W-handshape tapping chin twice' },
  food: { emoji: '🍽️', cue: 'Fingertips gathered touching mouth' },
  help: { emoji: '🆘', cue: 'Closed fist on open palm lifting upward' },
  yes: { emoji: '👍', cue: 'Fist nodding forward at wrist' },
  no: { emoji: '✋', cue: 'Index & middle finger snapping to thumb' },
  thank: { emoji: '🙏', cue: 'Flat hand moving forward from chin' },
  you: { emoji: '👉', cue: 'Index finger pointing forward' },
  please: { emoji: '🤲', cue: 'Open palm circling over chest' },
  sorry: { emoji: '✊', cue: 'Closed fist circling over chest' },
};

export default function SpeechToSignPage() {
  const [inputText, setInputText] = useState('');
  const [tokens, setTokens] = useState<string[]>([]);
  const [activeIdx, setActiveIdx] = useState<number>(0);
  const [isListening, setIsListening] = useState(false);
  const [selectedLang, setSelectedLang] = useState<string>('en-IN');

  useEffect(() => {
    if (tokens.length === 0) return;
    setActiveIdx(0);
    const timer = setInterval(() => {
      setActiveIdx((prev) => (prev + 1) % tokens.length);
    }, 1400);
    return () => clearInterval(timer);
  }, [tokens]);

  const handleConvert = async (text: string) => {
    if (!text.trim()) return;
    const clean = text.trim();
    const rawWords = clean.toLowerCase().split(/\s+/).filter(Boolean);
    const mappedGlosses = rawWords.map((w) => {
      const stripped = w.replace(/[.,!?।]/g, '');
      return MULTILINGUAL_TO_GLOSS[stripped] || stripped;
    });
    setTokens(mappedGlosses);
    try {
      await saveHistory({ text: clean, translation_type: `speech-to-sign (${selectedLang})` });
    } catch {}
  };

  const startVoiceInput = () => {
    if (typeof window === 'undefined') return;
    const SR = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SR) {
      alert('Please use Chrome or Edge for Voice Speech-to-Text.');
      return;
    }
    const recognition = new SR();
    recognition.lang = selectedLang;
    setIsListening(true);
    recognition.onresult = (event: any) => {
      const transcript = event.results.transcript;
      setInputText(transcript);
      handleConvert(transcript);
      setIsListening(false);
    };
    recognition.onerror = () => setIsListening(false);
    recognition.onend = () => setIsListening(false);
    recognition.start();
  };

  const replayAudio = () => {
    if (!inputText || typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(inputText);
    u.lang = selectedLang;
    window.speechSynthesis.speak(u);
  };

  const activeToken = tokens[activeIdx] || '';
  const signVisual = SIGN_HINTS[activeToken] || {
    emoji: '🤟',
    cue: activeToken ? `Sign ISL gloss: "${activeToken.toUpperCase()}"` : 'Select language, type or speak to animate sign sequence',
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 bg-slate-900/80 px-4 py-4 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <Link href="/" className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700"><ArrowLeft className="w-5 h-5 text-slate-300" /></Link>
          <h1 className="text-xl font-bold text-white flex items-center gap-2"><Sparkles className="w-5 h-5 text-purple-400" />Speech & Text-to-Sign</h1>
        </div>
        <div className="flex items-center gap-2 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5">
          <Globe className="w-4 h-4 text-purple-400" />
          <select
            value={selectedLang}
            onChange={(e) => setSelectedLang(e.target.value)}
            className="bg-transparent text-sm text-slate-200 focus:outline-none"
          >
            {LANGUAGES.map((l) => (
              <option key={l.code} value={l.code} className="bg-slate-900 text-white">{l.label}</option>
            ))}
          </select>
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-6 flex-grow grid grid-cols-1 lg:grid-cols-2 gap-8 w-full">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 flex flex-col justify-between">
          <div>
            <h2 className="text-lg font-semibold text-white mb-4">Input Text or Voice ({LANGUAGES.find(l => l.code === selectedLang)?.label})</h2>
            <input type="text" value={inputText} onChange={(e) => setInputText(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && handleConvert(inputText)} placeholder="Type or speak in selected language..." className="w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white mb-4" />
            <div className="grid grid-cols-2 gap-3 mb-4">
              <button onClick={() => handleConvert(inputText)} className="bg-purple-600 hover:bg-purple-500 text-white font-semibold py-3 rounded-xl flex items-center justify-center gap-2"><Play className="w-4 h-4" /> Convert to Sign</button>
              <button onClick={startVoiceInput} className={`${isListening ? 'bg-red-600 animate-pulse' : 'bg-slate-800 hover:bg-slate-700'} text-white font-semibold py-3 rounded-xl flex items-center justify-center gap-2`}>
                {isListening ? <MicOff className="w-4 h-4" /> : <Mic className="w-4 h-4 text-purple-400" />}
                {isListening ? 'Listening...' : 'Speak (Mic)'}
              </button>
            </div>
            <div className="flex flex-wrap gap-2">
              {['Hello', 'Water', 'Food', 'Please help', 'ನಮಸ್ಕಾರ', 'नमस्ते'].map((s) => (
                <button key={s} onClick={() => { setInputText(s); handleConvert(s); }} className="text-xs bg-slate-950 hover:bg-slate-800 border border-slate-800 text-slate-300 px-3 py-1.5 rounded-lg">{s}</button>
              ))}
            </div>
          </div>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-white">3D Sign Avatar Sequence</h2>
              {tokens.length > 0 && <button onClick={replayAudio} className="text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg flex items-center gap-1.5"><Volume2 className="w-3.5 h-3.5 text-purple-400" /> Speak Audio</button>}
            </div>
            <div className="aspect-video bg-gradient-to-b from-slate-950 to-purple-950/20 rounded-xl border border-slate-800 flex flex-col items-center justify-center mb-4 p-6 text-center">
              {tokens.length === 0 ? (
                <><Hand className="w-12 h-12 text-purple-500/60 mb-3" /><div className="text-purple-400 font-bold text-xl">3D Sign Avatar Ready</div><div className="text-xs text-slate-500 mt-1">Select a language and type or click Speak (Mic)</div></>
              ) : (
                <><div className="text-7xl mb-3 animate-bounce">{signVisual.emoji}</div><div className="text-2xl font-extrabold text-purple-300 uppercase">{activeToken}</div><div className="text-sm text-slate-300 mt-2">{signVisual.cue}</div><div className="text-xs text-slate-500 mt-3">Step {activeIdx + 1} of {tokens.length}</div></>
              )}
            </div>
            <div className="bg-slate-950 rounded-xl p-4 border border-slate-800 min-h-[60px] flex flex-wrap gap-2">
              {tokens.length === 0 ? <span className="text-slate-600 text-sm">No tokens yet</span> : tokens.map((w, i) => <button key={i} onClick={() => setActiveIdx(i)} className={`px-3 py-1 rounded uppercase text-sm font-semibold ${i === activeIdx ? 'bg-purple-600 text-white' : 'bg-purple-600/20 text-purple-300'}`}>{w}</button>)}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
