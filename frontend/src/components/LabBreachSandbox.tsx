"use client";

import { useState } from "react";
import {
  AlertTriangle,
  Key,
  Mail,
  Rocket,
  Router,
  ShieldAlert,
  ShieldCheck,
  Terminal,
  Wand2,
  Zap,
} from "lucide-react";
import { simulateLab } from "@/lib/api-client";
import type {
  BreachSection,
  LabSimulateResponse,
  LogEntry,
} from "@/types/api";

interface LabBreachSandboxProps {
  slug: string;
  breachSection: BreachSection;
  logs: LogEntry[];
  payload: Record<string, string>;
  onPayloadChange: (next: Record<string, string>) => void;
  onSimulationResult: (res: LabSimulateResponse) => void;
}

interface PacketFramePreview {
  frame: string;
  protocol: string;
  src: string;
  dst: string;
  summary: string;
  payload: string;
  malicious: boolean;
}

export function LabBreachSandbox({
  slug,
  breachSection,
  logs,
  payload,
  onPayloadChange,
  onSimulationResult,
}: LabBreachSandboxProps) {
  const [running, setRunning] = useState(false);
  const [lastResult, setLastResult] = useState<LabSimulateResponse | null>(
    null,
  );

  function setField(key: string, value: string) {
    onPayloadChange({ ...payload, [key]: value });
  }

  async function runSimulation(overridePayload?: Record<string, string>) {
    if (running) return;
    setRunning(true);
    try {
      const res = await simulateLab(slug, overridePayload ?? payload);
      setLastResult(res);
      onSimulationResult(res);
    } finally {
      setRunning(false);
    }
  }

  const kind = breachSection.sandbox_kind;
  const preview = (lastResult?.preview ?? {}) as Record<string, unknown>;

  return (
    <section className="bg-surface-container-low border border-white/[0.08] rounded-xl p-5 flex flex-col gap-5">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-2">
          <Zap className="w-5 h-5 text-primary-fixed" />
          <h2 className="font-[family-name:var(--font-display)] text-base uppercase text-primary font-bold">
            {breachSection.heading}
          </h2>
        </div>
        <span className="font-mono text-[10px] text-tertiary-fixed-dim bg-surface-container px-2.5 py-1 rounded">
          {breachSection.environment_label}
        </span>
      </div>

      {/* Preset Selector Bar */}
      <div className="bg-surface-container-lowest border border-white/[0.06] p-4 rounded-lg flex flex-col gap-3">
        <div className="flex justify-between items-center text-on-surface-variant font-mono text-[10px] flex-wrap gap-2">
          <span>{`TARGET INTERFACE: ${breachSection.target_endpoint}`}</span>
          <div className="flex items-center gap-1.5 flex-wrap">
            <Wand2 className="w-3.5 h-3.5 text-primary-fixed" />
            {breachSection.presets.map((preset) => (
              <button
                key={preset.id}
                type="button"
                onClick={() => onPayloadChange(preset.payload)}
                className="px-2 py-0.5 rounded bg-surface-container-high text-primary-fixed hover:bg-primary-container hover:text-on-primary-fixed transition-colors"
              >
                {preset.label}
              </button>
            ))}
          </div>
        </div>

        {/* Lab-specific interactive form */}
        {kind === "sqli" && (
          <>
            <div className="flex flex-col gap-1">
              <label
                htmlFor="sqli-user"
                className="font-mono text-[10px] uppercase text-on-surface-variant"
              >
                User Parameter
              </label>
              <input
                id="sqli-user"
                type="text"
                value={payload.username ?? ""}
                onChange={(e) => setField("username", e.target.value)}
                placeholder="Enter username payload..."
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label
                htmlFor="sqli-pass"
                className="font-mono text-[10px] uppercase text-on-surface-variant"
              >
                Password Parameter
              </label>
              <input
                id="sqli-pass"
                type="text"
                value={payload.password ?? ""}
                onChange={(e) => setField("password", e.target.value)}
                placeholder="Enter password..."
                className="w-full bg-surface-container px-3 py-2 rounded text-on-surface-variant font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
          </>
        )}

        {kind === "phishing" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                From Header
              </label>
              <input
                type="text"
                value={payload.from_header ?? ""}
                onChange={(e) => setField("from_header", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Return-Path Envelope
              </label>
              <input
                type="text"
                value={payload.return_path ?? ""}
                onChange={(e) => setField("return_path", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                SPF Result
              </label>
              <select
                value={payload.spf_result ?? "fail"}
                onChange={(e) => setField("spf_result", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              >
                <option value="fail">fail</option>
                <option value="softfail">softfail</option>
                <option value="pass">pass</option>
              </select>
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                DKIM Result
              </label>
              <select
                value={payload.dkim_result ?? "fail (key revoked)"}
                onChange={(e) => setField("dkim_result", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              >
                <option value="fail (key revoked)">fail (key revoked)</option>
                <option value="none">none</option>
                <option value="pass">pass</option>
              </select>
            </div>
            <div className="sm:col-span-2 flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Embedded Link URL
              </label>
              <input
                type="text"
                value={payload.link_url ?? ""}
                onChange={(e) => setField("link_url", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-secondary-fixed font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
          </div>
        )}

        {kind === "hash_cracking" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Digest Algorithm
              </label>
              <select
                value={payload.algorithm ?? "md5"}
                onChange={(e) => setField("algorithm", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              >
                <option value="md5">MD5 (Unsalted Fast Hash)</option>
                <option value="sha256">SHA-256 (Unsalted)</option>
                <option value="bcrypt">bcrypt ($2y$12$ Adaptive)</option>
              </select>
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Candidate Password / Wordlist Guess
              </label>
              <input
                type="text"
                value={payload.candidate_password ?? ""}
                onChange={(e) => setField("candidate_password", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="sm:col-span-2 flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Target Leaked Digest
              </label>
              <input
                type="text"
                value={payload.target_hash ?? ""}
                onChange={(e) => setField("target_hash", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-secondary-fixed font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
          </div>
        )}

        {kind === "packet_inspection" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Display / BPF Filter
              </label>
              <input
                type="text"
                value={payload.bpf_filter ?? "all"}
                onChange={(e) => setField("bpf_filter", e.target.value)}
                placeholder="all, http.request, arp, icmp, tls, dns"
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Inspect Frame #
              </label>
              <select
                value={payload.inspect_frame ?? "104"}
                onChange={(e) => setField("inspect_frame", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              >
                <option value="101">Frame #101 (DNS Query)</option>
                <option value="102">Frame #102 (ARP Spoof)</option>
                <option value="103">Frame #103 (TLSv1.3)</option>
                <option value="104">Frame #104 (HTTP Cleartext Login)</option>
                <option value="105">Frame #105 (ICMP Tunnel)</option>
              </select>
            </div>
          </div>
        )}

        {kind === "crypto_ciphers" && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Cipher / Nonce Mode
              </label>
              <select
                value={payload.mode ?? "AES-GCM-REUSED-NONCE"}
                onChange={(e) => setField("mode", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              >
                <option value="AES-GCM-REUSED-NONCE">
                  AES-GCM (Reused Static Nonce)
                </option>
                <option value="AES-ECB">AES-ECB (Deterministic Blocks)</option>
                <option value="AES-GCM-UNIQUE-NONCE">
                  AES-256-GCM (Unique CSPRNG Nonce)
                </option>
              </select>
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Nonce Hex (96-bit)
              </label>
              <input
                type="text"
                value={payload.nonce_hex ?? ""}
                onChange={(e) => setField("nonce_hex", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-secondary-fixed font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Plaintext Block A
              </label>
              <input
                type="text"
                value={payload.plaintext_a ?? ""}
                onChange={(e) => setField("plaintext_a", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
            <div className="flex flex-col gap-1">
              <label className="font-mono text-[10px] uppercase text-on-surface-variant">
                Plaintext Block B
              </label>
              <input
                type="text"
                value={payload.plaintext_b ?? ""}
                onChange={(e) => setField("plaintext_b", e.target.value)}
                className="w-full bg-surface-container px-3 py-2 rounded text-primary font-mono text-xs focus:outline-none focus:ring-1 focus:ring-secondary-container"
              />
            </div>
          </div>
        )}

        <button
          type="button"
          disabled={running}
          onClick={() => void runSimulation()}
          className="w-full py-2.5 mt-1 bg-primary-container text-on-primary-fixed font-[family-name:var(--font-display)] text-sm uppercase tracking-wider rounded font-bold hover:brightness-110 active:scale-[0.99] transition-all flex items-center justify-center gap-2 shadow-[0_0_12px_rgba(195,244,0,0.3)]"
        >
          <Rocket className="w-4 h-4" />
          <span>
            {running
              ? "EXECUTING SIMULATION..."
              : kind === "sqli"
                ? "Execute Query Injection"
                : kind === "phishing"
                  ? "Run Header Forensics"
                  : kind === "hash_cracking"
                    ? "Run Digest & Entropy Audit"
                    : kind === "packet_inspection"
                      ? "Inspect PCAP Stream"
                      : "Run Cipher & Nonce Bench"}
          </span>
        </button>
      </div>

      {/* Lab-specific Live Visualizer / Diagnostic Preview */}
      {kind === "sqli" && (
        <div className="flex flex-col gap-1.5">
          <span className="font-mono text-[10px] text-on-surface-variant uppercase tracking-wider">
            {"// REAL-TIME AST QUERY COMPILER"}
          </span>
          <div className="bg-surface-container-lowest border border-white/[0.06] p-3 rounded font-mono text-xs text-on-surface overflow-x-auto leading-relaxed">
            <span className="text-secondary-fixed">SELECT</span> *{" "}
            <span className="text-secondary-fixed">FROM</span> accounts{" "}
            <span className="text-secondary-fixed">WHERE</span> username = &apos;
            <span
              className={
                (payload.username ?? "").includes("--") ||
                (payload.username ?? "").includes("/*")
                  ? "text-error bg-error-container/30 px-1 rounded font-bold"
                  : "text-primary-fixed font-semibold"
              }
            >
              {payload.username || "NULL"}
            </span>
            &apos;{" "}
            <span
              className={
                (payload.username ?? "").includes("--") ||
                (payload.username ?? "").includes("/*")
                  ? "text-on-surface-variant line-through opacity-50"
                  : "text-on-surface-variant"
              }
            >
              AND password_hash =
              &apos;8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918&apos;
            </span>
            ;
          </div>
          {((payload.username ?? "").includes("--") ||
            (payload.username ?? "").includes("/*")) && (
            <p className="text-xs text-error flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
              <span>
                Comment marker (<code className="font-mono">--</code>)
                nullifies all subsequent password checks.
              </span>
            </p>
          )}
        </div>
      )}

      {kind === "phishing" && lastResult && (
        <div className="bg-surface-container-lowest border border-white/[0.06] p-4 rounded-lg flex flex-col gap-2">
          <div className="flex items-center justify-between font-mono text-xs">
            <span className="flex items-center gap-1.5 text-secondary-container font-bold">
              <Mail className="w-4 h-4" />
              <span>{`VERDICT: ${String(preview.verdict ?? "PENDING")}`}</span>
            </span>
            <span
              className={
                lastResult.exploited
                  ? "text-error font-bold"
                  : "text-tertiary-fixed-dim font-bold"
              }
            >
              {`RISK SCORE: ${String(preview.risk_score ?? 0)} / 100`}
            </span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {((preview.indicators as string[] | undefined) ?? []).map((ioc) => (
              <span
                key={ioc}
                className="font-mono text-[10px] px-2 py-0.5 rounded bg-error-container/30 border border-error/30 text-error"
              >
                {ioc}
              </span>
            ))}
          </div>
        </div>
      )}

      {kind === "hash_cracking" && lastResult && (
        <div className="bg-surface-container-lowest border border-white/[0.06] p-4 rounded-lg grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-xs">
          <div>
            <span className="text-[10px] text-on-surface-variant block">
              MATCH STATUS
            </span>
            <span
              className={
                preview.matched
                  ? "text-primary-fixed font-bold"
                  : "text-tertiary-fixed-dim font-bold"
              }
            >
              {preview.matched ? "CRACKED (MATCH)" : "NO MATCH"}
            </span>
          </div>
          <div>
            <span className="text-[10px] text-on-surface-variant block">
              ENTROPY
            </span>
            <span className="text-secondary-fixed font-bold">
              {`${String(preview.entropy_bits ?? 0)} bits`}
            </span>
          </div>
          <div>
            <span className="text-[10px] text-on-surface-variant block">
              CRACK ESTIMATE
            </span>
            <span className="text-on-surface font-semibold">
              {String(preview.crack_estimate ?? "-")}
            </span>
          </div>
        </div>
      )}

      {kind === "packet_inspection" && lastResult && (
        <div className="bg-surface-container-lowest border border-white/[0.06] p-3.5 rounded-lg flex flex-col gap-2">
          <div className="flex items-center gap-1.5 font-mono text-[10px] text-secondary-container uppercase">
            <Router className="w-3.5 h-3.5" />
            <span>CAPTURED PCAP FRAMES</span>
          </div>
          <div className="space-y-1.5 font-mono text-[11px]">
            {(
              (preview.frames as PacketFramePreview[] | undefined) ?? []
            ).map((frame) => (
              <button
                key={frame.frame}
                type="button"
                onClick={() => {
                  const next = { ...payload, inspect_frame: frame.frame };
                  onPayloadChange(next);
                  void runSimulation(next);
                }}
                className={`w-full text-left p-2 rounded border flex items-center justify-between gap-2 transition-colors ${
                  frame.malicious
                    ? "bg-error-container/15 border-error/30 text-error hover:bg-error-container/25"
                    : "bg-surface-container border-white/[0.06] text-on-surface hover:border-secondary-container/40"
                }`}
              >
                <span className="truncate">
                  {`#${frame.frame} [${frame.protocol}] ${frame.src} → ${frame.dst} | ${frame.summary}`}
                </span>
                {frame.malicious ? (
                  <ShieldAlert className="w-3.5 h-3.5 shrink-0" />
                ) : (
                  <ShieldCheck className="w-3.5 h-3.5 shrink-0 text-tertiary-fixed-dim" />
                )}
              </button>
            ))}
          </div>
        </div>
      )}

      {kind === "crypto_ciphers" && lastResult && (
        <div className="bg-surface-container-lowest border border-white/[0.06] p-4 rounded-lg flex flex-col gap-2 font-mono text-[11px]">
          <div className="flex items-center gap-1.5 text-secondary-container">
            <Key className="w-3.5 h-3.5" />
            <span className="font-bold">
              {`MODE: ${String(preview.mode ?? "")}`}
            </span>
          </div>
          <div className="truncate text-on-surface-variant">
            <span className="text-primary-fixed">CT_A: </span>
            {String(preview.ciphertext_a ?? "")}
          </div>
          <div className="truncate text-on-surface-variant">
            <span className="text-secondary-fixed">CT_B: </span>
            {String(preview.ciphertext_b ?? "")}
          </div>
          <div className="truncate text-error">
            <span className="font-bold">XOR (C1 ⊕ C2): </span>
            {String(preview.xor_diff_hex ?? "")}
          </div>
        </div>
      )}

      {/* Telemetry Log Stream */}
      <div className="flex flex-col gap-1.5">
        <div className="flex items-center justify-between font-mono text-[10px] text-on-surface-variant uppercase tracking-wider">
          <span className="flex items-center gap-1.5">
            <Terminal className="w-3.5 h-3.5 text-primary-fixed" />
            <span>{"// LIVE SIMULATION LOG STREAM"}</span>
          </span>
          {lastResult && (
            <span
              className={
                lastResult.exploited
                  ? "text-error font-bold"
                  : "text-tertiary-fixed-dim font-bold"
              }
            >
              {lastResult.severity}
            </span>
          )}
        </div>
        <div className="bg-surface-container-lowest border border-white/[0.06] p-3.5 rounded-lg font-mono text-xs flex flex-col gap-1.5 max-h-52 overflow-y-auto">
          {logs.map((entry, idx) => (
            <div
              key={`${idx}-${entry.text.slice(0, 16)}`}
              className={
                entry.tone === "error"
                  ? "text-error font-bold"
                  : entry.tone === "volt"
                    ? "text-primary-fixed font-bold"
                    : entry.tone === "green"
                      ? "text-tertiary-fixed-dim"
                      : entry.tone === "cyan"
                        ? "text-secondary-fixed"
                        : "text-on-surface-variant"
              }
            >
              {entry.text}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
