"""Static curriculum definitions for all 5 WebWarden cybersecurity labs, CTF targets, and intel."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LabDefinition:
    """Curriculum specification for an interactive training lab."""

    id: str
    slug: str
    code: str
    vector_code: str
    title: str
    subtitle: str
    category: str
    xp: int
    difficulty: str
    duration: str
    default_status: str
    default_progress: int
    nodes_total: int
    default_nodes_completed: int
    tags: list[str]
    target_node: str
    target_port: str
    phase_label: str
    required_level: int
    correct_patch_option_id: str
    sample_hash: str | None
    curve_info: str | None
    auth_status: str | None
    accuracy_rate: str | None
    vector_section: dict
    breach_section: dict
    patch_section: dict
    triage_section: dict


LAB_DEFINITIONS: dict[str, LabDefinition] = {
    "sql-injection": LabDefinition(
        id="lab-01",
        slug="sql-injection",
        code="LAB_01",
        vector_code="VEC:SQL-884",
        title="SQL Injection (SQLi)",
        subtitle="Database Exploitation & Auth Bypass",
        category="web",
        xp=350,
        difficulty="MED",
        duration="25m",
        default_status="in_progress",
        default_progress=65,
        nodes_total=20,
        default_nodes_completed=13,
        tags=["Error-based", "Blind SQLi", "UNION Op", "Parameterized"],
        target_node="db_sandbox_core.auth_v2",
        target_port="Port: 3306 [EXPOSED]",
        phase_label="PHASE: 02 // EXPLOIT & REMEDIATE",
        required_level=1,
        correct_patch_option_id="parameterized",
        sample_hash=None,
        curve_info=None,
        auth_status=None,
        accuracy_rate=None,
        vector_section={
            "heading": "01 // Anatomy of SQL Injection",
            "overview": (
                "SQL Injection (SQLi) occurs when untrusted user input is directly concatenated "
                "into a dynamic SQL query without validation or parameterized separation. The "
                "database engine executes the attacker's syntax as system directives instead of "
                "literal strings."
            ),
            "anatomy_cards": [
                {
                    "title": "Auth Bypass",
                    "tone": "error",
                    "icon": "lock_open",
                    "description": (
                        "Injecting tautologies ('1'='1') forces SQL statements to evaluate true, "
                        "granting access without valid passwords."
                    ),
                },
                {
                    "title": "Data Exfiltration",
                    "tone": "cyan",
                    "icon": "database",
                    "description": (
                        "Attackers link arbitrary queries using UNION SELECT to dump tables, "
                        "hashes, credit cards, or system secrets."
                    ),
                },
                {
                    "title": "Remote Execution",
                    "tone": "volt",
                    "icon": "terminal",
                    "description": (
                        "Under elevated engine privileges, attackers abuse stacked queries or "
                        "extensions to write webshells or execute host commands."
                    ),
                },
            ],
            "topology_steps": [
                {
                    "label": "Client Input Field",
                    "value": "admin' OR 1=1 --",
                    "tone": "error",
                },
                {
                    "label": "Vulnerable String Concat",
                    "value": "SELECT * WHERE user = 'admin' OR 1=1 --'",
                    "tone": "neutral",
                },
                {
                    "label": "Database Engine Action",
                    "value": "RETURN ALL ROWS > ACCESS GRANTED",
                    "tone": "error",
                },
            ],
        },
        breach_section={
            "heading": "Live Exploitation Terminal",
            "environment_label": "ENV: EPHEMERAL_DB",
            "target_endpoint": "/api/v1/labs/sql-injection/simulate",
            "sandbox_kind": "sqli",
            "presets": [
                {
                    "id": "sqli-tautology",
                    "label": "Auth Bypass (' OR 1=1)",
                    "payload": {"username": "admin' OR '1'='1' --", "password": "ignored"},
                },
                {
                    "id": "sqli-union",
                    "label": "UNION Dump",
                    "payload": {
                        "username": "' UNION SELECT id,email,role FROM accounts --",
                        "password": "x",
                    },
                },
                {
                    "id": "sqli-benign",
                    "label": "Normal User",
                    "payload": {"username": "standard_user", "password": "password123"},
                },
            ],
            "default_payload": {"username": "admin' OR '1'='1' --", "password": "••••••••••••"},
            "initial_logs": [
                {
                    "tone": "muted",
                    "text": "[14:32:01.08] DB_ENGINE: Connection pooled from 127.0.0.1:48290",
                },
                {
                    "tone": "green",
                    "text": "[14:32:01.12] INGEST: String parsed. Ready for query injection.",
                },
            ],
        },
        patch_section={
            "heading": "Architectural Defenses",
            "summary": (
                "Eliminating SQL injection requires strict separation of executable SQL syntax "
                "from untrusted data parameters. Parameterized queries compile query structure "
                "prior to binding user values."
            ),
            "insecure_label": "INSECURE: Dynamic String Concatenation",
            "insecure_lang": "python / psycopg2",
            "insecure_code": (
                "# Flawed query construction:\n"
                "query = f\"SELECT * FROM users WHERE user = '{user_input}'\"\n"
                "cursor.execute(query)"
            ),
            "secure_label": "SECURE: Parameterized Prepared Statement",
            "secure_lang": "python / psycopg2",
            "secure_code": (
                "# Separation of code and data structure:\n"
                'query = "SELECT * FROM users WHERE user = %s"\n'
                "cursor.execute(query, (user_input,))"
            ),
            "verification_prompt": (
                "Select the primary remediation that prevents SQL AST alteration:"
            ),
            "verification_options": [
                {
                    "id": "parameterized",
                    "label": "Parameterized Prepared Statements",
                    "description": (
                        "Bind parameters separately so quotes and '--' are treated as literal "
                        "data."
                    ),
                },
                {
                    "id": "blacklist",
                    "label": "Strip '--' With Regex",
                    "description": (
                        "Block known comment tokens while keeping f-string concatenation."
                    ),
                },
                {
                    "id": "base64",
                    "label": "Base64 Encode Input on Client",
                    "description": "Encode login fields in browser JavaScript before sending JSON.",
                },
            ],
            "checklist": [
                {
                    "id": "sqli-chk-1",
                    "title": "1. Parameterized Queries / ORM",
                    "description": (
                        "Use pre-compiled binding via SQLAlchemy, psycopg placeholders, or PDO."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "sqli-chk-2",
                    "title": "2. Principle of Least Privilege (PoLP)",
                    "description": (
                        "Restrict web app DB accounts from DROP, ALTER, or admin functions."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "sqli-chk-3",
                    "title": "3. Input Validation & WAF Layer",
                    "description": "Enforce strict schema allowlists and detect automated probing.",
                    "default_checked": False,
                },
            ],
        },
        triage_section={
            "heading": "Post-Breach Forensics & Triage",
            "summary": (
                "Immediate containment runbook upon confirming unauthorized database access "
                "via exploited web inputs."
            ),
            "steps": [
                {
                    "step_label": "STEP 01: ISOLATE & KILL SESSIONS",
                    "tag": "SEV-1 ACTION",
                    "tone": "error",
                    "description": (
                        "Terminate all active rogue connections and lock hijacked database "
                        "accounts immediately:"
                    ),
                    "command": (
                        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                        "WHERE usename = 'web_app_user';"
                    ),
                },
                {
                    "step_label": "STEP 02: ROTATE SECRETS & SALT KEYS",
                    "tag": "CREDENTIAL HYGIENE",
                    "tone": "cyan",
                    "description": (
                        "Invalidate all active JWT signing keys, database credentials, and API "
                        "tokens reachable from breached tables."
                    ),
                },
                {
                    "step_label": "STEP 03: BINARY LOG ANALYSIS",
                    "tag": "EVIDENCE SCOPING",
                    "tone": "green",
                    "description": (
                        "Inspect database WAL/binlog transaction logs to determine the exact scope "
                        "of modified, deleted, or exfiltrated rows."
                    ),
                },
            ],
        },
    ),
    "phishing-analysis": LabDefinition(
        id="lab-02",
        slug="phishing-analysis",
        code="LAB_02",
        vector_code="VEC:HUM-109",
        title="Phishing & Header Analysis",
        subtitle="Social Engineering & Email Spoofing",
        category="human",
        xp=200,
        difficulty="EASY",
        duration="15m",
        default_status="completed",
        default_progress=100,
        nodes_total=12,
        default_nodes_completed=12,
        tags=["SPF/DKIM Validation", "Punycode Spoofing", "Link Obfuscation"],
        target_node="seg_gateway.mx_relay_04",
        target_port="Port: 25 / 587 [SMTP INGRESS]",
        phase_label="PHASE: 04 // MAIL SENTRY VERIFIED",
        required_level=1,
        correct_patch_option_id="dmarc_reject",
        sample_hash=None,
        curve_info=None,
        auth_status="SPF / DKIM PASSED",
        accuracy_rate="100% IDENTIFIED",
        vector_section={
            "heading": "01 // Anatomy of Email Spoofing & Homoglyphs",
            "overview": (
                "Phishing campaigns manipulate SMTP envelope headers, misaligned Return-Path "
                "domains, and Unicode/Cyrillic homoglyphs so forged messages visually mimic "
                "trusted brands while routing replies or clicks to attacker infrastructure."
            ),
            "anatomy_cards": [
                {
                    "title": "SPF / DKIM Mismatch",
                    "tone": "error",
                    "icon": "mail",
                    "description": (
                        "Unauthorized relays fail SPF IP checks or carry revoked DKIM signatures "
                        "when forging corporate sender domains."
                    ),
                },
                {
                    "title": "Punycode Homoglyphs",
                    "tone": "cyan",
                    "icon": "shield",
                    "description": (
                        "Lookalike characters (e.g., Cyrillic 'а' inside pаypаl.com / xn--pypl) "
                        "deceive users inspecting the From bar."
                    ),
                },
                {
                    "title": "Credential Redirects",
                    "tone": "volt",
                    "icon": "lock_open",
                    "description": (
                        "Anchor text claims a trusted login portal while the href points to an "
                        "adversary reverse-proxy harvester."
                    ),
                },
            ],
            "topology_steps": [
                {
                    "label": "Rogue SMTP Relay",
                    "value": "SRC: 198.51.100.24 (Unlisted MX)",
                    "tone": "cyan",
                },
                {
                    "label": "Forged Envelope & Homoglyph",
                    "value": "Return-Path: <ops@pаypаl.com> [xn--]",
                    "tone": "error",
                },
                {
                    "label": "Authentication Engine Result",
                    "value": "SPF=FAIL // DKIM=REVOKED > QUARANTINE",
                    "tone": "error",
                },
            ],
        },
        breach_section={
            "heading": "SMTP Header & Homoglyph Analyzer",
            "environment_label": "ENV: MAIL_FORENSICS_SEG",
            "target_endpoint": "/api/v1/labs/phishing-analysis/simulate",
            "sandbox_kind": "phishing",
            "presets": [
                {
                    "id": "phish-homoglyph",
                    "label": "PayPal Homoglyph Spoof",
                    "payload": {
                        "from_header": "Security Team <alert@paypal.com>",
                        "return_path": "ops@pаypаl.com",
                        "spf_result": "fail",
                        "dkim_result": "fail (key revoked)",
                        "link_url": "https://xn--pypl-7qa.verify-login.example/auth",
                    },
                },
                {
                    "id": "phish-bec",
                    "label": "CEO Wire Transfer BEC",
                    "payload": {
                        "from_header": "CEO Office <ceo@corp-billing.com>",
                        "return_path": "finance-urgent@external-mailer.ru",
                        "spf_result": "softfail",
                        "dkim_result": "none",
                        "link_url": "http://198.51.100.44/wire-approval",
                    },
                },
                {
                    "id": "phish-legit",
                    "label": "Legitimate Alert",
                    "payload": {
                        "from_header": "WebWarden Alerts <noreply@webwarden.io>",
                        "return_path": "bounce@webwarden.io",
                        "spf_result": "pass",
                        "dkim_result": "pass",
                        "link_url": "https://webwarden.io/labs/phishing-analysis",
                    },
                },
            ],
            "default_payload": {
                "from_header": "Security Team <alert@paypal.com>",
                "return_path": "ops@pаypаl.com",
                "spf_result": "fail",
                "dkim_result": "fail (key revoked)",
                "link_url": "https://xn--pypl-7qa.verify-login.example/auth",
            },
            "initial_logs": [
                {
                    "tone": "muted",
                    "text": (
                        "[09:14:02.10] SEG_DAEMON: SMTP envelope buffered for forensic "
                        "inspection."
                    ),
                },
                {
                    "tone": "cyan",
                    "text": (
                        "[09:14:02.14] HEURISTIC: Ready to inspect SPF, DKIM, and IDN Punycode."
                    ),
                },
            ],
        },
        patch_section={
            "heading": "Email Authentication & Domain Hardening",
            "summary": (
                "Prevent domain spoofing by publishing strict SPF `-all` records, enforcing "
                "aligned DKIM signatures, and configuring DMARC `p=reject` so unauthenticated "
                "messages never reach user inboxes."
            ),
            "insecure_label": "INSECURE: Permissive SPF & Monitor-Only DMARC",
            "insecure_lang": "dns / txt",
            "insecure_code": (
                '_spf.corp.com.  IN TXT "v=spf1 +all"\n'
                '_dmarc.corp.com. IN TXT "v=DMARC1; p=none; rua=mailto:sec@corp.com"'
            ),
            "secure_label": "SECURE: Strict Alignment & DMARC Reject Policy",
            "secure_lang": "dns / txt",
            "secure_code": (
                '_spf.corp.com.  IN TXT "v=spf1 include:_spf.mail.corp.com -all"\n'
                '_dmarc.corp.com. IN TXT "v=DMARC1; p=reject; adkim=s; aspf=s; pct=100"'
            ),
            "verification_prompt": (
                "Choose the DNS policy configuration that blocks unauthorized domain spoofing:"
            ),
            "verification_options": [
                {
                    "id": "dmarc_reject",
                    "label": "Enforce DMARC p=reject with strict SPF (-all) & DKIM alignment",
                    "description": (
                        "Instructs receiving MTAs to drop unauthenticated or misaligned mail."
                    ),
                },
                {
                    "id": "dmarc_none",
                    "label": "Keep DMARC p=none and SPF ~all softfail",
                    "description": "Logs telemetry only without blocking spoofed deliveries.",
                },
                {
                    "id": "hide_headers",
                    "label": "Strip Return-Path Headers at Client",
                    "description": (
                        "Hides routing headers in UI without cryptographic verification."
                    ),
                },
            ],
            "checklist": [
                {
                    "id": "phish-chk-1",
                    "title": "1. Strict DMARC Enforcement (p=reject)",
                    "description": (
                        "Require both SPF and DKIM domain alignment with 100% enforcement."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "phish-chk-2",
                    "title": "2. Punycode / IDN Visual Flagging",
                    "description": (
                        "Surface xn-- encodings and mixed-script warnings in mail gateways."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "phish-chk-3",
                    "title": "3. Phishing-Resistant MFA (FIDO2)",
                    "description": (
                        "Bind authentication to origin domain so lookalike proxies fail."
                    ),
                    "default_checked": False,
                },
            ],
        },
        triage_section={
            "heading": "Mail Incident Containment Runbook",
            "summary": (
                "Rapid response sequence when spoofed or credential-harvesting mail bypasses "
                "initial perimeter filtering."
            ),
            "steps": [
                {
                    "step_label": "STEP 01: PURGE BY MESSAGE-ID",
                    "tag": "MAILBOX RECALL",
                    "tone": "error",
                    "description": (
                        "Search all mailboxes for the campaign Message-ID and soft-delete "
                        "delivered copies immediately:"
                    ),
                    "command": (
                        "seg-cli mailbox purge --message-id '<9942a@pаypаl.com>' --quarantine"
                    ),
                },
                {
                    "step_label": "STEP 02: REVOKE EXPOSED SESSIONS",
                    "tag": "IDENTITY CONTAINMENT",
                    "tone": "cyan",
                    "description": (
                        "Revoke active SSO/OAuth refresh tokens for any user who clicked the "
                        "harvester link according to proxy telemetry."
                    ),
                },
                {
                    "step_label": "STEP 03: BLOCK SENDER IP & IOC DOMAINS",
                    "tag": "PERIMETER RULE",
                    "tone": "green",
                    "description": (
                        "Add the sending MTA IP (198.51.100.24) and Punycode domains to the "
                        "DNS sinkhole and SEG deny list."
                    ),
                },
            ],
        },
    ),
    "password-hash-cracking": LabDefinition(
        id="lab-03",
        slug="password-hash-cracking",
        code="LAB_03",
        vector_code="VEC:CRY-402",
        title="Password & Hash Cracking",
        subtitle="Credential Stuffing & Entropy Analysis",
        category="crypto",
        xp=500,
        difficulty="HARD",
        duration="40m",
        default_status="unlocked",
        default_progress=0,
        nodes_total=16,
        default_nodes_completed=0,
        tags=["Salted Hashes", "Rainbow Tables", "bcrypt", "Brute Mitigations"],
        target_node="auth_vault.hash_store_03",
        target_port="GPU_RIG: 8x RTX // OFFLINE AUDIT",
        phase_label="PHASE: 01 // ENTROPY AUDIT",
        required_level=1,
        correct_patch_option_id="argon2id_salt",
        sample_hash="$2y$12$e8ZbzW1d4W...b8Q4H.01e9wK801Z",
        curve_info=None,
        auth_status=None,
        accuracy_rate=None,
        vector_section={
            "heading": "01 // Anatomy of Weak Password Storage",
            "overview": (
                "Fast, unsalted digest functions like MD5 and SHA-256 were designed for data "
                "integrity—not password storage. Modern GPUs evaluate tens of billions of MD5 "
                "candidates per second, turning leaked digests into plaintext credentials."
            ),
            "anatomy_cards": [
                {
                    "title": "Unsalted Digests",
                    "tone": "error",
                    "icon": "key",
                    "description": (
                        "Identical passwords produce identical hashes, exposing shared user "
                        "passwords and enabling precomputed rainbow table lookups."
                    ),
                },
                {
                    "title": "High-Speed Cracking",
                    "tone": "cyan",
                    "icon": "terminal",
                    "description": (
                        "GPUs hash MD5/SHA-1 at 100B+ guesses/sec, cracking typical 8-character "
                        "passwords in minutes."
                    ),
                },
                {
                    "title": "Credential Stuffing",
                    "tone": "volt",
                    "icon": "lock_open",
                    "description": (
                        "Cracked breach lists are replayed against banking, cloud, and VPN "
                        "portals where users reuse passwords."
                    ),
                },
            ],
            "topology_steps": [
                {
                    "label": "Weak Plaintext Secret",
                    "value": "password123 (Low Entropy: 28 bits)",
                    "tone": "warning",
                },
                {
                    "label": "Unsalted MD5 Storage",
                    "value": "482c811da5d5b4bc6d497ffa98491e38",
                    "tone": "neutral",
                },
                {
                    "label": "Offline GPU Dictionary Attack",
                    "value": "MATCH FOUND IN 0.004s // PLAINTEXT EXPOSED",
                    "tone": "error",
                },
            ],
        },
        breach_section={
            "heading": "Hash Cracker & Entropy Auditor",
            "environment_label": "ENV: HASHCAT_SANDBOX",
            "target_endpoint": "/api/v1/labs/password-hash-cracking/simulate",
            "sandbox_kind": "hash_cracking",
            "presets": [
                {
                    "id": "hash-md5-weak",
                    "label": "Unsalted MD5 Leak",
                    "payload": {
                        "algorithm": "md5",
                        "target_hash": "5f4dcc3b5aa765d61d8327deb882cf99",
                        "candidate_password": "password",
                    },
                },
                {
                    "id": "hash-sha256-num",
                    "label": "SHA-256 Numeric PIN",
                    "payload": {
                        "algorithm": "sha256",
                        "target_hash": (
                            "8d969eef6ecad3c29a3a629280e686cf"
                            "0c3f5d5a86aff3ca12020c923adc6c92"
                        ),
                        "candidate_password": "123456",
                    },
                },
                {
                    "id": "hash-strong",
                    "label": "High-Entropy Passphrase",
                    "payload": {
                        "algorithm": "bcrypt",
                        "target_hash": "$2y$12$e8ZbzW1d4W...b8Q4H.01e9wK801Z",
                        "candidate_password": "Tr0ub4dor&3-Cedar!Orbit#92",
                    },
                },
            ],
            "default_payload": {
                "algorithm": "md5",
                "target_hash": "5f4dcc3b5aa765d61d8327deb882cf99",
                "candidate_password": "password",
            },
            "initial_logs": [
                {
                    "tone": "muted",
                    "text": "[11:04:19.00] AUDIT_RIG: Loaded rockyou-top10k dictionary buffer.",
                },
                {
                    "tone": "cyan",
                    "text": (
                        "[11:04:19.04] READY: Submit target digest and candidate to compute match "
                        "& entropy."
                    ),
                },
            ],
        },
        patch_section={
            "heading": "Memory-Hard Key Derivation Defenses",
            "summary": (
                "Protect stored credentials using memory-hard, salted adaptive hashing "
                "(Argon2id or bcrypt with cost >= 12) combined with constant-time digest "
                "comparison."
            ),
            "insecure_label": "INSECURE: Raw Unsalted MD5 Hashing",
            "insecure_lang": "python / hashlib",
            "insecure_code": (
                "# Vulnerable to GPU brute-force & rainbow tables:\n"
                "digest = hashlib.md5(password.encode()).hexdigest()\n"
                "return digest == stored_hash"
            ),
            "secure_label": "SECURE: Argon2id With Per-User CSPRNG Salt",
            "secure_lang": "python / argon2-cffi",
            "secure_code": (
                "# Memory-hard adaptive KDF with automatic 128-bit salt:\n"
                "ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)\n"
                "hash_value = ph.hash(password)"
            ),
            "verification_prompt": (
                "Select the password storage architecture resilient against GPU cracking:"
            ),
            "verification_options": [
                {
                    "id": "argon2id_salt",
                    "label": "Argon2id (or bcrypt cost >= 12) with unique per-user CSPRNG salt",
                    "description": (
                        "Forces memory bandwidth and compute cost per guess while neutralizing "
                        "rainbow tables."
                    ),
                },
                {
                    "id": "sha512_global_pepper",
                    "label": "Unsalted SHA-512 executed twice",
                    "description": "Still runs at billions of hashes per second on commodity GPUs.",
                },
                {
                    "id": "aes_encrypt_pw",
                    "label": "Reversible AES Encryption of Passwords",
                    "description": (
                        "If the key leaks, every plaintext password is immediately recoverable."
                    ),
                },
            ],
            "checklist": [
                {
                    "id": "hash-chk-1",
                    "title": "1. Argon2id / bcrypt Adaptive KDF",
                    "description": (
                        "Tune work factor so each verification takes ~100-250ms on auth servers."
                    ),
                    "default_checked": False,
                },
                {
                    "id": "hash-chk-2",
                    "title": "2. Unique 128-Bit Per-User Salt",
                    "description": (
                        "Generate cryptographic random salt per account to defeat precomputation."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "hash-chk-3",
                    "title": "3. Breached-Password Screening",
                    "description": (
                        "Reject known compromised passwords during signup and password reset."
                    ),
                    "default_checked": False,
                },
            ],
        },
        triage_section={
            "heading": "Credential Dump Incident Playbook",
            "summary": (
                "Containment actions when password hashes or auth databases are exposed."
            ),
            "steps": [
                {
                    "step_label": "STEP 01: FLAG AFFECTED ACCOUNTS FOR RESET",
                    "tag": "CREDENTIAL RESET",
                    "tone": "error",
                    "description": (
                        "Mark all accounts using legacy MD5/SHA hashes as password_reset_required "
                        "and terminate active sessions:"
                    ),
                    "command": (
                        "UPDATE users SET force_pw_reset = true, session_version = "
                        "session_version + 1"
                        "WHERE hash_algo = 'md5';"
                    ),
                },
                {
                    "step_label": "STEP 02: UPGRADE HASH ON NEXT LOGIN",
                    "tag": "MIGRATION PATH",
                    "tone": "cyan",
                    "description": (
                        "Re-hash verified passwords transparently into Argon2id during successful "
                        "authentication for non-compromised tiers."
                    ),
                },
                {
                    "step_label": "STEP 03: ENABLE RATE LIMITING & MFA",
                    "tag": "STUFFING DEFENSE",
                    "tone": "green",
                    "description": (
                        "Enforce per-IP/account login throttling and require TOTP or WebAuthn "
                        "to stop credential stuffing replays."
                    ),
                },
            ],
        },
    ),
    "network-packet-inspection": LabDefinition(
        id="lab-04",
        slug="network-packet-inspection",
        code="LAB_04",
        vector_code="VEC:NET-711",
        title="Network Packet Inspection",
        subtitle="Man-In-The-Middle (MITM) & Sniffing",
        category="network",
        xp=450,
        difficulty="HARD",
        duration="35m",
        default_status="locked",
        default_progress=0,
        nodes_total=15,
        default_nodes_completed=0,
        tags=["PCAP Extraction", "ARP Poisoning", "TLS Decryption"],
        target_node="edge_tap.vlan_14_mirror",
        target_port="IFACE: eth0 [PROMISCUOUS]",
        phase_label="PHASE: 01 // PCAP CAPTURE ANALYSIS",
        required_level=8,
        correct_patch_option_id="tls_hsts_dai",
        sample_hash=None,
        curve_info=None,
        auth_status=None,
        accuracy_rate=None,
        vector_section={
            "heading": "01 // Anatomy of MITM & Packet Sniffing",
            "overview": (
                "On unsegmented L2 networks or unencrypted HTTP channels, attackers inject "
                "gratuitous ARP replies to redirect workstation traffic through a rogue proxy, "
                "capturing session cookies, credentials, and DNS queries off the wire."
            ),
            "anatomy_cards": [
                {
                    "title": "ARP Cache Poisoning",
                    "tone": "error",
                    "icon": "router",
                    "description": (
                        "Forged ARP opcode=2 replies bind the default gateway IP to the "
                        "attacker's MAC address."
                    ),
                },
                {
                    "title": "Cleartext Sniffing",
                    "tone": "cyan",
                    "icon": "terminal",
                    "description": (
                        "HTTP, Telnet, and plain FTP expose Authorization headers, cookies, "
                        "and payloads directly in PCAP frames."
                    ),
                },
                {
                    "title": "Anomalous Exfil Tunnels",
                    "tone": "volt",
                    "icon": "shield",
                    "description": (
                        "Covert ICMP echo payloads or high-entropy DNS TXT queries smuggle "
                        "secrets past naive firewalls."
                    ),
                },
            ],
            "topology_steps": [
                {
                    "label": "Workstation 10.42.0.15",
                    "value": "ARP Lookup: Who has 10.42.0.1?",
                    "tone": "neutral",
                },
                {
                    "label": "Rogue Sniffer (MITM)",
                    "value": "Gratuitous ARP: 10.42.0.1 is at de:ad:be:ef:00:09",
                    "tone": "error",
                },
                {
                    "label": "Intercepted Frame #104",
                    "value": "POST /login HTTP/1.1 | Authorization: Basic YWRtaW46...",
                    "tone": "error",
                },
            ],
        },
        breach_section={
            "heading": "Live PCAP Display Filter & Sniffer",
            "environment_label": "ENV: PCAP_SPAN_TAP",
            "target_endpoint": "/api/v1/labs/network-packet-inspection/simulate",
            "sandbox_kind": "packet_inspection",
            "presets": [
                {
                    "id": "pcap-http",
                    "label": "Filter: http.request",
                    "payload": {"bpf_filter": "http.request", "inspect_frame": "104"},
                },
                {
                    "id": "pcap-arp",
                    "label": "Filter: arp.opcode == 2",
                    "payload": {"bpf_filter": "arp", "inspect_frame": "102"},
                },
                {
                    "id": "pcap-all",
                    "label": "All Captured Frames",
                    "payload": {"bpf_filter": "all", "inspect_frame": "104"},
                },
            ],
            "default_payload": {"bpf_filter": "all", "inspect_frame": "104"},
            "initial_logs": [
                {
                    "tone": "muted",
                    "text": "[16:08:40.01] PCAP_TAP: Captured 5 frames on mirror interface eth0.",
                },
                {
                    "tone": "cyan",
                    "text": (
                        "[16:08:40.05] IDS_ENGINE: Apply display filter (all, arp, http.request, "
                        "icmp) to isolate MITM."
                    ),
                },
            ],
        },
        patch_section={
            "heading": "Transport Encryption & L2 Switch Hardening",
            "summary": (
                "Eliminate wiretapping by enforcing TLS 1.3 with strict certificate verification "
                "and HSTS at L7, paired with Dynamic ARP Inspection (DAI) + DHCP Snooping on L2 "
                "switches."
            ),
            "insecure_label": "INSECURE: Cleartext HTTP & Disabled Cert Check",
            "insecure_lang": "python / requests",
            "insecure_code": (
                "# Vulnerable to MITM sniffing & rogue TLS proxies:\n"
                'resp = requests.post("http://auth.internal/login", data=creds, verify=False)'
            ),
            "secure_label": "SECURE: Strict TLS 1.3 + Certificate Pinning + HSTS",
            "secure_lang": "python / requests",
            "secure_code": (
                "# Encrypted transport with full CA bundle verification:\n"
                'resp = requests.post("https://auth.internal/login", json=creds, verify=True, '
                'timeout=5)'
            ),
            "verification_prompt": (
                "Select the combined L2/L7 defense that stops ARP spoofing and credential "
                "sniffing:"
            ),
            "verification_options": [
                {
                    "id": "tls_hsts_dai",
                    "label": (
                        "Enforce TLS 1.3 with strict cert verification + HSTS + Dynamic ARP "
                        "Inspection"
                    ),
                    "description": (
                        "Encrypts payloads end-to-end and drops forged ARP replies at the switch "
                        "port."
                    ),
                },
                {
                    "id": "disable_verify",
                    "label": "Use HTTPS with verify=False to avoid cert errors",
                    "description": "Accepts attacker self-signed MITM certificates silently.",
                },
                {
                    "id": "custom_port",
                    "label": "Move HTTP login traffic from port 80 to port 8088",
                    "description": "Traffic remains unencrypted and visible in any PCAP capture.",
                },
            ],
            "checklist": [
                {
                    "id": "net-chk-1",
                    "title": "1. TLS 1.3 & HSTS Preload",
                    "description": (
                        "Disable plaintext HTTP endpoints and force HTTPS downgrade protection."
                    ),
                    "default_checked": False,
                },
                {
                    "id": "net-chk-2",
                    "title": "2. Dynamic ARP Inspection (DAI)",
                    "description": "Validate ARP packets against the DHCP snooping binding table.",
                    "default_checked": False,
                },
                {
                    "id": "net-chk-3",
                    "title": "3. Network Micro-Segmentation",
                    "description": (
                        "Isolate management and database VLANs from user workstation subnets."
                    ),
                    "default_checked": True,
                },
            ],
        },
        triage_section={
            "heading": "MITM & ARP Spoof Containment",
            "summary": (
                "Network containment checklist when rogue ARP spoofing or sniffing is detected."
            ),
            "steps": [
                {
                    "step_label": "STEP 01: SHUT DOWN ROGUE SWITCH PORT",
                    "tag": "L2 ISOLATION",
                    "tone": "error",
                    "description": (
                        "Disable the port advertising the spoofed gateway MAC and preserve "
                        "the SPAN capture for forensics:"
                    ),
                    "command": "switch(config-if)# shutdown && ip arp inspection vlan 14",
                },
                {
                    "step_label": "STEP 02: FLUSH POISONED ARP CACHES",
                    "tag": "HOST RECOVERY",
                    "tone": "cyan",
                    "description": (
                        "Clear stale ARP neighbor entries on affected servers and workstations "
                        "to restore authentic gateway MAC bindings."
                    ),
                },
                {
                    "step_label": "STEP 03: ROTATE EXPOSED CREDENTIALS",
                    "tag": "SESSION HYGIENE",
                    "tone": "green",
                    "description": (
                        "Revoke any session cookies, Basic auth passwords, or API keys observed "
                        "in cleartext PCAP frames."
                    ),
                },
            ],
        },
    ),
    "cryptography-ciphers": LabDefinition(
        id="lab-05",
        slug="cryptography-ciphers",
        code="LAB_05",
        vector_code="VEC:CRY-990",
        title="Cryptography & Ciphers",
        subtitle="Symmetric/Asymmetric & Key Exchange",
        category="crypto",
        xp=650,
        difficulty="EXPERT",
        duration="50m",
        default_status="unlocked",
        default_progress=0,
        nodes_total=18,
        default_nodes_completed=0,
        tags=["AES-256-GCM", "RSA 4096", "Diffie-Hellman", "Nonce reuse"],
        target_node="kms_enclave.aead_core",
        target_port="HSM: PKCS#11 // Secp256k1",
        phase_label="PHASE: 01 // NONCE COLLISION LAB",
        required_level=1,
        correct_patch_option_id="aead_csprng_nonce",
        sample_hash=None,
        curve_info="CURVE: Secp256k1",
        auth_status=None,
        accuracy_rate=None,
        vector_section={
            "heading": "01 // Anatomy of Cipher Misuse & Nonce Reuse",
            "overview": (
                "Strong ciphers fail catastrophically when misused. AES-ECB leaks plaintext "
                "block patterns deterministically, while reusing a nonce in stream/CTR modes "
                "like AES-GCM cancels the keystream via XOR (C1 ⊕ C2 = P1 ⊕ P2)."
            ),
            "anatomy_cards": [
                {
                    "title": "ECB Block Leakage",
                    "tone": "error",
                    "icon": "key",
                    "description": (
                        "Identical 16-byte plaintext blocks encrypt to identical ciphertext "
                        "blocks,"
                        "revealing structural patterns without the key."
                    ),
                },
                {
                    "title": "GCM Nonce Reuse",
                    "tone": "cyan",
                    "icon": "shield",
                    "description": (
                        "Encrypting two messages under the same (Key, Nonce) pair exposes the XOR "
                        "of plaintexts and allows GHASH authentication forgery."
                    ),
                },
                {
                    "title": "Weak Key Exchange",
                    "tone": "volt",
                    "icon": "lock_open",
                    "description": (
                        "Static DH keys without ephemeral ECDHE lack forward secrecy if the "
                        "long-term private key is later compromised."
                    ),
                },
            ],
            "topology_steps": [
                {
                    "label": "Plaintext A & Plaintext B",
                    "value": "Encrypted with identical Nonce 00112233445566778899aabb",
                    "tone": "warning",
                },
                {
                    "label": "Keystream Collision",
                    "value": "C1 = P1 ⊕ KS  |  C2 = P2 ⊕ KS",
                    "tone": "neutral",
                },
                {
                    "label": "Cryptanalysis Result",
                    "value": "C1 ⊕ C2 = P1 ⊕ P2 // KEYSTREAM ELIMINATED",
                    "tone": "error",
                },
            ],
        },
        breach_section={
            "heading": "AEAD Nonce Collision & ECB Analyzer",
            "environment_label": "ENV: CRYPTO_BENCH_HSM",
            "target_endpoint": "/api/v1/labs/cryptography-ciphers/simulate",
            "sandbox_kind": "crypto_ciphers",
            "presets": [
                {
                    "id": "crypto-gcm-reuse",
                    "label": "AES-GCM Reused Nonce",
                    "payload": {
                        "mode": "AES-GCM-REUSED-NONCE",
                        "plaintext_a": "TRANSFER:$5000:TO:ALICE",
                        "plaintext_b": "TRANSFER:$9999:TO:MALLO",
                        "nonce_hex": "00112233445566778899aabb",
                    },
                },
                {
                    "id": "crypto-ecb",
                    "label": "AES-ECB Repeated Blocks",
                    "payload": {
                        "mode": "AES-ECB",
                        "plaintext_a": "ADMIN_GRANTED___ADMIN_GRANTED___",
                        "plaintext_b": "ADMIN_GRANTED___USER_DENIED_____",
                        "nonce_hex": "N/A (STATELESS ECB)",
                    },
                },
                {
                    "id": "crypto-gcm-safe",
                    "label": "AES-256-GCM Unique Nonces",
                    "payload": {
                        "mode": "AES-GCM-UNIQUE-NONCE",
                        "plaintext_a": "TRANSFER:$5000:TO:ALICE",
                        "plaintext_b": "TRANSFER:$5000:TO:ALICE",
                        "nonce_hex": "CSPRNG-96BIT-AUTO",
                    },
                },
            ],
            "default_payload": {
                "mode": "AES-GCM-REUSED-NONCE",
                "plaintext_a": "TRANSFER:$5000:TO:ALICE",
                "plaintext_b": "TRANSFER:$9999:TO:MALLO",
                "nonce_hex": "00112233445566778899aabb",
            },
            "initial_logs": [
                {
                    "tone": "muted",
                    "text": "[18:20:11.02] HSM_ENCLAVE: 256-bit ephemeral test key initialized.",
                },
                {
                    "tone": "cyan",
                    "text": (
                        "[18:20:11.06] READY: Compare ECB, reused-nonce GCM, and CSPRNG unique- "
                        "nonce AEAD."
                    ),
                },
            ],
        },
        patch_section={
            "heading": "Authenticated Encryption (AEAD) Standards",
            "summary": (
                "Always use authenticated encryption (AES-256-GCM or ChaCha20-Poly1305) with a "
                "fresh 96-bit CSPRNG nonce per encryption call and bind metadata via AAD."
            ),
            "insecure_label": "INSECURE: AES-ECB / Hardcoded Static Nonce",
            "insecure_lang": "python / cryptography",
            "insecure_code": (
                "# Vulnerable pattern leakage & keystream reuse:\n"
                "STATIC_NONCE = b'\\x00' * 12\n"
                "ct = AESGCM(key).encrypt(STATIC_NONCE, plaintext, None)"
            ),
            "secure_label": "SECURE: Fresh 96-Bit CSPRNG Nonce + AAD",
            "secure_lang": "python / cryptography",
            "secure_code": (
                "# Unique CSPRNG nonce per message with authenticated context:\n"
                "nonce = secrets.token_bytes(12)\n"
                "ct = AESGCM(key).encrypt(nonce, plaintext, associated_data=tenant_id)"
            ),
            "verification_prompt": (
                "Select the encryption practice that guarantees confidentiality and integrity:"
            ),
            "verification_options": [
                {
                    "id": "aead_csprng_nonce",
                    "label": (
                        "AES-256-GCM / ChaCha20-Poly1305 with unique 96-bit CSPRNG nonce per "
                        "message"
                    ),
                    "description": (
                        "Prevents keystream reuse and authenticates ciphertext + AAD against "
                        "tampering."
                    ),
                },
                {
                    "id": "ecb_with_hmac",
                    "label": "AES-ECB with fixed IV=0",
                    "description": (
                        "Deterministic block cipher still leaks repeated plaintext blocks."
                    ),
                },
                {
                    "id": "xor_pad",
                    "label": "Reuse a 16-byte XOR mask across records",
                    "description": "Allows trivial known-plaintext key recovery.",
                },
            ],
            "checklist": [
                {
                    "id": "cry-chk-1",
                    "title": "1. Unique 96-Bit CSPRNG Nonces",
                    "description": (
                        "Never reuse a (key, nonce) tuple under CTR/GCM; rotate keys before 2^32 "
                        "ops."
                    ),
                    "default_checked": False,
                },
                {
                    "id": "cry-chk-2",
                    "title": "2. Ephemeral ECDHE Forward Secrecy",
                    "description": (
                        "Negotiate per-session keys so past traffic stays safe if identity keys "
                        "leak."
                    ),
                    "default_checked": True,
                },
                {
                    "id": "cry-chk-3",
                    "title": "3. KMS / HSM Key Lifecycle Rotation",
                    "description": "Envelope-encrypt DEKs and enforce automated key versioning.",
                    "default_checked": False,
                },
            ],
        },
        triage_section={
            "heading": "Cryptographic Key Compromise Playbook",
            "summary": (
                "Recovery actions upon detecting nonce reuse, weak cipher usage, or key leakage."
            ),
            "steps": [
                {
                    "step_label": "STEP 01: REVOKE COMPROMISED KMS KEY VERSION",
                    "tag": "KEY ROTATION",
                    "tone": "error",
                    "description": (
                        "Disable the affected key version for encryption and promote a freshly "
                        "generated 256-bit DEK:"
                    ),
                    "command": (
                        "kms-cli key rotate --key-id aead-prod-v3 --disable-previous-encrypt"
                    ),
                },
                {
                    "step_label": "STEP 02: RE-ENCRYPT AFFECTED ARCHIVES",
                    "tag": "DATA REMEDIATION",
                    "tone": "cyan",
                    "description": (
                        "Batch-decrypt legacy ECB or reused-nonce records and re-seal them under "
                        "AES-256-GCM with fresh 96-bit CSPRNG nonces."
                    ),
                },
                {
                    "step_label": "STEP 03: AUDIT HSM ACCESS LOGS",
                    "tag": "FORENSIC TRACE",
                    "tone": "green",
                    "description": (
                        "Verify no unauthorized decrypt or export calls occurred prior to key "
                        "rotation."
                    ),
                },
            ],
        },
    ),
}

LAB_ORDER = [
    "sql-injection",
    "phishing-analysis",
    "password-hash-cracking",
    "network-packet-inspection",
    "cryptography-ciphers",
]


@dataclass(frozen=True)
class ChallengeDefinition:
    """CTF target challenge specification."""

    id: str
    sim_id: str
    category: str
    title: str
    difficulty: str
    description: str
    xp: int
    base_solved_count: int
    flag: str


CHALLENGE_DEFINITIONS: dict[str, ChallengeDefinition] = {
    "ctf-1": ChallengeDefinition(
        id="ctf-1",
        sim_id="CR-014",
        category="CRYPTOGRAPHY",
        title="The Salt Shaker",
        difficulty="HARD",
        description=(
            "Crack salted MD5 legacy authentication digests. Leverage dictionary mutation "
            "rules and rainbow table cross-referencing."
        ),
        xp=250,
        base_solved_count=342,
        flag="flag{salted_md5_cracked}",
    ),
    "ctf-2": ChallengeDefinition(
        id="ctf-2",
        sim_id="WB-882",
        category="WEB CTF",
        title="Token Heist",
        difficulty="MEDIUM",
        description=(
            'Find and exploit insecure JWT signing algorithms (`alg: "none"` bypass) '
            "to forge administrator credentials on the session proxy."
        ),
        xp=300,
        base_solved_count=789,
        flag="flag{jwt_alg_none_bypass}",
    ),
    "ctf-3": ChallengeDefinition(
        id="ctf-3",
        sim_id="FN-901",
        category="FORENSICS",
        title="Wiretap Protocol",
        difficulty="EXPERT",
        description=(
            "Extract administrative session tokens and TLS pre-master secrets embedded "
            "within anomalous ICMP echo request tunnels in a 4GB PCAP capture."
        ),
        xp=400,
        base_solved_count=118,
        flag="flag{icmp_tunnel_exfil}",
    ),
}

INTEL_BRIEFS = [
    {
        "id": "intel-sqli",
        "code": "KB // OWASP-A03",
        "title": "Parameterized Queries & AST Separation",
        "category": "INJECTION DEFENSE",
        "summary": (
            "Bind untrusted input as typed parameters rather than string interpolation so "
            "the database planner compiles SQL structure before data evaluation."
        ),
        "snippet": 'cursor.execute("SELECT * FROM users WHERE email = %s", (email,))',
    },
    {
        "id": "intel-jwt",
        "code": "KB // AUTH-02",
        "title": "JWT Algorithm Allowlisting & Key Pinning",
        "category": "SESSION SECURITY",
        "summary": (
            "Always enforce explicit server-side signature algorithms (e.g. RS256/ES256) "
            "and reject `alg: none` or symmetric key confusion payloads."
        ),
        "snippet": 'jwt.decode(token, PUBLIC_KEY, algorithms=["RS256"])',
    },
    {
        "id": "intel-email",
        "code": "KB // SPF-DKIM",
        "title": "Detecting Homoglyph Spoofing & Header Forgery",
        "category": "EMAIL FORENSICS",
        "summary": (
            "Inspect Return-Path alignment, DMARC policy enforcement, and Punycode (`xn--`) "
            "transformations to flag deceptive lookalike domains."
        ),
        "snippet": "Authentication-Results: spf=fail smtp.mailfrom=xn--pypl-7qa.com",
    },
    {
        "id": "intel-aead",
        "code": "KB // CRYPTO-09",
        "title": "AEAD Nonce Uniqueness & Argon2id Storage",
        "category": "CRYPTOGRAPHIC HYGIENE",
        "summary": (
            "Use memory-hard Argon2id for passwords and fresh 96-bit CSPRNG nonces for "
            "AES-256-GCM so keystreams never collide."
        ),
        "snippet": "AESGCM(key).encrypt(secrets.token_bytes(12), plaintext, aad)",
    },
]
