"""Pydantic request and response schemas for WebWarden platform API."""

from typing import Any, Literal

from pydantic import BaseModel, Field


class AgentSummary(BaseModel):
    """Agent progression and telemetry summary."""

    callsign: str
    rank_title: str
    xp: int
    xp_today: int
    level: int
    level_xp: int
    level_xp_target: int
    level_progress_percent: int
    labs_cleared: int
    labs_total: int
    accuracy_rate: float
    streak_days: int
    global_rank: int
    daily_mission_accepted: bool


class CapabilityMetric(BaseModel):
    """Skill domain readiness score."""

    label: str
    percent: int
    accent: Literal["volt", "green", "cyan", "cyan-soft", "crimson"]


class RecentEventOut(BaseModel):
    """Telemetry feed item."""

    id: int
    timestamp: str
    badge: str
    badge_tone: Literal["volt", "cyan", "green"]
    description: str


class DailyProtocolOut(BaseModel):
    """Daily challenge directive card."""

    directive_id: str
    title: str
    description: str
    reward_xp: int
    badge_name: str
    expires_in: str
    target_slug: str
    accepted: bool


class ActiveTargetSummary(BaseModel):
    """Active in-progress lab summary shown on dashboard."""

    slug: str
    lab_ref: str
    title: str
    module_subtitle: str
    progress_percent: int


class DashboardResponse(BaseModel):
    """Complete payload for the dashboard screen."""

    agent: AgentSummary
    active_target: ActiveTargetSummary
    daily_protocol: DailyProtocolOut
    capabilities: list[CapabilityMetric]
    recent_events: list[RecentEventOut]


class DailyMissionToggleResponse(BaseModel):
    """Updated daily mission acceptance state."""

    accepted: bool
    agent: AgentSummary


class LabCardOut(BaseModel):
    """Catalog representation for each cybersecurity training lab."""

    id: str
    slug: str
    code: str
    vector_code: str
    title: str
    subtitle: str
    category: Literal["web", "network", "crypto", "human"]
    xp: int
    difficulty: Literal["EASY", "MED", "HARD", "EXPERT"]
    duration: str
    status: Literal["in_progress", "completed", "unlocked", "locked"]
    progress_percent: int
    nodes_completed: int
    nodes_total: int
    tags: list[str]
    action_label: str
    sample_hash: str | None = None
    curve_info: str | None = None
    auth_status: str | None = None
    accuracy_rate: str | None = None
    lock_requirement: str | None = None
    lock_deficit: str | None = None


class LabsCatalogResponse(BaseModel):
    """List of labs plus aggregate pool metadata."""

    total_loaded: int
    deployable_count: int
    completed_count: int
    labs: list[LabCardOut]


class AnatomyCard(BaseModel):
    """Vector anatomy breakdown card."""

    title: str
    tone: Literal["error", "cyan", "volt", "green"]
    icon: Literal["lock_open", "database", "terminal", "mail", "key", "router", "shield"]
    description: str


class TopologyStep(BaseModel):
    """Step in a lab's exploit topology diagram."""

    label: str
    value: str
    tone: Literal["neutral", "warning", "error", "cyan", "volt"]


class VectorSection(BaseModel):
    """Tab 01 content for a lab."""

    heading: str
    overview: str
    anatomy_cards: list[AnatomyCard]
    topology_steps: list[TopologyStep]


class SimulationPreset(BaseModel):
    """Quick-fill preset for a lab's breach simulator."""

    id: str
    label: str
    payload: dict[str, str]


class LogEntry(BaseModel):
    """Terminal or IDS log output line."""

    tone: Literal["muted", "green", "error", "volt", "cyan"]
    text: str


class BreachSection(BaseModel):
    """Tab 02 configuration for a lab."""

    heading: str
    environment_label: str
    target_endpoint: str
    sandbox_kind: Literal[
        "sqli",
        "phishing",
        "hash_cracking",
        "packet_inspection",
        "crypto_ciphers",
    ]
    presets: list[SimulationPreset]
    default_payload: dict[str, str]
    initial_logs: list[LogEntry]


class PatchOption(BaseModel):
    """Interactive remediation choice."""

    id: str
    label: str
    description: str


class ChecklistItem(BaseModel):
    """Defense-in-depth checklist item."""

    id: str
    title: str
    description: str
    default_checked: bool = False


class PatchSection(BaseModel):
    """Tab 03 remediation and verification content."""

    heading: str
    summary: str
    insecure_label: str
    insecure_lang: str
    insecure_code: str
    secure_label: str
    secure_lang: str
    secure_code: str
    verification_prompt: str
    verification_options: list[PatchOption]
    checklist: list[ChecklistItem]


class TriageStep(BaseModel):
    """Step in post-breach forensics playbook."""

    step_label: str
    tag: str
    tone: Literal["error", "cyan", "green", "volt"]
    description: str
    command: str | None = None


class TriageSection(BaseModel):
    """Tab 04 post-incident triage content."""

    heading: str
    summary: str
    steps: list[TriageStep]


class LabDetailResponse(BaseModel):
    """Complete interactive workspace specification for a specific lab."""

    id: str
    slug: str
    code: str
    vector_code: str
    title: str
    subtitle: str
    category: Literal["web", "network", "crypto", "human"]
    xp: int
    difficulty: Literal["EASY", "MED", "HARD", "EXPERT"]
    duration: str
    status: Literal["in_progress", "completed", "unlocked", "locked"]
    progress_percent: int
    nodes_completed: int
    nodes_total: int
    exploited: bool
    patched: bool
    target_node: str
    target_port: str
    phase_label: str
    vector_section: VectorSection
    breach_section: BreachSection
    patch_section: PatchSection
    triage_section: TriageSection


class LabSimulateRequest(BaseModel):
    """Input payload submitted to a lab's interactive breach simulator."""

    payload: dict[str, Any] = Field(default_factory=dict)


class LabSimulateResponse(BaseModel):
    """Structured simulation result returned to the frontend terminal/visualizer."""

    slug: str
    exploited: bool
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL", "SAFE"]
    summary: str
    preview: dict[str, Any]
    logs: list[LogEntry]
    progress_percent: int
    nodes_completed: int


class LabVerifyRequest(BaseModel):
    """Remediation choice submitted for patch verification."""

    selected_option_id: str | None = None
    checklist_ids: list[str] = Field(default_factory=list)


class LabVerifyResponse(BaseModel):
    """Result of verifying a lab's defense patch."""

    verified: bool
    already_completed: bool
    xp_awarded: int
    message: str
    lab_status: str
    progress_percent: int
    nodes_completed: int
    agent: AgentSummary


class LabResetResponse(BaseModel):
    """Result of resetting a lab sandbox."""

    slug: str
    progress_percent: int
    nodes_completed: int
    logs: list[LogEntry]


class ChallengeOut(BaseModel):
    """CTF challenge item."""

    id: str
    sim_id: str
    category: Literal["WEB CTF", "FORENSICS", "REVERSE ENG", "CRYPTOGRAPHY"]
    title: str
    difficulty: Literal["MEDIUM", "HARD", "EXPERT"]
    description: str
    xp: int
    solved_count: int
    solved_by_user: bool
    hint_flag_format: str


class TargetsResponse(BaseModel):
    """Complete payload for the Targets & CTF screen."""

    solve_rate: float
    active_streak: int
    multiplier: str
    global_rank: int
    weekly_wargame_mitigation_percent: int
    challenges: list[ChallengeOut]


class FlagSubmitRequest(BaseModel):
    """Flag submission request."""

    flag: str = Field(min_length=1, max_length=200)


class FlagSubmitResponse(BaseModel):
    """Result of validating a CTF flag."""

    verified: bool
    already_solved: bool
    challenge_id: str | None = None
    challenge_title: str | None = None
    xp_awarded: int = 0
    message: str
    agent: AgentSummary


class IntelBriefOut(BaseModel):
    """Knowledge base brief item."""

    id: str
    code: str
    title: str
    category: str
    summary: str
    snippet: str


class IntelResponse(BaseModel):
    """Knowledge base response."""

    briefs: list[IntelBriefOut]


class StatusResponse(BaseModel):
    """Progression and telemetry view payload."""

    agent: AgentSummary
    badges_earned: int
    badges_total: int
    capabilities: list[CapabilityMetric]
    recent_events: list[RecentEventOut]
