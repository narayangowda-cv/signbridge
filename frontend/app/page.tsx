import React from 'react';
import Link from 'next/link';
import { Hand, ArrowRight, Sparkles, AlertTriangle, ShieldCheck } from 'lucide-react';

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col">
      <header className="border-b border-slate-800 bg-slate-900/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-gradient-to-tr from-blue-600 to-indigo-500 p-2 rounded-xl shadow-lg shadow-indigo-500/20">
              <Hand className="w-6 h-6 text-white" />
            </div>
            <div>
              <span className="font-bold text-xl tracking-tight bg-gradient-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
                SignBridge AI
              </span>
              <span className="text-xs ml-2 px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20 font-medium">
                Enterprise ISL
              </span>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <Link href="/emergency" className="flex items-center space-x-2 bg-red-600/20 hover:bg-red-600/30 text-red-400 border border-red-500/30 px-3 py-1.5 rounded-lg text-sm font-medium transition">
              <AlertTriangle className="w-4 h-4" />
              <span>Emergency SOS</span>
            </Link>
            <Link href="/admin" className="flex items-center space-x-2 bg-slate-800 hover:bg-slate-700 text-slate-200 px-3 py-1.5 rounded-lg text-sm font-medium transition border border-slate-700">
              <ShieldCheck className="w-4 h-4 text-cyan-400" />
              <span>Admin Portal</span>
            </Link>
          </div>
        </div>
      </header>

      <section className="relative overflow-hidden py-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full text-center">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm mb-6 animate-pulse">
          <Sparkles className="w-4 h-4" />
          <span>Next-Generation Accessible Communication Suite</span>
        </div>
        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight max-w-4xl mx-auto leading-tight">
          Bridging the Gap Between <span className="bg-gradient-to-r from-blue-400 via-indigo-400 to-purple-400 bg-clip-text text-transparent">Sign and Sound</span>
        </h1>
        <p className="mt-6 text-lg sm:text-xl text-slate-400 max-w-2xl mx-auto">
          Empowering the deaf and hard-of-hearing community with real-time AI computer vision translation, speech-to-sign avatars, and emergency SOS tools.
        </p>
      </section>

      <section className="py-12 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full flex-grow">
        <h2 className="text-2xl sm:text-3xl font-bold text-white mb-8">Platform Modules</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[
            { title: "Sign-to-Text Translator", desc: "Real-time AI sign language translation using MediaPipe hand landmark tracking.", href: "/sign-to-text" },
            { title: "Speech & Text-to-Sign", desc: "Convert spoken voice audio or typed text into sign language sequences instantly.", href: "/speech-to-sign" },
            { title: "Emergency SOS Grid", desc: "One-tap emergency communication with visual sign cards and audio broadcast.", href: "/emergency" },
            { title: "Learn & Vocabulary", desc: "Interactive sign language learning modules with quizzes and AI feedback.", href: "/learn" },
            { title: "Conversation History", desc: "Review, search, and export past translations and accessibility logs securely.", href: "/history" },
            { title: "Educator & Admin Portal", desc: "Manage vocabulary databases, custom sign phrases, and RBAC permissions.", href: "/admin" },
          ].map((m, i) => (
            <Link key={i} href={m.href} className="group bg-slate-900 border border-slate-800 hover:border-slate-700 rounded-2xl p-6 transition flex flex-col justify-between">
              <div>
                <h3 className="text-xl font-bold text-white group-hover:text-blue-400 transition">{m.title}</h3>
                <p className="text-slate-400 text-sm mt-2">{m.desc}</p>
              </div>
              <div className="mt-6 pt-4 border-t border-slate-800 flex items-center justify-between text-sm font-medium text-blue-400">
                <span>Launch Module</span>
                <ArrowRight className="w-4 h-4" />
              </div>
            </Link>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-800 bg-slate-900/50 mt-16 py-8 text-center text-slate-500 text-sm">
        <p>© 2026 SignBridge AI. Enterprise Indian Sign Language Translation Suite.</p>
      </footer>
    </div>
  );
}

