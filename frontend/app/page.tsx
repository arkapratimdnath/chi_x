import React from "react";
import Link from "next/link";
import { Mic, Zap, FileText, ArrowRight } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background relative overflow-hidden flex flex-col">
      {/* Background decoration */}
      <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-primary/20 blur-[120px] rounded-full pointer-events-none" />
      <div className="absolute bottom-[-20%] right-[-10%] w-[40%] h-[40%] bg-purple-600/10 blur-[100px] rounded-full pointer-events-none" />

      {/* Header */}
      <header className="p-6 md:px-12 w-full flex justify-between items-center z-10 border-b border-border/50 sticky top-0 bg-background/80 backdrop-blur-md">
        <div className="text-2xl font-black tracking-tighter bg-gradient-to-r from-primary to-purple-400 bg-clip-text text-transparent flex items-center gap-2">
          <Mic className="text-primary w-6 h-6" /> MeetScribe
        </div>
        <Link 
          href="/login" 
          className="bg-primary/10 hover:bg-primary/20 text-primary px-5 py-2 rounded-full font-semibold transition-colors border border-primary/20"
        >
          Sign In
        </Link>
      </header>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col items-center justify-center text-center px-4 py-20 z-10">
        <div className="inline-block mb-6 px-4 py-1.5 rounded-full bg-secondary text-secondary-foreground text-sm font-semibold tracking-wide border border-border">
          ✨ Google Meet AI Assistant
        </div>
        
        <h1 className="text-5xl md:text-7xl font-bold tracking-tight mb-8 max-w-4xl text-balance">
          Never take meeting notes <span className="block text-primary">ever again.</span>
        </h1>
        
        <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mb-12 text-balance leading-relaxed">
          MeetScribe joins your Google Meet, records the audio, transcribes it, 
          identifies speakers, and generates structured AI summaries automatically.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 mb-20 w-full sm:w-auto">
          <Link 
            href="/login" 
            className="flex items-center justify-center gap-2 bg-primary text-white px-8 py-4 rounded-full font-bold text-lg hover:bg-primary/90 transition-all hover:scale-105 active:scale-95 shadow-xl shadow-primary/20 w-full sm:w-auto"
          >
            Get Started <ArrowRight className="w-5 h-5" />
          </Link>
          <a 
            href="https://github.com" 
            target="_blank" 
            rel="noreferrer"
            className="flex items-center justify-center gap-2 bg-secondary text-secondary-foreground px-8 py-4 rounded-full font-bold text-lg hover:bg-secondary/80 transition-all border border-border w-full sm:w-auto"
          >
            View on GitHub
          </a>
        </div>

        {/* Features Grid */}
        <div className="grid md:grid-cols-3 gap-8 max-w-6xl w-full">
          {[
            {
              icon: Mic,
              title: "Automated Capture",
              desc: "Paste a link and MeetScribe's headless bot joins the call to record high-quality audio."
            },
            {
              icon: Zap,
              title: "Speaker Diarization",
              desc: "Advanced ML models transcribe speech and identify exactly who said what."
            },
            {
              icon: FileText,
              title: "Actionable Insights",
              desc: "Gemini 1.5 Pro analyzes the transcript to extract action items, decisions, and summaries."
            }
          ].map((f, i) => (
            <div key={i} className="bg-card/50 backdrop-blur border border-border p-8 rounded-3xl text-left hover:bg-card hover:border-primary/30 transition-all group">
              <div className="w-12 h-12 rounded-2xl bg-primary/10 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
                <f.icon className="w-6 h-6 text-primary" />
              </div>
              <h3 className="text-xl font-bold mb-3">{f.title}</h3>
              <p className="text-muted-foreground leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </main>

      {/* Footer */}
      <footer className="p-8 text-center text-muted-foreground text-sm border-t border-border/50 bg-card/30 z-10">
        Built with LangGraph, FastAPI, and Next.js 14
      </footer>
    </div>
  );
}
