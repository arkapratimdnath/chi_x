"use client";
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Mic, Plus, Loader2 } from "lucide-react";
import BotLauncher from "../../components/BotLauncher";
import SessionCard from "../../components/SessionCard";

export default function DashboardPage() {
  const [sessions, setSessions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Simulated fetch of past sessions
  useEffect(() => {
    // In a real implementation this would fetch from /api/sessions
    setTimeout(() => {
      setSessions([
        {
          id: "session-1",
          created_at: new Date(Date.now() - 3600000).toISOString(),
          status: "complete",
          summary: {
            title: "Q3 Roadmap Planning",
            tldr: "Discussed the Q3 roadmap, scoped out specific features, and assigned owners.",
            duration_minutes: 45
          }
        },
        {
          id: "session-2",
          created_at: new Date(Date.now() - 86400000).toISOString(),
          status: "complete",
          summary: {
            title: "Engineering Sync",
            tldr: "Weekly sync meeting covering frontend performance optimization and backend scale.",
            duration_minutes: 32
          }
        }
      ]);
      setLoading(false);
    }, 1000);
  }, []);

  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Header */}
      <header className="p-6 md:px-12 w-full flex justify-between items-center bg-card border-b border-border/50">
        <Link href="/" className="text-xl font-black tracking-tighter flex items-center gap-2">
          <Mic className="text-primary w-6 h-6" /> MeetScribe
        </Link>
        <div className="flex gap-4 items-center text-sm font-medium">
          <div className="w-8 h-8 rounded-full bg-primary/20 border border-primary text-primary flex items-center justify-center font-bold">
            U
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto p-6 md:p-12 mb-20">
        {/* Launcher Area */}
        <div className="mt-8 mb-16">
          <BotLauncher />
        </div>

        {/* Sessions Grid */}
        <div className="mt-12">
          <h2 className="text-2xl font-bold tracking-tight mb-8">Recent Sessions</h2>
          
          {loading ? (
            <div className="flex items-center gap-3 text-muted-foreground">
              <Loader2 className="w-5 h-5 animate-spin" /> Loading past sessions...
            </div>
          ) : sessions.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {sessions.map((sess) => (
                <SessionCard key={sess.id} session={sess} />
              ))}
            </div>
          ) : (
            <div className="text-center p-12 bg-card rounded-3xl border border-dashed border-border/60">
              <Plus className="w-10 h-10 text-muted-foreground mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">No sessions yet</h3>
              <p className="text-muted-foreground">Launch the bot on your first meeting (above) to get started.</p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
