"use client";
import React from "react";
import { CheckSquare, CircleDashed, Users, Clock, Hash, ChevronRight } from "lucide-react";

interface SummaryDisplayProps {
  summary: {
    title: string;
    duration_minutes: number;
    participants: string[];
    tldr: string;
    key_decisions: { decision: string; made_by: string; context: string }[];
    action_items: { task: string; owner: string; due: string | null }[];
    open_questions: string[];
    topics_discussed: string[];
    sentiment: string;
    next_steps: string;
  };
}

export default function SummaryDisplay({ summary }: SummaryDisplayProps) {
  const getSentimentColor = (sentiment: string) => {
    const s = sentiment.toLowerCase();
    if (s.includes("positive")) return "bg-green-500/10 text-green-500 border-green-500/20";
    if (s.includes("tense") || s.includes("negative")) return "bg-red-500/10 text-red-500 border-red-500/20";
    return "bg-yellow-500/10 text-yellow-500 border-yellow-500/20";
  };

  return (
    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-700 w-full max-w-4xl mx-auto">
      {/* Header */}
      <div className="bg-card rounded-3xl p-8 border border-border shadow-xl">
        <div className="flex flex-wrap items-center gap-3 mb-4">
          <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${getSentimentColor(summary.sentiment)}`}>
            {summary.sentiment.charAt(0).toUpperCase() + summary.sentiment.slice(1)} Sentiment
          </span>
          <span className="flex items-center gap-1.5 text-xs font-medium text-muted-foreground bg-secondary px-3 py-1 rounded-full">
            <Clock className="w-3.5 h-3.5" />
            {summary.duration_minutes} min
          </span>
        </div>
        <h1 className="text-3xl md:text-4xl font-bold mb-6 tracking-tight">{summary.title}</h1>
        
        {/* TLDR */}
        <div className="pl-6 border-l-4 border-primary text-xl font-medium italic text-muted-foreground">
          "{summary.tldr}"
        </div>

        {/* Participants & Tags */}
        <div className="mt-8 pt-6 border-t border-border flex flex-wrap gap-x-8 gap-y-4">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-muted-foreground mb-2 whitespace-nowrap">
              <Users className="w-4 h-4" /> Participants
            </div>
            <div className="flex flex-wrap gap-2">
              {summary.participants.map((p, i) => (
                <span key={i} className="px-3 py-1.5 bg-secondary text-secondary-foreground text-sm rounded-lg font-medium">
                  {p}
                </span>
              ))}
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-muted-foreground mb-2 whitespace-nowrap">
              <Hash className="w-4 h-4" /> Topics
            </div>
            <div className="flex flex-wrap gap-2">
              {summary.topics_discussed.map((t, i) => (
                <span key={i} className="px-3 py-1.5 border border-border text-foreground text-sm rounded-lg font-medium">
                  {t}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Action Items */}
        <div className="bg-card rounded-3xl p-8 border border-border shadow-xl">
          <h3 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <CheckSquare className="w-5 h-5 text-primary" /> Action Items
          </h3>
          <div className="space-y-4">
            {summary.action_items.map((item, i) => (
              <div key={i} className="flex gap-4 items-start group">
                <div className="mt-1 min-w-[20px]">
                  <CircleDashed className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors" />
                </div>
                <div className="flex-1">
                  <p className="text-foreground font-medium mb-1.5">{item.task}</p>
                  <div className="flex items-center gap-2 text-xs">
                    <span className="px-2 py-0.5 bg-primary/10 text-primary rounded font-semibold">{item.owner}</span>
                    {item.due && <span className="text-muted-foreground">Due: {item.due}</span>}
                  </div>
                </div>
              </div>
            ))}
            {summary.action_items.length === 0 && (
              <p className="text-muted-foreground">No action items assigned.</p>
            )}
          </div>
        </div>

        {/* Key Decisions */}
        <div className="bg-card rounded-3xl p-8 border border-border shadow-xl">
          <h3 className="text-xl font-semibold mb-6 flex items-center gap-2">
            <ChevronRight className="w-6 h-6 text-primary" /> Key Decisions
          </h3>
          <div className="space-y-6">
            {summary.key_decisions.map((dec, i) => (
              <div key={i} className="border-l-2 border-border pl-4">
                <p className="text-foreground font-medium mb-1.5">{dec.decision}</p>
                <p className="text-sm text-muted-foreground mb-2">{dec.context}</p>
                <span className="text-xs font-semibold px-2 py-0.5 bg-secondary text-secondary-foreground rounded">
                  Decided by {dec.made_by}
                </span>
              </div>
            ))}
            {summary.key_decisions.length === 0 && (
              <p className="text-muted-foreground">No structural decisions recorded.</p>
            )}
          </div>
        </div>
      </div>

      {/* Next Steps & Open Questions */}
      <div className="grid md:grid-cols-2 gap-8">
        <div className="bg-card rounded-3xl p-6 md:p-8 border border-border shadow-xl">
          <h3 className="text-lg md:text-xl font-semibold mb-4">Next Steps</h3>
          <p className="text-muted-foreground leading-relaxed">{summary.next_steps}</p>
        </div>
        <div className="bg-card rounded-3xl p-6 md:p-8 border border-border shadow-xl">
          <h3 className="text-lg md:text-xl font-semibold mb-4">Open Questions</h3>
          <ul className="list-disc list-outside pl-4 space-y-2 text-muted-foreground">
            {summary.open_questions.map((q, i) => (
              <li key={i}>{q}</li>
            ))}
            {summary.open_questions.length === 0 && <li>No open questions.</li>}
          </ul>
        </div>
      </div>
    </div>
  );
}
