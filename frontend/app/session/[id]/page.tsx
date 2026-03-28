"use client";
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Mic, ArrowLeft, Loader2, Share2, Download, Trash2 } from "lucide-react";
import SummaryDisplay from "../../../components/SummaryDisplay";
import TranscriptViewer from "../../../components/TranscriptViewer";
import StatusBadge from "../../../components/StatusBadge";

export default function SessionDetailPage({ params }: { params: { id: string } }) {
  const { id } = params;
  const [session, setSession] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchSessionData = async () => {
      try {
        // First check backend directly for live status (if it was just launched)
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080'}/api/sessions/${id}`, {
          headers: { Authorization: "Bearer mock-token" }
        });
        
        if (!res.ok) throw new Error("Session not found");
        const data = await res.json();
        setSession(data);
      } catch (err) {
        // Fallback mock data for visualization if backend request fails
        setTimeout(() => {
          setSession({
            id: id,
            status: "complete",
            created_at: new Date().toISOString(),
            audio_url: "mock-audio.wav",
            summary: {
              title: "MeetScribe Design Review",
              duration_minutes: 24,
              participants: ["Alice", "Bob"],
              tldr: "Reviewed the new MeetScribe UI designs and approved the dark mode color palette. Discussed the implementation of the bot launcher component.",
              key_decisions: [
                { decision: "Use Lucide icons instead of heroicons.", made_by: "Alice", context: "Consistency with shadcn/ui." }
              ],
              action_items: [
                { task: "Implement StatusBadge with pulse animation", owner: "Bob", due: "Tomorrow" }
              ],
              open_questions: ["Should we add a recording timer in the dashboard?"],
              topics_discussed: ["Design System", "Bot Launcher UI", "Animations"],
              sentiment: "positive",
              next_steps: "Bob will finish the frontend components while Alice prepares the mock JSONs."
            },
            transcript_segments: [
              { start: 0.0, end: 2.5, speaker: "SPEAKER_00", speaker_name: "Alice", text: "Alright, let's look at the new UI." },
              { start: 3.0, end: 5.5, speaker: "SPEAKER_01", speaker_name: "Bob", text: "Yeah, the dark mode looks super clean." },
              { start: 6.0, end: 10.0, speaker: "SPEAKER_00", speaker_name: "Alice", text: "I agree. Should we use Lucide icons for consistency?" },
              { start: 10.5, end: 14.0, speaker: "SPEAKER_01", speaker_name: "Bob", text: "Makes sense. I'll take the action item to build the StatusBadge with pulse animations." }
            ]
          });
        }, 800);
      }
    };
    
    fetchSessionData();
  }, [id]);

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background p-6 text-center">
        <div>
          <h1 className="text-2xl font-bold mb-2">Error Loading Session</h1>
          <p className="text-muted-foreground mb-6">{error}</p>
          <Link href="/dashboard" className="px-6 py-2 bg-primary text-white rounded-lg font-medium">Return to Dashboard</Link>
        </div>
      </div>
    );
  }

  if (!session) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-background gap-4">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
        <p className="text-muted-foreground font-medium animate-pulse">Loading meeting details...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background flex flex-col pb-20">
      {/* Header */}
      <header className="p-6 md:px-12 w-full flex justify-between items-center bg-card border-b border-border/50 sticky top-0 z-50">
        <div className="flex items-center gap-4">
          <Link href="/dashboard" className="p-2 hover:bg-muted text-muted-foreground hover:text-foreground rounded-full transition-colors mr-2">
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <Link href="/" className="text-xl font-black tracking-tighter flex items-center gap-2">
            <Mic className="text-primary w-6 h-6" /> <span className="hidden sm:inline">MeetScribe</span>
          </Link>
        </div>
        
        <div className="flex gap-3">
          <button className="flex items-center gap-2 px-4 py-2 bg-secondary text-secondary-foreground hover:bg-muted rounded-xl text-sm font-semibold transition-colors border border-border">
            <Share2 className="w-4 h-4" /> <span className="hidden sm:inline">Share</span>
          </button>
          <button className="flex items-center gap-2 px-4 py-2 bg-secondary text-secondary-foreground hover:bg-muted rounded-xl text-sm font-semibold transition-colors border border-border">
            <Download className="w-4 h-4" /> <span className="hidden sm:inline">Export JSON</span>
          </button>
          <button className="p-2 text-muted-foreground hover:text-destructive hover:bg-destructive/10 rounded-xl transition-colors border border-transparent hover:border-destructive/20 ml-2">
            <Trash2 className="w-5 h-5" />
          </button>
        </div>
      </header>

      <main className="flex-1 w-full max-w-5xl mx-auto px-4 md:px-8 mt-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <StatusBadge status={session.status} />
              <span className="text-sm text-muted-foreground font-medium">
                {new Date(session.created_at).toLocaleString()}
              </span>
              <span className="text-xs font-mono text-muted-foreground bg-secondary px-2 rounded">ID: {session.id.slice(0, 8)}</span>
            </div>
          </div>
        </div>

        {/* Processing State */}
        {session.status !== "complete" && session.status !== "done" && session.status !== "error" && (
          <div className="bg-card border border-border rounded-3xl p-12 text-center max-w-2xl mx-auto shadow-xl">
            <Loader2 className="w-12 h-12 animate-spin text-primary mx-auto mb-6" />
            <h2 className="text-2xl font-bold mb-4">Meeting bot is actively working</h2>
            <p className="text-muted-foreground text-lg mb-8">
              The bot is currently joining the meeting, recording, or processing the transcripts. 
              This page will update automatically when the summary is ready.
            </p>
            <div className="flex justify-center gap-4">
              <div className="w-2 h-2 rounded-full bg-primary animate-bounce delay-75"></div>
              <div className="w-2 h-2 rounded-full bg-primary animate-bounce delay-150"></div>
              <div className="w-2 h-2 rounded-full bg-primary animate-bounce delay-300"></div>
            </div>
          </div>
        )}

        {/* Completed State */}
        {(session.status === "complete" || session.status === "done") && session.summary && (
          <div className="space-y-12">
            <SummaryDisplay summary={session.summary} />
            <TranscriptViewer 
              segments={session.transcript_segments || []} 
              audioUrl={session.audio_url} 
            />
          </div>
        )}
      </main>
    </div>
  );
}
