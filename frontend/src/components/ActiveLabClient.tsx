"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowDown,
  ArrowLeft,
  Award,
  CheckCircle2,
  Database,
  HelpCircle,
  Key,
  Lock,
  LockOpen,
  Mail,
  RefreshCw,
  Router,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Terminal,
  XCircle,
} from "lucide-react";
import { CyberLabEmblem } from "@/components/CyberShell";
import { LabBreachSandbox } from "@/components/LabBreachSandbox";
import { SegmentedProgress } from "@/components/SegmentedProgress";
import {
  ApiClientError,
  getLabDetail,
  resetLabSandbox,
  verifyLabPatch,
} from "@/lib/api-client";
import type {
  AnatomyCard,
  LabDetailResponse,
  LabSimulateResponse,
  LogEntry,
} from "@/types/api";

type LabTab = "what" | "how" | "defense" | "forensics";

function renderAnatomyIcon(icon: AnatomyCard["icon"]) {
  switch (icon) {
    case "database":
      return <Database className="w-4 h-4" />;
    case "terminal":
      return <Terminal className="w-4 h-4" />;
    case "mail":
      return <Mail className="w-4 h-4" />;
    case "key":
      return <Key className="w-4 h-4" />;
    case "router":
      return <Router className="w-4 h-4" />;
    case "shield":
      return <Shield className="w-4 h-4" />;
    default:
      return <LockOpen className="w-4 h-4" />;
  }
}

export function ActiveLabClient({ slug }: { slug: string }) {
  const [lab, setLab] = useState<LabDetailResponse | null>(null);
  const [error, setError] = useState<{ code: string; message: string } | null>(
    null,
  );
  const [activeTab, setActiveTab] = useState<LabTab>("what");
  const [payload, setPayload] = useState<Record<string, string>>({});
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [selectedPatchOption, setSelectedPatchOption] = useState<string>("");
  const [checkedIds, setCheckedIds] = useState<string[]>([]);
  const [verifyFeedback, setVerifyFeedback] = useState<{
    ok: boolean;
    message: string;
  } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        setError(null);
        const detail = await getLabDetail(slug);
        if (!active) return;
        setLab(detail);
        setPayload(detail.breach_section.default_payload);
        setLogs(detail.breach_section.initial_logs);
        setCheckedIds(
          detail.patch_section.checklist
            .filter((item) => item.default_checked)
            .map((item) => item.id),
        );
        setSelectedPatchOption(
          detail.patch_section.verification_options[0]?.id ?? "",
        );
      } catch (err) {
        if (!active) return;
        if (err instanceof ApiClientError) {
          setError({ code: err.code, message: err.message });
        } else {
          setError({
            code: "network_error",
            message:
              err instanceof Error ? err.message : "Failed to load lab.",
          });
        }
      }
    }
    void load();
    return () => {
      active = false;
    };
  }, [slug]);

  function handleSimulationResult(res: LabSimulateResponse) {
    setLogs((prev) => [...prev, ...res.logs]);
    setLab((prev) =>
      prev
        ? {
            ...prev,
            exploited: prev.exploited || res.exploited,
            progress_percent: res.progress_percent,
            nodes_completed: res.nodes_completed,
          }
        : prev,
    );
  }

  async function handleReset() {
    if (!lab || submitting) return;
    setSubmitting(true);
    try {
      const res = await resetLabSandbox(lab.slug);
      setPayload(lab.breach_section.default_payload);
      setLogs(res.logs);
      setVerifyFeedback(null);
      setLab((prev) =>
        prev
          ? {
              ...prev,
              progress_percent: res.progress_percent,
              nodes_completed: res.nodes_completed,
            }
          : prev,
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleVerifyPatch() {
    if (!lab || submitting) return;
    setSubmitting(true);
    try {
      const res = await verifyLabPatch(
        lab.slug,
        selectedPatchOption || null,
        checkedIds,
      );
      setVerifyFeedback({ ok: res.verified, message: res.message });
      if (res.verified) {
        setLab((prev) =>
          prev
            ? {
                ...prev,
                status: "completed",
                patched: true,
                progress_percent: res.progress_percent,
                nodes_completed: res.nodes_completed,
              }
            : prev,
        );
      } else {
        setActiveTab("defense");
      }
    } finally {
      setSubmitting(false);
    }
  }

  const tabs: { id: LabTab; label: string }[] = [
    { id: "what", label: "01. Vector" },
    { id: "how", label: "02. Breach" },
    { id: "defense", label: "03. Patch" },
    { id: "forensics", label: "04. Triage" },
  ];

  return (
    <div className="flex flex-col min-h-screen">
      {/* Stack Header */}
      <header className="fixed top-0 inset-x-0 z-50 bg-surface-container-lowest/85 backdrop-blur-xl border-b border-white/[0.06] shadow-[0_1px_12px_rgba(0,0,0,0.4)]">
        <div className="max-w-4xl mx-auto h-16 px-4 flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <Link
              href="/labs"
              aria-label="Abort Mission / Go Back"
              className="w-10 h-10 flex items-center justify-center rounded-lg bg-surface-container-low text-primary-fixed hover:bg-surface-container active:scale-95 transition-all"
            >
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <CyberLabEmblem />
            <div className="flex flex-col">
              <span className="font-mono text-[10px] uppercase tracking-widest text-on-surface-variant">
                ACTIVE_ROUTINE
              </span>
              <span className="font-[family-name:var(--font-display)] text-sm sm:text-base uppercase tracking-tight text-primary font-semibold truncate max-w-[180px] sm:max-w-xs">
                {lab ? lab.title : "Live Terminal Sandbox"}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <div className="hidden sm:flex items-center gap-1.5 text-tertiary-fixed-dim text-[10px] font-mono bg-surface-container-high px-2.5 py-1 rounded">
              <span className="inline-block w-1.5 h-1.5 rounded-full bg-tertiary-fixed-dim animate-pulse" />
              <span>LIVE</span>
            </div>
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-secondary-container/30 via-surface-container-high to-primary-container/30 ring-1 ring-primary-fixed/50 flex items-center justify-center font-mono text-[10px] font-bold text-primary-fixed">
              K09
            </div>
          </div>
        </div>
      </header>

      <main className="flex-1 w-full max-w-4xl mx-auto px-4 pt-20 pb-32 flex flex-col gap-5">
        {error ? (
          <section className="bg-[#161a23] border border-error/40 rounded-xl p-6 flex flex-col gap-3">
            <div className="flex items-center gap-2 text-error font-mono text-xs font-bold">
              {error.code === "lab_locked" ? (
                <Lock className="w-4 h-4" />
              ) : (
                <AlertTriangle className="w-4 h-4" />
              )}
              <span>
                {error.code === "lab_locked"
                  ? "CLEARANCE RESTRICTED"
                  : "SANDBOX ERROR"}
              </span>
            </div>
            <p className="text-sm text-on-surface">{error.message}</p>
            <Link
              href="/labs"
              className="self-start px-4 py-2 rounded bg-primary-container text-on-primary-fixed font-mono text-xs font-bold uppercase"
            >
              RETURN TO LAB CATALOG
            </Link>
          </section>
        ) : !lab ? (
          <div className="flex flex-col gap-4 animate-pulse">
            <div className="h-44 rounded-xl bg-[#161a23]" />
            <div className="h-12 rounded-xl bg-[#161a23]" />
            <div className="h-64 rounded-xl bg-[#161a23]" />
          </div>
        ) : (
          <>
            {/* Mission Meta Bar */}
            <section className="flex flex-col gap-4 bg-[#161a23]/90 border border-[#262b38] rounded-xl p-5 shadow-lg backdrop-blur-sm">
              <div className="flex items-center justify-between gap-2 flex-wrap">
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-1 bg-primary-container text-on-primary-fixed font-mono text-[10px] uppercase rounded font-bold tracking-wider">
                    {lab.code.replace("_", " // ")}
                  </span>
                  <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-widest">
                    {`CVE-SIM // ${lab.vector_code}`}
                  </span>
                </div>
                <div className="flex items-center gap-2 px-3 py-1 bg-[#10131a] border border-[#262b38] text-tertiary-fixed-dim font-mono text-[10px] rounded-full">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-tertiary-fixed-dim opacity-75" />
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-tertiary-fixed-dim" />
                  </span>
                  <span className="tracking-wide">SANDBOX ONLINE</span>
                </div>
              </div>

              <div className="flex flex-col gap-1.5">
                <h1 className="font-[family-name:var(--font-display)] text-xl sm:text-2xl leading-tight text-primary uppercase tracking-tight font-bold">
                  {lab.title}
                </h1>
                <p className="text-xs text-on-surface-variant flex items-center gap-1.5 flex-wrap">
                  <span>Target Node:</span>
                  <span className="font-mono text-secondary-fixed bg-surface-container-lowest px-1.5 py-0.5 rounded border border-[#262b38]">
                    {lab.target_node}
                  </span>
                  <span>•</span>
                  <span>{lab.target_port}</span>
                </p>
              </div>

              <div className="pt-1 flex flex-col gap-2">
                <div className="flex justify-between items-center font-mono text-[10px] text-on-surface-variant">
                  <span className="text-primary-fixed uppercase tracking-wider font-semibold flex items-center gap-1.5">
                    <span className="inline-block w-1.5 h-1.5 rounded-full bg-primary-fixed animate-ping" />
                    {lab.phase_label}
                  </span>
                  <span className="font-mono text-primary-fixed font-semibold">
                    {`PROGRESS: ${lab.progress_percent}%`}
                  </span>
                </div>
                <SegmentedProgress
                  totalSegments={4}
                  filledSegments={Math.max(
                    1,
                    Math.round((lab.progress_percent / 100) * 4),
                  )}
                />
              </div>
            </section>

            {/* 4 Interactive Mission Tabs */}
            <nav
              aria-label="Sandbox Stages"
              className="grid grid-cols-4 gap-1.5 p-1.5 bg-[#161a23]/90 border border-[#262b38] rounded-xl"
            >
              {tabs.map((tab) => {
                const active = activeTab === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    className={`py-2 px-1.5 text-center font-mono text-[10px] sm:text-xs uppercase rounded-lg transition-all ${
                      active
                        ? "bg-[#272a32] text-primary-fixed font-bold shadow-sm"
                        : "text-on-surface-variant hover:text-primary hover:bg-[#1d212c]"
                    }`}
                  >
                    {tab.label}
                  </button>
                );
              })}
            </nav>

            {/* TAB 01: VECTOR */}
            {activeTab === "what" && (
              <section className="flex flex-col gap-5">
                <div className="bg-[#161a23] border border-[#262b38] rounded-xl p-5 flex flex-col gap-4 shadow-lg">
                  <div className="flex items-center gap-2 text-primary-fixed">
                    <HelpCircle className="w-5 h-5" />
                    <h2 className="font-[family-name:var(--font-display)] text-base uppercase tracking-tight text-primary font-bold">
                      {lab.vector_section.heading}
                    </h2>
                  </div>
                  <p className="text-sm text-on-surface leading-relaxed">
                    {lab.vector_section.overview}
                  </p>

                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
                    {lab.vector_section.anatomy_cards.map((card) => (
                      <div
                        key={card.title}
                        className="bg-[#10131a] border border-[#262b38] p-4 rounded-lg flex flex-col gap-2"
                      >
                        <span
                          className={`font-mono text-[11px] uppercase font-bold flex items-center gap-1.5 ${
                            card.tone === "error"
                              ? "text-error"
                              : card.tone === "cyan"
                                ? "text-secondary-fixed"
                                : card.tone === "green"
                                  ? "text-tertiary-fixed-dim"
                                  : "text-primary-fixed"
                          }`}
                        >
                          {renderAnatomyIcon(card.icon)}
                          <span>{card.title}</span>
                        </span>
                        <p className="text-xs text-on-surface-variant leading-relaxed">
                          {card.description}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="bg-[#161a23] border border-[#262b38] rounded-xl p-5 flex flex-col gap-4 shadow-lg">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-[11px] text-on-surface-variant uppercase tracking-wider font-semibold">
                      {"// EXPLOIT TOPOLOGY VISUALIZER"}
                    </span>
                    <span className="font-mono text-[10px] text-primary-fixed uppercase tracking-wider px-2 py-0.5 bg-primary-fixed/10 rounded border border-primary-fixed/20">
                      INTERACTIVE TRACE
                    </span>
                  </div>

                  <div className="bg-[#10131a] border border-[#262b38] p-4 rounded-lg flex flex-col gap-3">
                    {lab.vector_section.topology_steps.map((step, idx) => (
                      <div key={step.label} className="flex flex-col gap-3">
                        <div
                          className={`flex items-center justify-between gap-2 text-xs font-mono p-3 rounded border flex-wrap ${
                            step.tone === "error"
                              ? "bg-error-container/20 border-error/40 text-error"
                              : "bg-[#191b23] border-[#272a32] text-on-surface"
                          }`}
                        >
                          <span className="font-sans font-medium">
                            {step.label}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-surface-container-lowest/80 border border-white/[0.06]">
                            {step.value}
                          </span>
                        </div>
                        {idx <
                          lab.vector_section.topology_steps.length - 1 && (
                          <div className="flex justify-center">
                            <ArrowDown className="w-4 h-4 text-primary-fixed animate-bounce" />
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </section>
            )}

            {/* TAB 02: BREACH */}
            {activeTab === "how" && (
              <LabBreachSandbox
                slug={lab.slug}
                breachSection={lab.breach_section}
                logs={logs}
                payload={payload}
                onPayloadChange={setPayload}
                onSimulationResult={handleSimulationResult}
              />
            )}

            {/* TAB 03: PATCH */}
            {activeTab === "defense" && (
              <section className="bg-surface-container-low border border-white/[0.08] rounded-xl p-5 flex flex-col gap-5">
                <div className="flex items-center gap-2 text-primary-fixed">
                  <ShieldCheck className="w-5 h-5" />
                  <h2 className="font-[family-name:var(--font-display)] text-base uppercase text-primary font-bold">
                    {lab.patch_section.heading}
                  </h2>
                </div>
                <p className="text-sm text-on-surface leading-relaxed">
                  {lab.patch_section.summary}
                </p>

                <div className="flex flex-col gap-3">
                  <div className="bg-surface-container-lowest border border-error/25 p-4 rounded-lg flex flex-col gap-2">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-[11px] text-error uppercase font-bold flex items-center gap-1.5">
                        <XCircle className="w-4 h-4" />
                        <span>{lab.patch_section.insecure_label}</span>
                      </span>
                      <span className="font-mono text-[10px] text-on-surface-variant">
                        {lab.patch_section.insecure_lang}
                      </span>
                    </div>
                    <pre className="bg-surface-container p-3 rounded font-mono text-xs text-error overflow-x-auto whitespace-pre-wrap">
                      {lab.patch_section.insecure_code}
                    </pre>
                  </div>

                  <div className="bg-surface-container-lowest border border-tertiary-fixed-dim/25 p-4 rounded-lg flex flex-col gap-2">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-[11px] text-tertiary-fixed-dim uppercase font-bold flex items-center gap-1.5">
                        <CheckCircle2 className="w-4 h-4" />
                        <span>{lab.patch_section.secure_label}</span>
                      </span>
                      <span className="font-mono text-[10px] text-on-surface-variant">
                        {lab.patch_section.secure_lang}
                      </span>
                    </div>
                    <pre className="bg-surface-container p-3 rounded font-mono text-xs text-tertiary-fixed-dim overflow-x-auto whitespace-pre-wrap">
                      {lab.patch_section.secure_code}
                    </pre>
                  </div>
                </div>

                {/* Interactive Patch Selector */}
                <div className="flex flex-col gap-2 pt-1">
                  <span className="font-mono text-[10px] text-primary-fixed uppercase tracking-wider font-bold">
                    {`// REMEDIATION VERIFICATION: ${lab.patch_section.verification_prompt}`}
                  </span>
                  <div className="space-y-2">
                    {lab.patch_section.verification_options.map((opt) => (
                      <label
                        key={opt.id}
                        className={`flex items-start gap-3 p-3 rounded-lg border cursor-pointer transition-colors ${
                          selectedPatchOption === opt.id
                            ? "bg-surface-container-high border-primary-fixed/60"
                            : "bg-surface-container border-white/[0.06] hover:border-white/20"
                        }`}
                      >
                        <input
                          type="radio"
                          name="patch-option"
                          checked={selectedPatchOption === opt.id}
                          onChange={() => setSelectedPatchOption(opt.id)}
                          className="mt-1 accent-primary-container w-4 h-4"
                        />
                        <div className="flex flex-col">
                          <span className="font-[family-name:var(--font-display)] text-sm text-primary font-semibold">
                            {opt.label}
                          </span>
                          <span className="text-xs text-on-surface-variant">
                            {opt.description}
                          </span>
                        </div>
                      </label>
                    ))}
                  </div>
                </div>

                {/* Defense Checklist */}
                <div className="flex flex-col gap-2 pt-1">
                  <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-wider">
                    {"// DEFENSE IN DEPTH CHECKLIST"}
                  </span>
                  {lab.patch_section.checklist.map((item) => {
                    const checked = checkedIds.includes(item.id);
                    return (
                      <label
                        key={item.id}
                        className="flex items-start gap-3 p-3 bg-surface-container rounded-lg cursor-pointer"
                      >
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={(e) =>
                            setCheckedIds((prev) =>
                              e.target.checked
                                ? [...prev, item.id]
                                : prev.filter((id) => id !== item.id),
                            )
                          }
                          className="mt-1 accent-primary-container w-4 h-4"
                        />
                        <div className="flex flex-col">
                          <span className="font-[family-name:var(--font-display)] text-sm text-primary font-semibold">
                            {item.title}
                          </span>
                          <span className="text-xs text-on-surface-variant">
                            {item.description}
                          </span>
                        </div>
                      </label>
                    );
                  })}
                </div>
              </section>
            )}

            {/* TAB 04: TRIAGE */}
            {activeTab === "forensics" && (
              <section className="bg-surface-container-low border border-white/[0.08] rounded-xl p-5 flex flex-col gap-4">
                <div className="flex items-center gap-2 text-primary-fixed">
                  <ShieldAlert className="w-5 h-5" />
                  <h2 className="font-[family-name:var(--font-display)] text-base uppercase text-primary font-bold">
                    {lab.triage_section.heading}
                  </h2>
                </div>
                <p className="text-sm text-on-surface leading-relaxed">
                  {lab.triage_section.summary}
                </p>

                <div className="flex flex-col gap-3">
                  {lab.triage_section.steps.map((step) => (
                    <div
                      key={step.step_label}
                      className="bg-surface-container-lowest border border-white/[0.06] p-4 rounded-lg flex flex-col gap-1.5"
                    >
                      <div className="flex items-center justify-between font-mono text-xs">
                        <span
                          className={`font-bold ${
                            step.tone === "error"
                              ? "text-error"
                              : step.tone === "cyan"
                                ? "text-secondary-fixed"
                                : step.tone === "green"
                                  ? "text-tertiary-fixed-dim"
                                  : "text-primary-fixed"
                          }`}
                        >
                          {step.step_label}
                        </span>
                        <span className="text-on-surface-variant">
                          {step.tag}
                        </span>
                      </div>
                      <p className="text-xs text-on-surface-variant">
                        {step.description}
                      </p>
                      {step.command && (
                        <div className="bg-surface-container p-2.5 rounded font-mono text-xs text-primary-fixed overflow-x-auto">
                          {step.command}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </section>
            )}
          </>
        )}
      </main>

      {/* Sticky Action Command Deck */}
      {lab && (
        <div className="fixed bottom-0 inset-x-0 p-3.5 bg-[#10131a]/95 border-t border-[#262b38] backdrop-blur-xl z-40">
          <div className="max-w-4xl mx-auto flex flex-col gap-2">
            {verifyFeedback && (
              <div
                className={`font-mono text-xs px-3 py-1.5 rounded border ${
                  verifyFeedback.ok
                    ? "bg-tertiary-container/15 border-tertiary-fixed/40 text-tertiary-fixed"
                    : "bg-error-container/25 border-error/40 text-error"
                }`}
              >
                {verifyFeedback.message}
              </div>
            )}
            <div className="flex items-center justify-between gap-3">
              <button
                type="button"
                disabled={submitting}
                onClick={() => void handleReset()}
                className="py-3 px-4 bg-[#191b23] border border-[#272a32] text-on-surface font-mono text-xs uppercase tracking-wider rounded-xl hover:bg-[#272a32] hover:text-white active:scale-95 transition-all flex items-center gap-2"
              >
                <RefreshCw className="w-4 h-4" />
                <span>Reset</span>
              </button>

              <button
                type="button"
                disabled={submitting}
                onClick={() => void handleVerifyPatch()}
                className={`flex-1 py-3 px-4 font-[family-name:var(--font-display)] text-sm sm:text-base uppercase tracking-wider rounded-xl font-bold active:scale-[0.98] transition-all flex items-center justify-center gap-2 ${
                  lab.status === "completed"
                    ? "bg-tertiary-container text-on-tertiary-container shadow-[0_0_20px_rgba(107,255,131,0.35)]"
                    : "bg-primary-container text-on-primary-fixed hover:brightness-110 shadow-[0_0_20px_rgba(195,244,0,0.4)]"
                }`}
              >
                {lab.status === "completed" ? (
                  <>
                    <CheckCircle2 className="w-5 h-5" />
                    <span>{`MODULE COMPLETED // ${lab.xp} XP RECORDED`}</span>
                  </>
                ) : (
                  <>
                    <Award className="w-5 h-5" />
                    <span>{`VERIFY PATCH (+${lab.xp} XP)`}</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
