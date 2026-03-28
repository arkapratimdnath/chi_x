import React from "react";
import { Loader2, CheckCircle2, AlertCircle, PlayCircle, Clock } from "lucide-react";

interface StatusBadgeProps {
  status: string;
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  let colorClass = "bg-secondary text-secondary-foreground";
  let Icon = Clock;
  let label = status;

  switch (status.toLowerCase()) {
    case "idle":
      colorClass = "bg-secondary text-secondary-foreground";
      label = "Idle";
      Icon = Clock;
      break;
    case "joining":
      colorClass = "bg-blue-500/10 text-blue-500 border border-blue-500/20";
      label = "Joining";
      Icon = Loader2;
      break;
    case "recording":
      colorClass = "bg-green-500/10 text-green-500 border border-green-500/20";
      label = "Recording";
      Icon = PlayCircle;
      break;
    case "processing":
      colorClass = "bg-yellow-500/10 text-yellow-500 border border-yellow-500/20";
      label = "Processing";
      Icon = Loader2;
      break;
    case "done":
    case "complete":
      colorClass = "bg-green-500/10 text-green-500 border border-green-500/20";
      label = "Complete";
      Icon = CheckCircle2;
      break;
    case "error":
      colorClass = "bg-red-500/10 text-red-500 border border-red-500/20";
      label = "Error";
      Icon = AlertCircle;
      break;
  }

  const isAnimated = status === "joining" || status === "processing";

  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold ${colorClass}`}>
      <Icon className={`w-3.5 h-3.5 ${isAnimated ? "animate-spin" : ""}`} />
      {label}
    </span>
  );
}
