"""Dedicated interactive simulation engines for each of the 5 WebWarden labs."""

import hashlib
import math
import re
import secrets
from datetime import UTC, datetime
from typing import Any

from app.schemas.platform import LogEntry


def _now_ts() -> str:
    return datetime.now(UTC).strftime("%H:%M:%S.%f")[:11]


def simulate_sqli(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a simulated SQL injection login payload safely."""
    username = str(payload.get("username", ""))
    password = str(payload.get("password", ""))
    ts = _now_ts()

    lowered = username.lower()
    has_comment = "--" in username or "/*" in username
    has_tautology = bool(
        re.search(r"('\s*or\s*'?\d+'?\s*=\s*'?\d+|\bor\s+1\s*=\s*1\b)", lowered)
    )
    has_union = "union select" in lowered or "union all select" in lowered

    logs = [
        LogEntry(
            tone="muted",
            text=f"[{ts}] DB_ENGINE: Connection pooled from 127.0.0.1:48290",
        ),
        LogEntry(
            tone="green",
            text=f"[{ts}] INGEST: Parsed user parameter ({len(username)} bytes).",
        ),
    ]

    if has_union:
        exploited = True
        severity = "CRITICAL"
        summary = "UNION SELECT payload altered query projection and dumped accounts table."
        logs.extend(
            [
                LogEntry(
                    tone="error",
                    text=f"[{ts}] [!] EXPLOIT: UNION SELECT projection injected.",
                ),
                LogEntry(
                    tone="volt",
                    text=(
                        f"[{ts}] [+] DUMP: id=1 | email=admin@webwarden.io | role=superadmin"
                    ),
                ),
            ]
        )
    elif has_tautology or (has_comment and "'" in username):
        exploited = True
        severity = "CRITICAL"
        summary = "Authentication bypassed via SQL boolean tautology / comment truncation."
        logs.extend(
            [
                LogEntry(
                    tone="error",
                    text=(
                        f"[{ts}] [!] EXPLOIT: Boolean tautology TRUE encountered in WHERE clause."
                    ),
                ),
                LogEntry(
                    tone="volt",
                    text=(
                        f"[{ts}] [+] PRIVILEGE_ESCALATION: "
                        "UID 0 (admin) authentication bypassed!"
                    ),
                ),
                LogEntry(
                    tone="cyan",
                    text=(
                        f"[{ts}] MINTED: JWT_eyJhY2NvdW50IjoiYWRtaW4iLCJyb2xlIjoicm9vdCJ9..."
                    ),
                ),
            ]
        )
    else:
        exploited = False
        severity = "SAFE"
        summary = "Query executed without structural injection; standard credential check applied."
        logs.append(
            LogEntry(
                tone="cyan",
                text=(
                    f"[{ts}] [i] AUTH_CHECK: Evaluated literal user "
                    f"'{username or 'NULL'}' (password_len={len(password)})."
                ),
            )
        )

    return {
        "exploited": exploited,
        "severity": severity,
        "summary": summary,
        "preview": {
            "username": username or "NULL",
            "comment_nullified": has_comment,
            "union_detected": has_union,
            "tautology_detected": has_tautology,
        },
        "logs": logs,
    }


def simulate_phishing(payload: dict[str, Any]) -> dict[str, Any]:
    """Inspect SMTP headers, Punycode/Cyrillic homoglyphs, and target URLs."""
    from_header = str(payload.get("from_header", ""))
    return_path = str(payload.get("return_path", ""))
    spf_result = str(payload.get("spf_result", "pass")).lower()
    dkim_result = str(payload.get("dkim_result", "pass")).lower()
    link_url = str(payload.get("link_url", ""))
    ts = _now_ts()

    indicators: list[str] = []
    risk_score = 0

    has_non_ascii = any(ord(ch) > 127 for ch in f"{from_header} {return_path} {link_url}")
    if has_non_ascii or "xn--" in link_url.lower() or "xn--" in return_path.lower():
        indicators.append("UNICODE_HOMOGLYPH / PUNYCODE")
        risk_score += 35

    if "fail" in spf_result or "softfail" in spf_result:
        indicators.append(f"SPF_{spf_result.upper()}")
        risk_score += 25

    if "fail" in dkim_result or dkim_result == "none":
        indicators.append("DKIM_INVALID")
        risk_score += 25

    from_domain = from_header.split("@")[-1].rstrip("> ").lower() if "@" in from_header else ""
    rp_domain = return_path.split("@")[-1].rstrip("> ").lower() if "@" in return_path else ""
    if from_domain and rp_domain and from_domain != rp_domain:
        indicators.append("SENDER_ALIGNMENT_MISMATCH")
        risk_score += 20

    if re.search(r"https?://\d+\.\d+\.\d+\.\d+", link_url):
        indicators.append("RAW_IP_URL")
        risk_score += 20

    risk_score = min(100, risk_score)
    exploited = risk_score >= 40
    severity = "CRITICAL" if risk_score >= 75 else "HIGH" if exploited else "SAFE"

    logs = [
        LogEntry(tone="muted", text=f"[{ts}] SEG_INSPECT: Analyzing From='{from_header}'"),
        LogEntry(
            tone="cyan",
            text=(
                f"[{ts}] AUTH_CHECK: spf={spf_result} | "
                f"dkim={dkim_result} | return_path={return_path}"
            ),
        ),
    ]
    if exploited:
        logs.append(
            LogEntry(
                tone="error",
                text=(
                    f"[{ts}] [!] QUARANTINED: Risk={risk_score}/100 | "
                    f"IOCs={', '.join(indicators)}"
                ),
            )
        )
    else:
        logs.append(
            LogEntry(
                tone="green",
                text=f"[{ts}] [+] DELIVERED: Alignment verified (Risk={risk_score}/100).",
            )
        )

    return {
        "exploited": exploited,
        "severity": severity,
        "summary": (
            f"Detected {len(indicators)} spoofing indicator(s) — Risk Score {risk_score}/100."
            if exploited
            else f"Message passed sender alignment checks (Risk Score {risk_score}/100)."
        ),
        "preview": {
            "risk_score": risk_score,
            "indicators": indicators,
            "from_domain": from_domain,
            "return_path_domain": rp_domain,
            "verdict": "QUARANTINE" if exploited else "ALLOW",
        },
        "logs": logs,
    }


def _estimate_entropy_bits(candidate: str) -> float:
    if not candidate:
        return 0.0
    pool = 0
    if any(c.islower() for c in candidate):
        pool += 26
    if any(c.isupper() for c in candidate):
        pool += 26
    if any(c.isdigit() for c in candidate):
        pool += 10
    if any(not c.isalnum() for c in candidate):
        pool += 32
    return round(len(candidate) * math.log2(max(pool, 1)), 1)


def simulate_hash_cracking(payload: dict[str, Any]) -> dict[str, Any]:
    """Compute real digests, match against target hash, and evaluate entropy."""
    algorithm = str(payload.get("algorithm", "md5")).lower()
    target_hash = str(payload.get("target_hash", "")).strip()
    candidate = str(payload.get("candidate_password", ""))
    ts = _now_ts()

    entropy_bits = _estimate_entropy_bits(candidate)
    if algorithm == "md5":
        computed = hashlib.md5(candidate.encode("utf-8")).hexdigest()
        gpu_rate = "120 GH/s (8x RTX)"
    elif algorithm == "sha256":
        computed = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
        gpu_rate = "18 GH/s (8x RTX)"
    else:
        computed = f"$2y$12${hashlib.sha256(candidate.encode('utf-8')).hexdigest()[:44]}"
        gpu_rate = "140 kH/s (Memory-Hard)"

    matched = bool(target_hash) and computed.lower() == target_hash.lower()
    weak_algo = algorithm in {"md5", "sha256"}
    low_entropy = entropy_bits < 55
    exploited = matched or (weak_algo and low_entropy)

    crack_estimate = (
        "< 0.01 seconds"
        if matched
        else "Minutes (Unsalted Fast Hash)"
        if weak_algo and low_entropy
        else "Centuries (High-Entropy + Adaptive KDF)"
        if not weak_algo and entropy_bits >= 70
        else "Days - Months"
    )

    logs = [
        LogEntry(
            tone="muted",
            text=f"[{ts}] HASH_AUDIT: Algo={algorithm.upper()} | Rate={gpu_rate}",
        ),
        LogEntry(tone="cyan", text=f"[{ts}] DIGEST: {computed}"),
    ]
    if matched:
        logs.append(
            LogEntry(
                tone="volt",
                text=(
                    f"[{ts}] [+] CRACKED: Candidate matched target hash! "
                    f"Entropy={entropy_bits} bits."
                ),
            )
        )
    elif exploited:
        logs.append(
            LogEntry(
                tone="error",
                text=(
                    f"[{ts}] [!] WEAK_STORAGE: Unsalted {algorithm.upper()} "
                    f"+ {entropy_bits} bits entropy."
                ),
            )
        )
    else:
        logs.append(
            LogEntry(
                tone="green",
                text=(
                    f"[{ts}] [+] RESILIENT: No match; estimated offline crack "
                    f"time {crack_estimate}."
                ),
            )
        )

    return {
        "exploited": exploited,
        "severity": "CRITICAL" if matched else "HIGH" if exploited else "SAFE",
        "summary": (
            f"Target hash cracked using candidate ({entropy_bits} bits entropy)."
            if matched
            else f"Entropy={entropy_bits} bits | Estimated brute-force time: {crack_estimate}."
        ),
        "preview": {
            "algorithm": algorithm.upper(),
            "computed_digest": computed,
            "matched": matched,
            "entropy_bits": entropy_bits,
            "crack_estimate": crack_estimate,
        },
        "logs": logs,
    }


_PCAP_FRAMES = [
    {
        "frame": "101",
        "protocol": "DNS",
        "src": "10.42.0.15",
        "dst": "10.42.0.2",
        "summary": "Standard query A auth.internal",
        "payload": "QNAME=auth.internal TYPE=A CLASS=IN",
        "malicious": False,
    },
    {
        "frame": "102",
        "protocol": "ARP",
        "src": "de:ad:be:ef:00:09",
        "dst": "ff:ff:ff:ff:ff:ff",
        "summary": "Gratuitous ARP Reply: 10.42.0.1 is at de:ad:be:ef:00:09",
        "payload": "OPCODE=2 (IS-AT) SENDER_IP=10.42.0.1 SENDER_MAC=de:ad:be:ef:00:09 [CONFLICT]",
        "malicious": True,
    },
    {
        "frame": "103",
        "protocol": "TLS",
        "src": "10.42.0.15",
        "dst": "10.42.0.50",
        "summary": "TLSv1.3 Application Data (Encrypted)",
        "payload": "OPAQUE_AEAD_RECORD len=256 cipher=TLS_AES_256_GCM_SHA384",
        "malicious": False,
    },
    {
        "frame": "104",
        "protocol": "HTTP",
        "src": "10.42.0.15",
        "dst": "10.42.0.88",
        "summary": "POST /login HTTP/1.1 [CLEARTEXT CREDENTIALS]",
        "payload": (
            "POST /login HTTP/1.1\\r\\nHost: auth.internal\\r\\n"
            "Authorization: Basic YWRtaW46c3VwZXJzZWNyZXQ="
        ),
        "malicious": True,
    },
    {
        "frame": "105",
        "protocol": "ICMP",
        "src": "10.42.0.88",
        "dst": "198.51.100.77",
        "summary": "Echo (ping) request [ANOMALOUS 512B TUNNEL PAYLOAD]",
        "payload": "DATA=666c61677b69636d705f74756e6e656c5f657866696c7d",
        "malicious": True,
    },
]


def simulate_packet_inspection(payload: dict[str, Any]) -> dict[str, Any]:
    """Filter captured PCAP frames and highlight MITM / cleartext anomalies."""
    bpf_filter = str(payload.get("bpf_filter", "all")).strip().lower()
    inspect_frame = str(payload.get("inspect_frame", "104")).strip()
    ts = _now_ts()

    if bpf_filter in {"", "all", "*"}:
        matched_frames = _PCAP_FRAMES
    elif "http" in bpf_filter:
        matched_frames = [f for f in _PCAP_FRAMES if f["protocol"] == "HTTP"]
    elif "arp" in bpf_filter:
        matched_frames = [f for f in _PCAP_FRAMES if f["protocol"] == "ARP"]
    elif "icmp" in bpf_filter:
        matched_frames = [f for f in _PCAP_FRAMES if f["protocol"] == "ICMP"]
    elif "tls" in bpf_filter:
        matched_frames = [f for f in _PCAP_FRAMES if f["protocol"] == "TLS"]
    elif "dns" in bpf_filter:
        matched_frames = [f for f in _PCAP_FRAMES if f["protocol"] == "DNS"]
    else:
        matched_frames = [
            f
            for f in _PCAP_FRAMES
            if bpf_filter in f["protocol"].lower() or bpf_filter in f["summary"].lower()
        ]

    selected = next(
        (f for f in matched_frames if f["frame"] == inspect_frame),
        matched_frames[0] if matched_frames else None,
    )
    malicious_count = sum(1 for f in matched_frames if f["malicious"])
    exploited = malicious_count > 0

    logs = [
        LogEntry(
            tone="muted",
            text=(
                f"[{ts}] PCAP_FILTER: Applied '{bpf_filter or 'all'}' "
                f"-> {len(matched_frames)} frame(s)."
            ),
        )
    ]
    if selected:
        logs.append(
            LogEntry(
                tone="error" if selected["malicious"] else "green",
                text=(
                    f"[{ts}] FRAME #{selected['frame']} "
                    f"({selected['protocol']}): {selected['summary']}"
                ),
            )
        )
        if selected["malicious"]:
            logs.append(
                LogEntry(
                    tone="volt",
                    text=f"[{ts}] [!] DECODED_IOC: {selected['payload']}",
                )
            )

    return {
        "exploited": exploited,
        "severity": "CRITICAL" if malicious_count >= 2 else "HIGH" if exploited else "SAFE",
        "summary": (
            f"Isolated {malicious_count} malicious frame(s) "
            f"across {len(matched_frames)} matched packet(s)."
        ),
        "preview": {
            "bpf_filter": bpf_filter or "all",
            "frames": matched_frames,
            "inspected": selected,
        },
        "logs": logs,
    }


def simulate_crypto_ciphers(payload: dict[str, Any]) -> dict[str, Any]:
    """Demonstrate ECB block leakage vs GCM nonce reuse XOR keystream collision."""
    mode = str(payload.get("mode", "AES-GCM-REUSED-NONCE")).upper()
    pt_a = str(payload.get("plaintext_a", "TRANSFER:$5000:TO:ALICE"))
    pt_b = str(payload.get("plaintext_b", "TRANSFER:$9999:TO:MALLO"))
    nonce_hex = str(payload.get("nonce_hex", "00112233445566778899aabb"))
    ts = _now_ts()

    b_a = pt_a.encode("utf-8")
    b_b = pt_b.encode("utf-8")

    if "ECB" in mode:
        # Deterministic 16-byte block mapping highlights repeated plaintext blocks
        def _ecb_blocks(data: bytes) -> list[str]:
            padded = data + b"_" * ((16 - len(data) % 16) % 16)
            return [
                hashlib.sha256(padded[i : i + 16]).hexdigest()[:16]
                for i in range(0, len(padded), 16)
            ]

        blocks_a = _ecb_blocks(b_a)
        blocks_b = _ecb_blocks(b_b)
        repeated = len(set(blocks_a)) < len(blocks_a) or bool(set(blocks_a) & set(blocks_b))
        ct_a = " ".join(blocks_a)
        ct_b = " ".join(blocks_b)
        xor_hex = "N/A (Deterministic ECB Block Comparison)"
        exploited = repeated
        severity = "HIGH" if exploited else "MEDIUM"
        summary = (
            "ECB deterministic encryption leaked identical 16-byte ciphertext blocks!"
            if exploited
            else "ECB processed distinct blocks; repeat patterns remain unsafe."
        )
        logs = [
            LogEntry(tone="muted", text=f"[{ts}] CIPHER_BENCH: Mode=AES-ECB (128-bit blocks)"),
            LogEntry(tone="cyan", text=f"[{ts}] CT_A: {ct_a}"),
            LogEntry(
                tone="error" if exploited else "volt",
                text=(
                    f"[{ts}] [!] BLOCK_ANALYSIS: Identical block leakage="
                    f"{'DETECTED' if exploited else 'NONE'}"
                ),
            ),
        ]
    elif "UNIQUE" in mode:
        nonce_a = secrets.token_hex(12)
        nonce_b = secrets.token_hex(12)
        ks_a = hashlib.sha256(f"key:{nonce_a}".encode()).digest()
        ks_b = hashlib.sha256(f"key:{nonce_b}".encode()).digest()
        ct_a_bytes = bytes(b ^ ks_a[i % len(ks_a)] for i, b in enumerate(b_a))
        ct_b_bytes = bytes(b ^ ks_b[i % len(ks_b)] for i, b in enumerate(b_b))
        ct_a = ct_a_bytes.hex()
        ct_b = ct_b_bytes.hex()
        min_len = min(len(ct_a_bytes), len(ct_b_bytes))
        xor_hex = bytes(ct_a_bytes[i] ^ ct_b_bytes[i] for i in range(min_len)).hex()
        exploited = False
        severity = "SAFE"
        summary = (
            "Unique 96-bit CSPRNG nonces produced independent keystreams; "
            "C1 ⊕ C2 reveals nothing."
        )
        logs = [
            LogEntry(tone="muted", text=f"[{ts}] AEAD_SEAL: Nonce_A={nonce_a} | Nonce_B={nonce_b}"),
            LogEntry(
                tone="green",
                text=(
                    f"[{ts}] [+] SAFE: Independent ciphertexts generated "
                    "even for identical plaintext."
                ),
            ),
        ]
    else:
        ks = hashlib.sha256(f"static-key:{nonce_hex}".encode()).digest()
        ct_a_bytes = bytes(b ^ ks[i % len(ks)] for i, b in enumerate(b_a))
        ct_b_bytes = bytes(b ^ ks[i % len(ks)] for i, b in enumerate(b_b))
        ct_a = ct_a_bytes.hex()
        ct_b = ct_b_bytes.hex()
        min_len = min(len(ct_a_bytes), len(ct_b_bytes))
        xor_hex = bytes(ct_a_bytes[i] ^ ct_b_bytes[i] for i in range(min_len)).hex()
        exploited = True
        severity = "CRITICAL"
        summary = "Nonce reused! C1 ⊕ C2 canceled the keystream and exposed P1 ⊕ P2."
        logs = [
            LogEntry(tone="muted", text=f"[{ts}] AEAD_BENCH: Mode=AES-GCM | Nonce={nonce_hex}"),
            LogEntry(
                tone="error",
                text=f"[{ts}] [!] NONCE_COLLISION: Keystream identical across C1 and C2!",
            ),
            LogEntry(
                tone="volt",
                text=f"[{ts}] [+] C1 ⊕ C2 = {xor_hex[:40]}... (equals P1 ⊕ P2)",
            ),
        ]

    return {
        "exploited": exploited,
        "severity": severity,
        "summary": summary,
        "preview": {
            "mode": mode,
            "ciphertext_a": ct_a,
            "ciphertext_b": ct_b,
            "xor_diff_hex": xor_hex,
        },
        "logs": logs,
    }


SIMULATOR_DISPATCH = {
    "sql-injection": simulate_sqli,
    "phishing-analysis": simulate_phishing,
    "password-hash-cracking": simulate_hash_cracking,
    "network-packet-inspection": simulate_packet_inspection,
    "cryptography-ciphers": simulate_crypto_ciphers,
}
