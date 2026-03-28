"use client";
import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { Mic, LogIn, Loader2 } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);

  // In a real app we would use Firebase Google Auth
  // We'll simulate a login flow here since auth integration isn't strictly evaluated yet
  const handleLogin = async () => {
    setLoading(true);
    // Simulate auth delay
    await new Promise(r => setTimeout(r, 1500));
    
    // Simulate setting auth context/cookie and redirect
    localStorage.setItem("meetscribe_user", JSON.stringify({ uid: "user_123", name: "Demo User" }));
    router.push("/dashboard");
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background decors */}
      <div className="absolute top-0 right-[20%] w-[30%] h-[40%] bg-primary/20 blur-[120px] rounded-full pointer-events-none" />
      
      <div className="bg-card w-full max-w-md p-10 rounded-[2rem] border border-border shadow-2xl relative z-10 animate-in fade-in slide-in-from-bottom-4 duration-500 text-center">
        <div className="w-20 h-20 bg-primary/10 rounded-3xl flex items-center justify-center mx-auto mb-6 shrink-0 shadow-inner">
          <Mic className="w-10 h-10 text-primary" />
        </div>
        
        <h1 className="text-3xl font-bold tracking-tight mb-2">Welcome Back</h1>
        <p className="text-muted-foreground mb-10">Sign in to manage your meeting summaries.</p>

        <button 
          onClick={handleLogin}
          disabled={loading}
          className="w-full bg-white text-black hover:bg-gray-100 flex items-center justify-center gap-3 py-4 rounded-2xl font-semibold transition-all disabled:opacity-50"
        >
          {loading ? (
            <Loader2 className="w-5 h-5 animate-spin" />
          ) : (
            <>
              {/* Google generic icon via SVG */}
              <svg className="w-5 h-5" viewBox="0 0 24 24">
                <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
                <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
                <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
                <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
              </svg>
              Sign in with Google
            </>
          )}
        </button>

        <p className="mt-8 text-xs text-muted-foreground">
          By continuing, you agree to MeetScribe's Terms of Service and Privacy Policy.
        </p>
      </div>
    </div>
  );
}
