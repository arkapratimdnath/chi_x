"use client";
import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Mic, Loader2, CheckCircle2, AlertCircle } from "lucide-react";

const STATUS_LABELS: Record<string, string> = {
  idle: "Ready to join",
  joining: "Bot is joining the meeting...",
  recording: "Recording in progress",
  processing: "Analyzing conversation...",
  done: "Summary ready!",
  error: "Something went wrong",
};

export default function BotLauncher() {
  const [url, setUrl] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [status, setStatus] = useState("idle");
  const router = useRouter();

  useEffect(() => {
    if (!sessionId) return;
    const es = new EventSource(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080'}/api/bot/status/${sessionId}`);
    es.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        setStatus(data.status);
        if (data.status === "done") {
          es.close();
          router.push(`/session/${sessionId}`);
        }
        if (data.status === "error") {
          es.close();
        }
      } catch (err) {}
    };
    return () => es.close();
  }, [sessionId, router]);

  const handleLaunch = async () => {
    // Simulated token fetch for now, replace with actual Firebase token if needed.
    const token = "mock-token";
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8080'}/api/bot/launch`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ meet_url: url }),
      });
      if (!res.ok) throw new Error("Launch failed");
      const data = await res.json();
      setSessionId(data.session_id);
      setStatus("joining");
    } catch (err) {
      setStatus("error");
    }
  };

  const isActive = ["joining", "recording", "processing"].includes(status);

  return (
    <div className="flex flex-col gap-5 w-full max-w-2xl mx-auto backdrop-blur-md bg-card/80 p-8 rounded-3xl border border-white/5 shadow-2xl">
      <div className="space-y-2 mb-2 text-center sm:text-left">
        <h2 className="text-2xl font-semibold tracking-tight">Launch Meeting Bot</h2>
        <p className="text-muted-foreground text-sm">
          Paste a Google Meet link below and MeetScribe will join, transcribe, and summarize the call.
        </p>
      </div>

      <div className="flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
            <Mic className="h-5 w-5 text-muted-foreground" />
          </div>
          <input
            type="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://meet.google.com/abc-defg-hij"
            className="w-full bg-background/50 border border-border rounded-2xl pl-12 pr-4 py-4 text-[15px] focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all"
            disabled={isActive}
          />
        </div>
        <button
          onClick={handleLaunch}
          disabled={isActive || !url}
          className="rounded-2xl bg-primary px-8 py-4 text-[15px] font-semibold text-white hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-300 shadow-lg shadow-primary/20 flex items-center justify-center gap-2 min-w-[140px]"
        >
          {isActive ? (
            <>
              <Loader2 className="h-5 w-5 animate-spin" />
              Working
            </>
          ) : (
            "Launch Bot"
          )}
        </button>
      </div>
      
      {status !== "idle" && (
        <div className="flex items-center justify-center sm:justify-start gap-3 mt-2">
          {status === "recording" && (
            <span className="relative flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75" />
              <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500" />
            </span>
          )}
          {status === "done" && <CheckCircle2 className="h-5 w-5 text-green-500" />}
          {status === "error" && <AlertCircle className="h-5 w-5 text-red-500" />}
          {(status === "joining" || status === "processing") && <Loader2 className="h-4 w-4 text-yellow-500 animate-spin" />}
          
          <span className="text-sm font-medium text-muted-foreground">
            {STATUS_LABELS[status] ?? status}
          </span>
        </div>
      )}
    </div>
  );
}
