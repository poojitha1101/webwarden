"""Business logic and persistence services for WebWarden labs, dashboard, and CTF targets."""

from datetime import UTC, datetime
from typing import Any

from fastapi import status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.lab import ActivityEvent, AgentProfile, ChallengeSolve, LabProgress
from app.schemas.platform import (
    ActiveTargetSummary,
    AgentSummary,
    AnatomyCard,
    BreachSection,
    CapabilityMetric,
    ChallengeOut,
    ChecklistItem,
    DailyMissionToggleResponse,
    DailyProtocolOut,
    DashboardResponse,
    FlagSubmitResponse,
    IntelBriefOut,
    IntelResponse,
    LabCardOut,
    LabDetailResponse,
    LabResetResponse,
    LabsCatalogResponse,
    LabSimulateResponse,
    LabVerifyRequest,
    LabVerifyResponse,
    LogEntry,
    PatchOption,
    PatchSection,
    RecentEventOut,
    SimulationPreset,
    StatusResponse,
    TargetsResponse,
    TopologyStep,
    TriageSection,
    TriageStep,
    VectorSection,
)
from app.services.curriculum import (
    CHALLENGE_DEFINITIONS,
    INTEL_BRIEFS,
    LAB_DEFINITIONS,
    LAB_ORDER,
    LabDefinition,
)
from app.services.simulators import SIMULATOR_DISPATCH


def ensure_seeded(db: Session) -> AgentProfile:
    """Seed initial agent profile, lab progress rows, and baseline events idempotently."""
    profile = db.get(AgentProfile, 1)
    if profile is None:
        profile = AgentProfile(
            id=1,
            callsign="AGENT_K09",
            rank_title="SENIOR ANALYST",
            xp=14850,
            xp_today=350,
            level=7,
            level_xp=3700,
            level_xp_target=5000,
            accuracy_rate=94.2,
            streak_days=12,
            global_rank=42,
            daily_mission_accepted=False,
        )
        db.add(profile)

    existing_slugs = set(db.scalars(select(LabProgress.slug)).all())
    for slug in LAB_ORDER:
        if slug not in existing_slugs:
            defn = LAB_DEFINITIONS[slug]
            db.add(
                LabProgress(
                    slug=slug,
                    status=defn.default_status,
                    progress_percent=defn.default_progress,
                    nodes_completed=defn.default_nodes_completed,
                    nodes_total=defn.nodes_total,
                    exploited=defn.default_status == "in_progress",
                    patched=defn.default_status == "completed",
                )
            )

    existing_events = db.scalars(select(ActivityEvent.id).limit(1)).first()
    if existing_events is None:
        db.add_all(
            [
                ActivityEvent(
                    timestamp_label="09:42:11 UTC",
                    badge="SCORE: 100",
                    badge_tone="volt",
                    description=(
                        "Mitigated Reflected XSS attack vector on simulated authorization "
                        "proxy gateway."
                    ),
                ),
                ActivityEvent(
                    timestamp_label="YESTERDAY",
                    badge="FLAG_SECURED",
                    badge_tone="cyan",
                    description=(
                        "Phishing analysis flag: Malicious SPF mismatch detected & quarantined."
                    ),
                ),
                ActivityEvent(
                    timestamp_label="2 DAYS AGO",
                    badge="+250 XP",
                    badge_tone="volt",
                    description=(
                        "Decrypted RSA-2048 challenge payload utilizing co-prime prime "
                        "factorization attack."
                    ),
                ),
            ]
        )

    db.commit()
    db.refresh(profile)
    return profile


def _award_xp(profile: AgentProfile, xp_amount: int) -> None:
    """Award XP and handle level-up rollover."""
    if xp_amount <= 0:
        return
    profile.xp += xp_amount
    profile.xp_today += xp_amount
    profile.level_xp += xp_amount
    while profile.level_xp >= profile.level_xp_target:
        profile.level_xp -= profile.level_xp_target
        profile.level += 1


def _effective_status(defn: LabDefinition, row: LabProgress, agent_level: int) -> str:
    """Compute effective unlock/completion status for a lab."""
    if row.status == "completed":
        return "completed"
    if agent_level < defn.required_level:
        return "locked"
    if row.status == "locked":
        return "unlocked"
    return row.status


def _build_agent_summary(db: Session, profile: AgentProfile) -> AgentSummary:
    completed_in_catalog = len(
        db.scalars(select(LabProgress).where(LabProgress.status == "completed")).all()
    )
    # Baseline historical clears (17) + catalog completed count (1+ -> 18/25 initially)
    labs_cleared = 17 + completed_in_catalog
    pct = min(100, round((profile.level_xp / max(profile.level_xp_target, 1)) * 100))
    return AgentSummary(
        callsign=profile.callsign,
        rank_title=profile.rank_title,
        xp=profile.xp,
        xp_today=profile.xp_today,
        level=profile.level,
        level_xp=profile.level_xp,
        level_xp_target=profile.level_xp_target,
        level_progress_percent=pct,
        labs_cleared=labs_cleared,
        labs_total=25,
        accuracy_rate=profile.accuracy_rate,
        streak_days=profile.streak_days,
        global_rank=profile.global_rank,
        daily_mission_accepted=profile.daily_mission_accepted,
    )


def _build_capabilities(db: Session) -> list[CapabilityMetric]:
    rows = {r.slug: r for r in db.scalars(select(LabProgress)).all()}
    sqli_done = rows.get("sql-injection") and rows["sql-injection"].status == "completed"
    phish_done = rows.get("phishing-analysis") and rows["phishing-analysis"].status == "completed"
    net_done = (
        rows.get("network-packet-inspection")
        and rows["network-packet-inspection"].status == "completed"
    )
    hash_done = (
        rows.get("password-hash-cracking")
        and rows["password-hash-cracking"].status == "completed"
    )
    crypto_done = (
        rows.get("cryptography-ciphers") and rows["cryptography-ciphers"].status == "completed"
    )

    return [
        CapabilityMetric(
            label="Web App Security",
            percent=96 if sqli_done else 88,
            accent="volt",
        ),
        CapabilityMetric(
            label="Social Eng / Phishing",
            percent=94 if phish_done else 91,
            accent="green",
        ),
        CapabilityMetric(
            label="Network Defense",
            percent=90 if net_done else 76,
            accent="cyan",
        ),
        CapabilityMetric(
            label="Cryptography",
            percent=min(98, 62 + (14 if hash_done else 0) + (18 if crypto_done else 0)),
            accent="cyan-soft",
        ),
        CapabilityMetric(
            label="Malware Analysis",
            percent=45,
            accent="crimson",
        ),
    ]


def _recent_events(db: Session, limit: int = 6) -> list[RecentEventOut]:
    rows = db.scalars(select(ActivityEvent).order_by(desc(ActivityEvent.id)).limit(limit)).all()
    return [
        RecentEventOut(
            id=row.id,
            timestamp=row.timestamp_label,
            badge=row.badge,
            badge_tone=row.badge_tone,  # type: ignore[arg-type]
            description=row.description,
        )
        for row in rows
    ]


def get_dashboard_data(db: Session) -> DashboardResponse:
    """Return dashboard summary, active lab, daily protocol, capabilities, and events."""
    profile = ensure_seeded(db)
    progress_rows = {r.slug: r for r in db.scalars(select(LabProgress)).all()}
    sqli_row = progress_rows["sql-injection"]
    active_slug = "sql-injection"
    for slug in LAB_ORDER:
        if progress_rows[slug].status == "in_progress":
            active_slug = slug
            break
    active_defn = LAB_DEFINITIONS[active_slug]
    active_row = progress_rows.get(active_slug, sqli_row)

    return DashboardResponse(
        agent=_build_agent_summary(db, profile),
        active_target=ActiveTargetSummary(
            slug=active_defn.slug,
            lab_ref="NX-409" if active_slug == "sql-injection" else active_defn.vector_code,
            title=f"{active_defn.title.upper()} ({active_defn.code})",
            module_subtitle=active_defn.subtitle,
            progress_percent=active_row.progress_percent,
        ),
        daily_protocol=DailyProtocolOut(
            directive_id="24-B",
            title="Intercept & Sanitize Vulnerable Query String",
            description=(
                "Neutralize active parameter tampering in simulated e-commerce telemetry "
                "API endpoint."
            ),
            reward_xp=150,
            badge_name="BUG BOUNTY",
            expires_in="04:22:15",
            target_slug="sql-injection",
            accepted=profile.daily_mission_accepted,
        ),
        capabilities=_build_capabilities(db),
        recent_events=_recent_events(db, limit=3),
    )


def toggle_daily_mission(db: Session) -> DailyMissionToggleResponse:
    """Toggle daily mission acceptance for the active agent."""
    profile = ensure_seeded(db)
    profile.daily_mission_accepted = not profile.daily_mission_accepted
    db.commit()
    db.refresh(profile)
    return DailyMissionToggleResponse(
        accepted=profile.daily_mission_accepted,
        agent=_build_agent_summary(db, profile),
    )


def get_labs_catalog(
    db: Session, *, category: str | None = None, query: str | None = None
) -> LabsCatalogResponse:
    """Return all labs with live unlock/completion state and optional filtering."""
    profile = ensure_seeded(db)
    rows = {r.slug: r for r in db.scalars(select(LabProgress)).all()}
    q = (query or "").strip().lower()
    cat = (category or "all").strip().lower()

    all_cards: list[LabCardOut] = []
    deployable_count = 0
    completed_count = 0

    for slug in LAB_ORDER:
        defn = LAB_DEFINITIONS[slug]
        row = rows[slug]
        eff_status = _effective_status(defn, row, profile.level)
        if eff_status != "locked":
            deployable_count += 1
        if eff_status == "completed":
            completed_count += 1

        if eff_status == "in_progress":
            action_label = "RESUME LAB"
        elif eff_status == "completed":
            action_label = "REPLAY INTEL"
        elif eff_status == "locked":
            action_label = "LOCKED"
        else:
            action_label = "[LAUNCH LAB]"

        card = LabCardOut(
            id=defn.id,
            slug=defn.slug,
            code=defn.code,
            vector_code=defn.vector_code,
            title=defn.title,
            subtitle=defn.subtitle,
            category=defn.category,  # type: ignore[arg-type]
            xp=defn.xp,
            difficulty=defn.difficulty,  # type: ignore[arg-type]
            duration=defn.duration,
            status=eff_status,  # type: ignore[arg-type]
            progress_percent=row.progress_percent,
            nodes_completed=row.nodes_completed,
            nodes_total=row.nodes_total,
            tags=defn.tags,
            action_label=action_label,
            sample_hash=defn.sample_hash,
            curve_info=defn.curve_info,
            auth_status=defn.auth_status,
            accuracy_rate=defn.accuracy_rate,
            lock_requirement=(
                f"LVL {defn.required_level:02d} REQUIRED" if eff_status == "locked" else None
            ),
            lock_deficit=(
                f"CLEARANCE DEFICIT: NEED +{max(0, profile.level_xp_target - profile.level_xp)} XP"
                if eff_status == "locked"
                else None
            ),
        )
        all_cards.append(card)

    filtered = [
        c
        for c in all_cards
        if (cat == "all" or c.category == cat)
        and (
            q == ""
            or q in c.title.lower()
            or q in c.subtitle.lower()
            or q in c.vector_code.lower()
            or any(q in t.lower() for t in c.tags)
        )
    ]

    return LabsCatalogResponse(
        total_loaded=len(filtered),
        deployable_count=deployable_count,
        completed_count=completed_count,
        labs=filtered,
    )


def _get_unlocked_lab(
    db: Session, slug: str
) -> tuple[AgentProfile, LabDefinition, LabProgress, str]:
    profile = ensure_seeded(db)
    defn = LAB_DEFINITIONS.get(slug)
    if defn is None:
        raise AppError(
            f"Lab '{slug}' not found.",
            code="lab_not_found",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    row = db.scalar(select(LabProgress).where(LabProgress.slug == slug))
    if row is None:
        raise AppError(
            f"Lab progress record missing for '{slug}'.",
            code="lab_missing",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    eff_status = _effective_status(defn, row, profile.level)
    if eff_status == "locked":
        raise AppError(
            f"Lab '{defn.title}' requires clearance Level {defn.required_level:02d}.",
            code="lab_locked",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    return profile, defn, row, eff_status


def get_lab_detail(db: Session, slug: str) -> LabDetailResponse:
    """Return full curriculum, breach simulator config, patch exercise, and triage for a lab."""
    _profile, defn, row, eff_status = _get_unlocked_lab(db, slug)

    v = defn.vector_section
    b = defn.breach_section
    p = defn.patch_section
    t = defn.triage_section

    return LabDetailResponse(
        id=defn.id,
        slug=defn.slug,
        code=defn.code,
        vector_code=defn.vector_code,
        title=defn.title,
        subtitle=defn.subtitle,
        category=defn.category,  # type: ignore[arg-type]
        xp=defn.xp,
        difficulty=defn.difficulty,  # type: ignore[arg-type]
        duration=defn.duration,
        status=eff_status,  # type: ignore[arg-type]
        progress_percent=row.progress_percent,
        nodes_completed=row.nodes_completed,
        nodes_total=row.nodes_total,
        exploited=row.exploited,
        patched=row.patched,
        target_node=defn.target_node,
        target_port=defn.target_port,
        phase_label=defn.phase_label,
        vector_section=VectorSection(
            heading=v["heading"],
            overview=v["overview"],
            anatomy_cards=[AnatomyCard(**c) for c in v["anatomy_cards"]],
            topology_steps=[TopologyStep(**s) for s in v["topology_steps"]],
        ),
        breach_section=BreachSection(
            heading=b["heading"],
            environment_label=b["environment_label"],
            target_endpoint=b["target_endpoint"],
            sandbox_kind=b["sandbox_kind"],
            presets=[SimulationPreset(**pr) for pr in b["presets"]],
            default_payload=b["default_payload"],
            initial_logs=[LogEntry(**lg) for lg in b["initial_logs"]],
        ),
        patch_section=PatchSection(
            heading=p["heading"],
            summary=p["summary"],
            insecure_label=p["insecure_label"],
            insecure_lang=p["insecure_lang"],
            insecure_code=p["insecure_code"],
            secure_label=p["secure_label"],
            secure_lang=p["secure_lang"],
            secure_code=p["secure_code"],
            verification_prompt=p["verification_prompt"],
            verification_options=[PatchOption(**opt) for opt in p["verification_options"]],
            checklist=[ChecklistItem(**chk) for chk in p["checklist"]],
        ),
        triage_section=TriageSection(
            heading=t["heading"],
            summary=t["summary"],
            steps=[TriageStep(**st) for st in t["steps"]],
        ),
    )


def simulate_lab(db: Session, slug: str, payload: dict[str, Any]) -> LabSimulateResponse:
    """Run the lab-specific interactive simulation engine and update run progress."""
    _profile, _defn, row, _eff_status = _get_unlocked_lab(db, slug)
    simulator = SIMULATOR_DISPATCH.get(slug)
    if simulator is None:
        raise AppError(
            f"No simulator registered for '{slug}'.",
            code="simulator_missing",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    result = simulator(payload)
    row.attempts += 1
    if result["exploited"]:
        row.exploited = True
        if row.status == "unlocked":
            row.status = "in_progress"
        row.progress_percent = max(row.progress_percent, 65)
        row.nodes_completed = max(row.nodes_completed, int(row.nodes_total * 0.65))
    elif row.status == "unlocked":
        row.status = "in_progress"
        row.progress_percent = max(row.progress_percent, 25)
        row.nodes_completed = max(row.nodes_completed, int(row.nodes_total * 0.25))

    db.commit()
    db.refresh(row)

    return LabSimulateResponse(
        slug=slug,
        exploited=result["exploited"],
        severity=result["severity"],
        summary=result["summary"],
        preview=result["preview"],
        logs=result["logs"],
        progress_percent=row.progress_percent,
        nodes_completed=row.nodes_completed,
    )


def verify_lab_patch(
    db: Session, slug: str, body: LabVerifyRequest
) -> LabVerifyResponse:
    """Verify the selected patch option for a lab, persist completion, and award XP."""
    profile, defn, row, _eff_status = _get_unlocked_lab(db, slug)

    if body.selected_option_id and body.selected_option_id != defn.correct_patch_option_id:
        return LabVerifyResponse(
            verified=False,
            already_completed=row.status == "completed",
            xp_awarded=0,
            message=(
                "PATCH REJECTED // Selected control still leaves the vulnerability exploitable. "
                "Review the secure diff and retry."
            ),
            lab_status=row.status,
            progress_percent=row.progress_percent,
            nodes_completed=row.nodes_completed,
            agent=_build_agent_summary(db, profile),
        )

    already_completed = row.status == "completed"
    xp_awarded = 0

    if not already_completed:
        row.status = "completed"
        row.patched = True
        row.progress_percent = 100
        row.nodes_completed = row.nodes_total
        row.completed_at = datetime.now(UTC)
        xp_awarded = defn.xp
        _award_xp(profile, xp_awarded)
        db.add(
            ActivityEvent(
                timestamp_label=datetime.now(UTC).strftime("%H:%M:%S UTC"),
                badge=f"+{xp_awarded} XP",
                badge_tone="volt",
                description=f"Patched and verified {defn.title} ({defn.code}) simulation.",
            )
        )
        db.commit()
        db.refresh(profile)
        db.refresh(row)

    return LabVerifyResponse(
        verified=True,
        already_completed=already_completed,
        xp_awarded=xp_awarded,
        message=(
            f"MODULE ALREADY VERIFIED // {defn.title} complete."
            if already_completed
            else f"MODULE COMPLETED // +{xp_awarded} XP RECORDED"
        ),
        lab_status=row.status,
        progress_percent=row.progress_percent,
        nodes_completed=row.nodes_completed,
        agent=_build_agent_summary(db, profile),
    )


def reset_lab_sandbox(db: Session, slug: str) -> LabResetResponse:
    """Reset the sandbox log and runtime state for a lab."""
    _profile, defn, row, _eff_status = _get_unlocked_lab(db, slug)
    if row.status != "completed":
        row.exploited = False
        row.progress_percent = 0
        row.nodes_completed = 0
        row.status = "unlocked"
        db.commit()
        db.refresh(row)

    return LabResetResponse(
        slug=slug,
        progress_percent=row.progress_percent,
        nodes_completed=row.nodes_completed,
        logs=[
            LogEntry(
                tone="muted",
                text=(
                    f"[00:00:00.00] SANDBOX RESET: {defn.title} "
                    "environment restored to pristine state."
                ),
            )
        ],
    )


def get_targets_data(db: Session) -> TargetsResponse:
    """Return CTF targets and weekly wargame telemetry."""
    profile = ensure_seeded(db)
    solved_ids = set(db.scalars(select(ChallengeSolve.challenge_id)).all())

    challenges = [
        ChallengeOut(
            id=c.id,
            sim_id=c.sim_id,
            category=c.category,  # type: ignore[arg-type]
            title=c.title,
            difficulty=c.difficulty,  # type: ignore[arg-type]
            description=c.description,
            xp=c.xp,
            solved_count=c.base_solved_count + (1 if c.id in solved_ids else 0),
            solved_by_user=c.id in solved_ids,
            hint_flag_format=c.flag,
        )
        for c in CHALLENGE_DEFINITIONS.values()
    ]

    return TargetsResponse(
        solve_rate=profile.accuracy_rate,
        active_streak=18,
        multiplier="x1.75",
        global_rank=profile.global_rank,
        weekly_wargame_mitigation_percent=68 + min(15, len(solved_ids) * 5),
        challenges=challenges,
    )


def submit_ctf_flag(db: Session, raw_flag: str) -> FlagSubmitResponse:
    """Validate a submitted CTF flag, persist solve, and award XP."""
    profile = ensure_seeded(db)
    cleaned = raw_flag.strip()
    matched = next(
        (c for c in CHALLENGE_DEFINITIONS.values() if c.flag.lower() == cleaned.lower()),
        None,
    )
    if matched is None:
        return FlagSubmitResponse(
            verified=False,
            already_solved=False,
            message="INVALID SIGNATURE // Flag rejected. Verify target vector and retry.",
            agent=_build_agent_summary(db, profile),
        )

    existing = db.scalar(
        select(ChallengeSolve).where(ChallengeSolve.challenge_id == matched.id)
    )
    if existing is not None:
        return FlagSubmitResponse(
            verified=True,
            already_solved=True,
            challenge_id=matched.id,
            challenge_title=matched.title,
            xp_awarded=0,
            message=f"FLAG ALREADY CAPTURED // {matched.title} previously recorded.",
            agent=_build_agent_summary(db, profile),
        )

    db.add(ChallengeSolve(challenge_id=matched.id))
    _award_xp(profile, matched.xp)
    db.add(
        ActivityEvent(
            timestamp_label=datetime.now(UTC).strftime("%H:%M:%S UTC"),
            badge="FLAG_SECURED",
            badge_tone="cyan",
            description=(
                f"Captured CTF target {matched.title} ({matched.sim_id}) for +{matched.xp} XP."
            ),
        )
    )
    db.commit()
    db.refresh(profile)

    return FlagSubmitResponse(
        verified=True,
        already_solved=False,
        challenge_id=matched.id,
        challenge_title=matched.title,
        xp_awarded=matched.xp,
        message=f"FLAG VERIFIED // {matched.title} (+{matched.xp} XP AWARDED)",
        agent=_build_agent_summary(db, profile),
    )


def get_intel_data() -> IntelResponse:
    """Return knowledge base tactical briefs."""
    return IntelResponse(briefs=[IntelBriefOut(**b) for b in INTEL_BRIEFS])


def get_status_data(db: Session) -> StatusResponse:
    """Return progression telemetry and full mission logbook."""
    profile = ensure_seeded(db)
    solved_count = len(db.scalars(select(ChallengeSolve.id)).all())
    completed_labs = len(
        db.scalars(select(LabProgress.id).where(LabProgress.status == "completed")).all()
    )
    return StatusResponse(
        agent=_build_agent_summary(db, profile),
        badges_earned=min(14, 8 + completed_labs + solved_count),
        badges_total=14,
        capabilities=_build_capabilities(db),
        recent_events=_recent_events(db, limit=10),
    )
