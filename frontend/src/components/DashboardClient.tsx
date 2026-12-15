"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  CheckCheck,
  Flame,
  ReceiptText,
  Terminal,
  Timer,
  Zap,
} from "lucide-react";
import { CyberShell } from "@/components/CyberShell";
import { NodeTelemetryVisual } from "@/components/NodeTelemetryVisual";
import { SegmentedProgress } from "@/components/SegmentedProgress";
import { getDashboard, toggleDailyMission } from "@/lib/api-client";
import type { DashboardResponse } from "@/types/api";

const ACCENT_STYLES = {
  volt: {
    text: "text-primary-fixed",
    bar: "bg-primary-fixed shadow-[0_0_6px_#c3f400]",
  },
  green: {
    text: "text-tertiary-fixed-dim",
    bar: "bg-tertiary-fixed-dim shadow-[0_0_6px_#00e55b]",
  },
  cyan: {
    text: "text-secondary-container",
    bar: "bg-secondary-container shadow-[0_0_6px_#00eefc]",
  },
  "cyan-soft": {
    text: "text-secondary-fixed",
    bar: "bg-secondary-fixed",
  },
  crimson: {
    text: "text-error",
    bar: "bg-error",
  },
} as const;

export function DashboardClient() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [toggling, setToggling] = useState(false);

  async function reloadDashboard() {
    setError(null);
    try {
      const res = await getDashboard();
      setData(res);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to reach WebWarden backend API.",
      );
    }
  }

  useEffect(() => {
    let active = true;
    void getDashboard()
      .then((res) => {
        if (active) {
          setError(null);
          setData(res);
        }
      })
      .catch((err) => {
        if (active) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to reach WebWarden backend API.",
          );
        }
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleToggleMission() {
    if (!data || toggling) return;
    setToggling(true);
    try {
      const updated = await toggleDailyMission();
      setData((prev) =>
        prev
          ? {
              ...prev,
              agent: updated.agent,
              daily_protocol: {
                ...prev.daily_protocol,
                accepted: updated.accepted,
              },
            }
          : prev,
      );
    } finally {
      setToggling(false);
    }
  }

  return (
    <CyberShell agentLevel={data?.agent.level ?? 7}>
      {error ? (
        <div className="bg-error-container/20 border border-error/40 rounded-xl p-5 flex flex-col gap-3">
          <div className="flex items-center gap-2 text-error font-mono text-xs font-bold">
            <AlertTriangle className="w-4 h-4" />
            <span>BACKEND TELEMETRY OFFLINE</span>
          </div>
          <p className="text-xs text-on-surface-variant">{error}</p>
          <button
            type="button"
            onClick={() => void reloadDashboard()}
            className="self-start px-3 py-1.5 rounded bg-primary-container text-on-primary-fixed font-mono text-xs font-bold uppercase"
          >
            RETRY CONNECTION
          </button>
        </div>
      ) : !data ? (
        <div className="flex flex-col gap-4 animate-pulse">
          <div className="h-44 rounded-lg bg-surface-container-low border border-white/[0.06]" />
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
            <div className="h-24 rounded-lg bg-surface-container" />
            <div className="h-24 rounded-lg bg-surface-container" />
            <div className="h-24 rounded-lg bg-surface-container" />
            <div className="h-24 rounded-lg bg-surface-container" />
          </div>
        </div>
      ) : (
        <div className="flex flex-col w-full gap-4">
          {/* Top Operational Banner */}
          <section className="relative bg-surface-container-low border border-white/[0.07] p-4 md:p-5 rounded-lg overflow-hidden shadow-lg">
            <div className="absolute -top-12 -right-12 w-36 h-36 bg-primary-container/10 rounded-full blur-2xl pointer-events-none" />
            <div className="flex items-center justify-between gap-2 mb-1.5">
              <div className="flex items-center gap-1.5">
                <span className="inline-block w-2 h-2 rounded-full bg-primary-container shadow-[0_0_8px_#c3f400]" />
                <span className="font-mono text-[10px] uppercase tracking-widest text-primary-fixed font-semibold">
                  SYS_DECK // K09-OPR
                </span>
              </div>
              <span className="font-mono text-[10px] text-on-surface-variant tracking-wider">
                LAT: 35.68 // UTC+0
              </span>
            </div>

            <div className="flex flex-col gap-0.5">
              <h1 className="font-[family-name:var(--font-display)] text-[28px] md:text-4xl leading-tight text-primary tracking-tight font-bold uppercase">
                {`WELCOME BACK, ${data.agent.callsign}`}
              </h1>
              <p className="font-mono text-xs text-secondary-container tracking-wider uppercase font-medium">
                {`LEVEL ${String(data.agent.level).padStart(2, "0")} // ${data.agent.rank_title}`}
              </p>
            </div>

            <div className="mt-3 bg-surface-container p-2.5 rounded-lg flex flex-col gap-1.5 border border-white/[0.05]">
              <div className="flex items-center justify-between font-mono text-[10px]">
                <span className="text-on-surface tracking-wider">
                  {`XP TO LEVEL ${String(data.agent.level + 1).padStart(2, "0")}`}
                </span>
                <span className="text-primary-fixed font-bold tracking-wider">
                  {`${data.agent.level_progress_percent}% // ${data.agent.level_xp.toLocaleString()} / ${data.agent.level_xp_target.toLocaleString()} XP`}
                </span>
              </div>
              <div className="w-full h-2 bg-surface-container-lowest rounded-full overflow-hidden flex gap-0.5 p-0.5">
                <div
                  className="h-full bg-primary-fixed shadow-[0_0_10px_#c3f400] rounded-l transition-all"
                  style={{ width: `${data.agent.level_progress_percent}%` }}
                />
                <div className="h-full bg-surface-variant flex-1 rounded-r opacity-50" />
              </div>
            </div>
          </section>

          {/* Tactical Stats Grid */}
          <section className="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
            <div className="bg-surface-container border border-white/[0.07] p-3 rounded-lg flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-8 h-8 bg-surface-container-high rounded-bl-lg flex items-center justify-center text-primary-fixed">
                <Zap className="w-4 h-4" />
              </div>
              <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                {"// XP EARNED"}
              </span>
              <div className="mt-2">
                <div className="font-[family-name:var(--font-display)] text-xl text-primary font-bold tracking-tight">
                  {data.agent.xp.toLocaleString()}
                </div>
                <span className="font-mono text-[10px] text-tertiary-fixed-dim font-bold tracking-wider">
                  {`+${data.agent.xp_today} TODAY`}
                </span>
              </div>
            </div>

            <div className="bg-surface-container border border-white/[0.07] p-3 rounded-lg flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-8 h-8 bg-surface-container-high rounded-bl-lg flex items-center justify-center text-secondary-container">
                <Terminal className="w-4 h-4" />
              </div>
              <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                {"// LABS CLEARED"}
              </span>
              <div className="mt-2">
                <div className="font-[family-name:var(--font-display)] text-xl text-primary font-bold tracking-tight">
                  {data.agent.labs_cleared}{" "}
                  <span className="text-on-surface-variant text-sm font-normal">
                    {`/ ${data.agent.labs_total}`}
                  </span>
                </div>
                <span className="font-mono text-[10px] text-secondary-container tracking-wider">
                  {`${Math.round((data.agent.labs_cleared / data.agent.labs_total) * 100)}% COMPLETE`}
                </span>
              </div>
            </div>

            <div className="bg-surface-container border border-white/[0.07] p-3 rounded-lg flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-8 h-8 bg-surface-container-high rounded-bl-lg flex items-center justify-center text-tertiary-fixed-dim">
                <CheckCheck className="w-4 h-4" />
              </div>
              <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                {"// ACCURACY RATE"}
              </span>
              <div className="mt-2">
                <div className="font-[family-name:var(--font-display)] text-xl text-primary font-bold tracking-tight">
                  {`${data.agent.accuracy_rate}%`}
                </div>
                <span className="font-mono text-[10px] text-tertiary-fixed-dim tracking-wider">
                  HIGH PRECISION
                </span>
              </div>
            </div>

            <div className="bg-surface-container border border-white/[0.07] p-3 rounded-lg flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 w-8 h-8 bg-surface-container-high rounded-bl-lg flex items-center justify-center text-primary-fixed">
                <Flame className="w-4 h-4" />
              </div>
              <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                {"// STREAK"}
              </span>
              <div className="mt-2">
                <div className="font-[family-name:var(--font-display)] text-xl text-primary font-bold tracking-tight">
                  {`${data.agent.streak_days} DAYS`}
                </div>
                <span className="font-mono text-[10px] text-primary-fixed tracking-wider">
                  FIREWALL ACTIVE
                </span>
              </div>
            </div>
          </section>

          {/* Live Target & Daily Protocol */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <section className="bg-surface-container-high border border-white/[0.08] p-4 rounded-lg shadow-md flex flex-col justify-between gap-3">
              <div className="flex flex-col gap-3">
                <div className="flex items-center justify-between">
                  <span className="px-2 py-0.5 rounded bg-error-container text-error font-mono text-[10px] tracking-widest font-bold animate-pulse">
                    [● LIVE TARGET]
                  </span>
                  <span className="font-mono text-[10px] text-on-surface-variant">
                    {`LAB_REF: ${data.active_target.lab_ref}`}
                  </span>
                </div>
                <div className="flex flex-col gap-1">
                  <span className="font-mono text-xs text-primary-fixed tracking-wider font-semibold">
                    {`IN PROGRESS: ${data.active_target.title}`}
                  </span>
                  <p className="text-xs text-on-surface">
                    {`Module: ${data.active_target.module_subtitle}`}
                  </p>
                </div>
                <div className="flex flex-col gap-1.5 bg-surface-container-lowest p-2.5 rounded border border-white/[0.05]">
                  <div className="flex justify-between items-center font-mono text-[10px]">
                    <span className="text-on-surface-variant">
                      SIMULATION COMPLETION
                    </span>
                    <span className="text-primary-fixed font-bold">
                      {`${data.active_target.progress_percent}%`}
                    </span>
                  </div>
                  <SegmentedProgress
                    totalSegments={5}
                    filledSegments={Math.max(
                      1,
                      Math.round((data.active_target.progress_percent / 100) * 5),
                    )}
                  />
                </div>
              </div>

              <Link
                href={`/labs/${data.active_target.slug}`}
                className="w-full py-3 px-4 rounded bg-primary-container text-on-primary-fixed font-[family-name:var(--font-display)] text-base uppercase tracking-wider font-bold flex items-center justify-center gap-2 hover:brightness-110 shadow-[0_0_16px_rgba(195,244,0,0.3)] active:scale-[0.98] transition-all"
              >
                <span>RESUME SIMULATION</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </section>

            <section className="bg-surface-container border border-white/[0.07] p-4 rounded-lg flex flex-col justify-between gap-3 shadow-sm">
              <div className="flex flex-col gap-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-1.5">
                    <Timer className="w-4 h-4 text-secondary-container" />
                    <span className="font-mono text-[10px] text-secondary-container tracking-widest font-bold">
                      DAILY PROTOCOL
                    </span>
                  </div>
                  <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-surface-container-highest text-on-surface font-bold tracking-widest">
                    {`EXPIRES: ${data.daily_protocol.expires_in}`}
                  </span>
                </div>

                <div className="flex flex-col gap-1">
                  <h2 className="font-[family-name:var(--font-display)] text-base text-primary font-semibold">
                    {data.daily_protocol.title}
                  </h2>
                  <p className="text-xs text-on-surface-variant leading-relaxed">
                    {data.daily_protocol.description}
                  </p>
                </div>

                <div className="flex items-center justify-between bg-surface-container-lowest p-2.5 rounded border border-white/[0.05]">
                  <div className="flex items-center gap-2">
                    <Award className="w-4 h-4 text-primary-fixed" />
                    <span className="font-mono text-[10px] text-on-surface tracking-wider">
                      {`REWARD: +${data.daily_protocol.reward_xp} XP`}
                    </span>
                  </div>
                  <span className="font-mono text-[10px] text-secondary-fixed tracking-wider uppercase">
                    {`BADGE: ${data.daily_protocol.badge_name}`}
                  </span>
                </div>
              </div>

              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={toggling}
                  onClick={() => void handleToggleMission()}
                  className={`flex-1 py-2.5 px-3 rounded active:scale-[0.98] transition-all font-mono text-xs uppercase tracking-wider font-bold flex items-center justify-center gap-1.5 ${
                    data.daily_protocol.accepted
                      ? "bg-primary-container text-on-primary-fixed shadow-[0_0_12px_rgba(195,244,0,0.25)]"
                      : "bg-surface-container-highest text-primary-fixed hover:bg-surface-bright"
                  }`}
                >
                  <Terminal className="w-4 h-4" />
                  <span>
                    {data.daily_protocol.accepted
                      ? "[MISSION ENGAGED - ACTIVE]"
                      : "[ACCEPT MISSION]"}
                  </span>
                </button>
                {data.daily_protocol.accepted && (
                  <Link
                    href={`/labs/${data.daily_protocol.target_slug}`}
                    className="px-3 py-2.5 rounded bg-surface-container-highest border border-primary-fixed/40 text-primary-fixed font-mono text-xs uppercase tracking-wider font-bold flex items-center gap-1 hover:bg-primary-container hover:text-on-primary-fixed transition-colors"
                  >
                    <span>OPEN</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </Link>
                )}
              </div>
            </section>
          </div>

          {/* Capability Matrix & Node Telemetry */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <section className="bg-surface-container border border-white/[0.07] p-4 rounded-lg flex flex-col gap-3 shadow-sm">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                  {"// COMBAT CAPABILITY MATRIX"}
                </span>
                <span className="font-mono text-[10px] text-primary-fixed font-semibold">
                  DIAGNOSTIC 07
                </span>
              </div>

              <div className="flex flex-col gap-3 mt-1">
                {data.capabilities.map((metric) => {
                  const style = ACCENT_STYLES[metric.accent];
                  return (
                    <div key={metric.label} className="flex flex-col gap-1">
                      <div className="flex justify-between font-mono text-[11px]">
                        <span className="text-on-surface">{metric.label}</span>
                        <span className={`${style.text} font-bold`}>
                          {metric.percent}%
                        </span>
                      </div>
                      <div className="w-full h-1.5 bg-surface-container-lowest rounded-full overflow-hidden">
                        <div
                          className={`h-full ${style.bar} rounded-full transition-all`}
                          style={{ width: `${metric.percent}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            <section className="bg-surface-container-low border border-white/[0.07] p-4 rounded-lg flex flex-col gap-3 relative overflow-hidden shadow-sm">
              <div className="flex items-center justify-between font-mono text-[10px] text-on-surface-variant">
                <span>{"NODE_TELEMETRY // LIVE VECTORS"}</span>
                <span className="text-tertiary-fixed-dim font-semibold">
                  SANDBOX_ONLINE
                </span>
              </div>
              <NodeTelemetryVisual label="PORT: 8080 // PROXY ENGAGED" />
            </section>
          </div>

          {/* Recent Events Feed */}
          <section className="bg-surface-container border border-white/[0.07] p-4 rounded-lg flex flex-col gap-3 shadow-sm">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5">
                <ReceiptText className="w-4 h-4 text-primary-fixed" />
                <span className="font-mono text-xs text-on-surface tracking-widest font-bold uppercase">
                  RECENT EVENTS
                </span>
              </div>
              <span className="font-mono text-[10px] text-tertiary-fixed-dim font-bold">
                [SYNCED]
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5 font-mono text-xs">
              {data.recent_events.map((evt) => (
                <div
                  key={evt.id}
                  className="p-3 rounded bg-surface-container-low border border-white/[0.05] flex flex-col gap-1.5"
                >
                  <div className="flex justify-between items-center">
                    <span
                      className={
                        evt.timestamp.includes("UTC")
                          ? "text-tertiary-fixed-dim font-bold text-[10px]"
                          : "text-on-surface-variant font-bold text-[10px]"
                      }
                    >
                      {evt.timestamp}
                    </span>
                    <span
                      className={`bg-surface-container px-1.5 py-0.5 rounded text-[10px] ${
                        evt.badge_tone === "cyan"
                          ? "text-secondary-container"
                          : "text-primary-fixed"
                      }`}
                    >
                      {evt.badge}
                    </span>
                  </div>
                  <p className="font-sans text-xs text-on-surface leading-relaxed">
                    {evt.description}
                  </p>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </CyberShell>
  );
}
