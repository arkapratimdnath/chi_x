"use client";
import React from "react";
import Link from "next/link";
import { Clock, Calendar, ChevronRight } from "lucide-react";
import { formatDistanceToNow } from "date-fns";
import StatusBadge from "./StatusBadge";

interface SessionCardProps {
  session: {
    id: string;
    created_at: string;
    status: string;
    summary?: {
      title: string;
      tldr: string;
      duration_minutes: number;
    };
  };
}

export default function SessionCard({ session }: SessionCardProps) {
  const date = new Date(session.created_at);
  const title = session.summary?.title || "Meeting Session";
  const tldr = session.summary?.tldr || (session.status === "processing" ? "Analyzing conversation..." : "Transcript recorded.");
  const duration = session.summary?.duration_minutes;

  return (
    <Link href={`/session/${session.id}`} className="block group">
      <div className="bg-card/50 hover:bg-card border border-border shadow-md hover:shadow-xl hover:-translate-y-1 transition-all duration-300 rounded-3xl p-6 h-full flex flex-col relative overflow-hidden">
        {/* Glow effect */}
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

        <div className="flex justify-between items-start mb-4 relative z-10">
          <StatusBadge status={session.status} />
          <span className="text-xs text-muted-foreground font-medium flex items-center gap-1.5 bg-secondary px-2.5 py-1 rounded-full">
            <Calendar className="w-3.5 h-3.5" />
            {formatDistanceToNow(date, { addSuffix: true })}
          </span>
        </div>

        <h3 className="text-xl font-bold mb-3 tracking-tight group-hover:text-primary transition-colors line-clamp-2 relative z-10">
          {title}
        </h3>

        <p className="text-muted-foreground text-sm line-clamp-3 mb-6 flex-grow relative z-10">
          {tldr}
        </p>

        <div className="flex items-center justify-between text-sm mt-auto pt-4 border-t border-border/50 relative z-10">
          <div className="flex items-center gap-1.5 text-muted-foreground font-medium">
            <Clock className="w-4 h-4" />
            {duration ? `${duration} min elapsed` : "Duration unknown"}
          </div>
          <div className="text-primary font-semibold flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity translate-x-2 group-hover:translate-x-0 duration-300">
            View Details <ChevronRight className="w-4 h-4" />
          </div>
        </div>
      </div>
    </Link>
  );
}
