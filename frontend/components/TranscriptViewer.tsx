"use client";
import React, { useState } from "react";
import { ChevronDown, ChevronUp, Download, Volume2 } from "lucide-react";

interface TranscriptSegment {
  start: number;
  end: number;
  speaker: string;
  speaker_name?: string;
  text: string;
}

interface TranscriptViewerProps {
  segments: TranscriptSegment[];
  audioUrl?: string;
}

export default function TranscriptViewer({ segments, audioUrl }: TranscriptViewerProps) {
  const [isOpen, setIsOpen] = useState(false);

  // Group by speaker turns
  const groupedSegments: { speaker_name: string; text: string; start: number }[] = [];
  
  if (segments && segments.length > 0) {
    let currentSpeaker = segments[0].speaker_name || segments[0].speaker;
    let currentText = segments[0].text;
    let currentStart = segments[0].start;

    for (let i = 1; i < segments.length; i++) {
      const seg = segments[i];
      const speakerName = seg.speaker_name || seg.speaker;
      if (speakerName === currentSpeaker) {
        currentText += " " + seg.text;
      } else {
        groupedSegments.push({ speaker_name: currentSpeaker, text: currentText, start: currentStart });
        currentSpeaker = speakerName;
        currentText = seg.text;
        currentStart = seg.start;
      }
    }
    groupedSegments.push({ speaker_name: currentSpeaker, text: currentText, start: currentStart });
  }

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  return (
    <div className="bg-card rounded-3xl border border-border shadow-xl overflow-hidden mt-8 max-w-4xl mx-auto">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex justify-between items-center p-6 sm:p-8 hover:bg-muted/50 transition-colors focus:outline-none"
      >
        <h3 className="text-xl font-bold flex items-center gap-2">
          Meeting Transcript
          <span className="text-sm font-medium bg-secondary text-secondary-foreground px-2 py-0.5 rounded-full ml-2">
            {segments?.length || 0} segments
          </span>
        </h3>
        <div className="flex items-center gap-3">
          {audioUrl && (
            <a 
              href={audioUrl} 
              target="_blank" 
              rel="noreferrer"
              onClick={e => e.stopPropagation()}
              className="p-2 rounded-full hover:bg-secondary text-primary transition-colors flex items-center gap-2 text-sm font-medium"
            >
              <Volume2 className="w-5 h-5" />
              <span className="hidden sm:inline">Audio</span>
            </a>
          )}
          <div className="p-2 rounded-full border border-border bg-background">
            {isOpen ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </div>
        </div>
      </button>

      {isOpen && (
        <div className="p-6 sm:p-8 border-t border-border/50 max-h-[600px] overflow-y-auto space-y-6 scrollbar-thin scrollbar-thumb-primary/20 scrollbar-track-transparent">
          {groupedSegments.length > 0 ? (
            groupedSegments.map((seg, i) => (
              <div key={i} className="flex gap-4 sm:gap-6 group">
                <div className="w-12 text-right pt-1 shrink-0">
                  <span className="text-xs font-medium text-muted-foreground font-mono">
                    {formatTime(seg.start)}
                  </span>
                </div>
                <div className="flex-1">
                  <div className="font-semibold text-primary mb-1 text-sm">{seg.speaker_name}</div>
                  <p className="text-foreground leading-relaxed text-[15px]">{seg.text}</p>
                </div>
              </div>
            ))
          ) : (
            <div className="text-center py-10 text-muted-foreground">
              Transcript not available for this session.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
