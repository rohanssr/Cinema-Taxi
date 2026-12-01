"use client";

import React, { useState, useEffect } from "react";
import ReactDOM from "react-dom";
import { useRouter } from "next/navigation";
import { Sparkles, X, Mail, Lock, User as UserIcon, AlertCircle, Info } from "lucide-react";
import { CinemaTaxiLogo } from "./CinemaTaxiLogo";
import { api } from "@/lib/api";
import { UserProfile } from "@/lib/types";
import { toast } from "./ToastProvider";

interface AuthModalProps {
  isOpen?: boolean;
  onClose?: () => void;
  onSuccess?: (user: UserProfile) => void;
  bannerMessage?: string;
}

export function AuthModal({
  isOpen: controlledIsOpen,
  onClose: controlledOnClose,
  onSuccess,
  bannerMessage: controlledBanner,
}: AuthModalProps) {
  const router = useRouter();
  const [mounted, setMounted] = useState(false);
  const [internalIsOpen, setInternalIsOpen] = useState(false);
  const [banner, setBanner] = useState<string>("");
  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [authError, setAuthError] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingDemo, setLoadingDemo] = useState(false);

  useEffect(() => {
    setMounted(true);

    const handleUnauthorized = (e: Event) => {
      const customEvent = e as CustomEvent<{ message?: string }>;
      setBanner(customEvent.detail?.message || "Sign in or click 1-Click Demo Ride to save to your watchlist");
      setInternalIsOpen(true);
    };

    const handleOpenAuth = (e: Event) => {
      const customEvent = e as CustomEvent<{ message?: string; isRegister?: boolean }>;
      if (customEvent.detail?.message) setBanner(customEvent.detail.message);
      if (customEvent.detail?.isRegister !== undefined) setIsRegisterMode(customEvent.detail.isRegister);
      setInternalIsOpen(true);
    };

    window.addEventListener("cinema_taxi_unauthorized", handleUnauthorized);
    window.addEventListener("cinema_taxi_open_auth", handleOpenAuth);

    return () => {
      window.removeEventListener("cinema_taxi_unauthorized", handleUnauthorized);
      window.removeEventListener("cinema_taxi_open_auth", handleOpenAuth);
    };
  }, []);

  const isOpen = controlledIsOpen !== undefined ? controlledIsOpen : internalIsOpen;
  const activeBanner = controlledBanner || banner;

  const handleClose = () => {
    setAuthError("");
    setBanner("");
    if (controlledOnClose) {
      controlledOnClose();
    } else {
      setInternalIsOpen(false);
    }
  };

  const handleDemoRide = async () => {
    try {
      setLoadingDemo(true);
      setAuthError("");
      const res = await api.demoLogin();
      toast.success("Welcome aboard, Demo Passenger! Taste vector calibrated.");
      handleClose();
      onSuccess?.(res.user);
      router.refresh();
    } catch (err: any) {
      setAuthError("Failed to start demo ride: " + err.message);
      toast.error(err.message || "Failed to start demo ride");
    } finally {
      setLoadingDemo(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthError("");
    setLoading(true);

    try {
      let res;
      if (isRegisterMode) {
        res = await api.register(email, password, name || "Passenger");
        toast.success("Account created successfully! Welcome to Cinema Taxi.");
      } else {
        res = await api.login(email, password);
        toast.success("Welcome back, Rider!");
      }
      handleClose();
      onSuccess?.(res.user);
      router.refresh();
    } catch (err: any) {
      setAuthError(err.message || "Authentication failed. Please check your credentials.");
      toast.error(err.message || "Authentication failed");
    } finally {
      setLoading(false);
    }
  };

  if (!mounted || !isOpen) return null;

  return ReactDOM.createPortal(
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm overflow-y-auto animate-fade-in">
      <div
        className="w-full max-w-sm bg-white dark:bg-midnight-card rounded-3xl border border-matinee-border dark:border-midnight-border p-6 sm:p-7 shadow-2xl relative my-auto animate-scale-in"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close Button */}
        <button
          onClick={handleClose}
          className="absolute top-4 right-4 p-1.5 rounded-full text-slate-400 hover:text-slate-600 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-midnight-elevated transition-colors"
        >
          <X className="w-4 h-4" />
        </button>

        {/* Modal Header */}
        <div className="flex items-center gap-3 mb-4">
          <CinemaTaxiLogo size={36} className="taxi-glow shrink-0" />
          <div>
            <h3 className="text-lg font-black text-slate-900 dark:text-white tracking-tight">
              {isRegisterMode ? "Register Passenger Fare" : "Passenger Sign In"}
            </h3>
            <p className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              Access your personalized watchlist and AI taste ride.
            </p>
          </div>
        </div>

        {/* Friendly Prompt Banner (e.g. from watchlist or protected action) */}
        {activeBanner && (
          <div className="mb-4 p-3 rounded-2xl bg-taxi/10 border border-taxi/30 text-slate-900 dark:text-taxi text-xs flex items-start gap-2.5">
            <Info className="w-4 h-4 text-taxi shrink-0 mt-0.5" />
            <span className="font-semibold leading-relaxed">{activeBanner}</span>
          </div>
        )}

        {/* 1-Click Demo Ride Highlight Button */}
        <button
          type="button"
          onClick={handleDemoRide}
          disabled={loadingDemo}
          className="w-full py-2.5 px-4 mb-4 rounded-xl bg-gradient-to-r from-taxi via-amber-400 to-amber-500 hover:from-amber-400 hover:to-amber-500 text-slate-950 font-black text-xs shadow-md taxi-glow flex items-center justify-center gap-2 transition-all active:scale-95 disabled:opacity-50"
        >
          <Sparkles className="w-4 h-4" />
          <span>{loadingDemo ? "Calibrating Demo Profile..." : "1-Click Demo Ride (Instant Test)"}</span>
        </button>

        <div className="relative my-4 text-center">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-matinee-border dark:border-midnight-border" />
          </div>
          <span className="relative px-3 bg-white dark:bg-midnight-card text-[11px] font-bold uppercase tracking-wider text-slate-400">
            or continue with credentials
          </span>
        </div>

        {/* Error message */}
        {authError && (
          <div className="mb-4 p-3 rounded-xl bg-cinema/10 border border-cinema/30 text-cinema text-xs flex items-start gap-2">
            <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
            <span className="font-medium leading-relaxed">{authError}</span>
          </div>
        )}

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-3.5">
          {isRegisterMode && (
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
                Your Name
              </label>
              <div className="relative">
                <UserIcon className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Neo Rider"
                  className="w-full pl-9 pr-3 py-2 text-xs font-medium rounded-xl border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="rider@cinemataxi.local"
                className="w-full pl-9 pr-3 py-2 text-xs font-medium rounded-xl border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full pl-9 pr-3 py-2 text-xs font-medium rounded-xl border border-matinee-border dark:border-midnight-border bg-slate-50 dark:bg-midnight-elevated text-slate-900 dark:text-white focus:outline-none focus:border-taxi"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 mt-2 bg-slate-900 hover:bg-slate-800 dark:bg-slate-100 dark:hover:bg-white text-white dark:text-slate-950 font-bold text-xs rounded-xl shadow-md transition-all active:scale-95 disabled:opacity-50"
          >
            {loading ? "Processing..." : isRegisterMode ? "Create Fare & Hop In" : "Hop In (Login)"}
          </button>
        </form>

        <div className="mt-4 pt-4 border-t border-matinee-border dark:border-midnight-border text-center">
          <button
            type="button"
            onClick={() => {
              setIsRegisterMode(!isRegisterMode);
              setAuthError("");
            }}
            className="text-xs font-semibold text-slate-500 dark:text-slate-400 hover:text-taxi transition-colors"
          >
            {isRegisterMode
              ? "Already have an account? Sign In"
              : "New passenger? Register for free"}
          </button>
        </div>
      </div>
    </div>,
    document.body
  );
}
