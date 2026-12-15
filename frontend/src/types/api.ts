export interface HealthStatus {
  status: string;
  app: string;
}

export interface ApiErrorDetail {
  code: string;
  message: string;
  details?: unknown;
}

export interface ApiErrorPayload {
  error: ApiErrorDetail;
}

export interface AgentSummary {
  callsign: string;
  rank_title: string;
  xp: number;
  xp_today: number;
  level: number;
  level_xp: number;
  level_xp_target: number;
  level_progress_percent: number;
  labs_cleared: number;
  labs_total: number;
  accuracy_rate: number;
  streak_days: number;
  global_rank: number;
  daily_mission_accepted: boolean;
}

export interface CapabilityMetric {
  label: string;
  percent: number;
  accent: "volt" | "green" | "cyan" | "cyan-soft" | "crimson";
}

export interface RecentEventOut {
  id: number;
  timestamp: string;
  badge: string;
  badge_tone: "volt" | "cyan" | "green";
  description: string;
}

export interface DailyProtocolOut {
  directive_id: string;
  title: string;
  description: string;
  reward_xp: number;
  badge_name: string;
  expires_in: string;
  target_slug: string;
  accepted: boolean;
}

export interface ActiveTargetSummary {
  slug: string;
  lab_ref: string;
  title: string;
  module_subtitle: string;
  progress_percent: number;
}

export interface DashboardResponse {
  agent: AgentSummary;
  active_target: ActiveTargetSummary;
  daily_protocol: DailyProtocolOut;
  capabilities: CapabilityMetric[];
  recent_events: RecentEventOut[];
}

export interface DailyMissionToggleResponse {
  accepted: boolean;
  agent: AgentSummary;
}

export type LabCategory = "web" | "network" | "crypto" | "human";
export type LabDifficulty = "EASY" | "MED" | "HARD" | "EXPERT";
export type LabStatus = "in_progress" | "completed" | "unlocked" | "locked";

export interface LabCardOut {
  id: string;
  slug: string;
  code: string;
  vector_code: string;
  title: string;
  subtitle: string;
  category: LabCategory;
  xp: number;
  difficulty: LabDifficulty;
  duration: string;
  status: LabStatus;
  progress_percent: number;
  nodes_completed: number;
  nodes_total: number;
  tags: string[];
  action_label: string;
  sample_hash?: string | null;
  curve_info?: string | null;
  auth_status?: string | null;
  accuracy_rate?: string | null;
  lock_requirement?: string | null;
  lock_deficit?: string | null;
}

export interface LabsCatalogResponse {
  total_loaded: number;
  deployable_count: number;
  completed_count: number;
  labs: LabCardOut[];
}

export interface AnatomyCard {
  title: string;
  tone: "error" | "cyan" | "volt" | "green";
  icon: "lock_open" | "database" | "terminal" | "mail" | "key" | "router" | "shield";
  description: string;
}

export interface TopologyStep {
  label: string;
  value: string;
  tone: "neutral" | "warning" | "error" | "cyan" | "volt";
}

export interface VectorSection {
  heading: string;
  overview: string;
  anatomy_cards: AnatomyCard[];
  topology_steps: TopologyStep[];
}

export interface SimulationPreset {
  id: string;
  label: string;
  payload: Record<string, string>;
}

export interface LogEntry {
  tone: "muted" | "green" | "error" | "volt" | "cyan";
  text: string;
}

export type SandboxKind =
  | "sqli"
  | "phishing"
  | "hash_cracking"
  | "packet_inspection"
  | "crypto_ciphers";

export interface BreachSection {
  heading: string;
  environment_label: string;
  target_endpoint: string;
  sandbox_kind: SandboxKind;
  presets: SimulationPreset[];
  default_payload: Record<string, string>;
  initial_logs: LogEntry[];
}

export interface PatchOption {
  id: string;
  label: string;
  description: string;
}

export interface ChecklistItem {
  id: string;
  title: string;
  description: string;
  default_checked: boolean;
}

export interface PatchSection {
  heading: string;
  summary: string;
  insecure_label: string;
  insecure_lang: string;
  insecure_code: string;
  secure_label: string;
  secure_lang: string;
  secure_code: string;
  verification_prompt: string;
  verification_options: PatchOption[];
  checklist: ChecklistItem[];
}

export interface TriageStep {
  step_label: string;
  tag: string;
  tone: "error" | "cyan" | "green" | "volt";
  description: string;
  command?: string | null;
}

export interface TriageSection {
  heading: string;
  summary: string;
  steps: TriageStep[];
}

export interface LabDetailResponse {
  id: string;
  slug: string;
  code: string;
  vector_code: string;
  title: string;
  subtitle: string;
  category: LabCategory;
  xp: number;
  difficulty: LabDifficulty;
  duration: string;
  status: LabStatus;
  progress_percent: number;
  nodes_completed: number;
  nodes_total: number;
  exploited: boolean;
  patched: boolean;
  target_node: string;
  target_port: string;
  phase_label: string;
  vector_section: VectorSection;
  breach_section: BreachSection;
  patch_section: PatchSection;
  triage_section: TriageSection;
}

export interface LabSimulateResponse {
  slug: string;
  exploited: boolean;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL" | "SAFE";
  summary: string;
  preview: Record<string, unknown>;
  logs: LogEntry[];
  progress_percent: number;
  nodes_completed: number;
}

export interface LabVerifyResponse {
  verified: boolean;
  already_completed: boolean;
  xp_awarded: number;
  message: string;
  lab_status: string;
  progress_percent: number;
  nodes_completed: number;
  agent: AgentSummary;
}

export interface LabResetResponse {
  slug: string;
  progress_percent: number;
  nodes_completed: number;
  logs: LogEntry[];
}

export interface ChallengeOut {
  id: string;
  sim_id: string;
  category: "WEB CTF" | "FORENSICS" | "REVERSE ENG" | "CRYPTOGRAPHY";
  title: string;
  difficulty: "MEDIUM" | "HARD" | "EXPERT";
  description: string;
  xp: number;
  solved_count: number;
  solved_by_user: boolean;
  hint_flag_format: string;
}

export interface TargetsResponse {
  solve_rate: number;
  active_streak: number;
  multiplier: string;
  global_rank: number;
  weekly_wargame_mitigation_percent: number;
  challenges: ChallengeOut[];
}

export interface FlagSubmitResponse {
  verified: boolean;
  already_solved: boolean;
  challenge_id?: string | null;
  challenge_title?: string | null;
  xp_awarded: number;
  message: string;
  agent: AgentSummary;
}

export interface IntelBriefOut {
  id: string;
  code: string;
  title: string;
  category: string;
  summary: string;
  snippet: string;
}

export interface IntelResponse {
  briefs: IntelBriefOut[];
}

export interface StatusResponse {
  agent: AgentSummary;
  badges_earned: number;
  badges_total: number;
  capabilities: CapabilityMetric[];
  recent_events: RecentEventOut[];
}
