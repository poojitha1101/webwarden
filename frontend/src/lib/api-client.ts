import { appConfig } from "@/lib/config";
import type {
  ApiErrorPayload,
  DailyMissionToggleResponse,
  DashboardResponse,
  FlagSubmitResponse,
  HealthStatus,
  IntelResponse,
  LabDetailResponse,
  LabResetResponse,
  LabsCatalogResponse,
  LabSimulateResponse,
  LabVerifyResponse,
  StatusResponse,
  TargetsResponse,
} from "@/types/api";

export class ApiClientError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details?: unknown;

  constructor(
    message: string,
    status: number,
    code = "api_error",
    details?: unknown,
  ) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

function buildApiUrl(path: string): string {
  const base = appConfig.apiBaseUrl.replace(/\/+$/, "");
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${base}${normalizedPath}`;
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(buildApiUrl(path), {
    ...init,
    headers,
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    let code = "http_error";
    let details: unknown;

    try {
      const payload = (await response.json()) as Partial<ApiErrorPayload>;
      if (payload.error) {
        message = payload.error.message || message;
        code = payload.error.code || code;
        details = payload.error.details;
      }
    } catch {
      // Ignore non-JSON error responses and fall back to status text.
    }

    throw new ApiClientError(message, response.status, code, details);
  }

  return (await response.json()) as T;
}

export function getHealthStatus(): Promise<HealthStatus> {
  return apiRequest<HealthStatus>("/health");
}

export function getDashboard(): Promise<DashboardResponse> {
  return apiRequest<DashboardResponse>("/dashboard");
}

export function toggleDailyMission(): Promise<DailyMissionToggleResponse> {
  return apiRequest<DailyMissionToggleResponse>("/dashboard/daily-mission", {
    method: "POST",
  });
}

export function getLabsCatalog(params?: {
  category?: string;
  q?: string;
}): Promise<LabsCatalogResponse> {
  const search = new URLSearchParams();
  if (params?.category && params.category !== "all") {
    search.set("category", params.category);
  }
  if (params?.q) {
    search.set("q", params.q);
  }
  const qs = search.toString();
  return apiRequest<LabsCatalogResponse>(`/labs${qs ? `?${qs}` : ""}`);
}

export function getLabDetail(slug: string): Promise<LabDetailResponse> {
  return apiRequest<LabDetailResponse>(`/labs/${encodeURIComponent(slug)}`);
}

export function simulateLab(
  slug: string,
  payload: Record<string, unknown>,
): Promise<LabSimulateResponse> {
  return apiRequest<LabSimulateResponse>(
    `/labs/${encodeURIComponent(slug)}/simulate`,
    {
      method: "POST",
      body: JSON.stringify({ payload }),
    },
  );
}

export function verifyLabPatch(
  slug: string,
  selectedOptionId: string | null,
  checklistIds: string[],
): Promise<LabVerifyResponse> {
  return apiRequest<LabVerifyResponse>(
    `/labs/${encodeURIComponent(slug)}/verify`,
    {
      method: "POST",
      body: JSON.stringify({
        selected_option_id: selectedOptionId,
        checklist_ids: checklistIds,
      }),
    },
  );
}

export function resetLabSandbox(slug: string): Promise<LabResetResponse> {
  return apiRequest<LabResetResponse>(
    `/labs/${encodeURIComponent(slug)}/reset`,
    {
      method: "POST",
    },
  );
}

export function getTargets(): Promise<TargetsResponse> {
  return apiRequest<TargetsResponse>("/targets");
}

export function submitCtfFlag(flag: string): Promise<FlagSubmitResponse> {
  return apiRequest<FlagSubmitResponse>("/targets/submit-flag", {
    method: "POST",
    body: JSON.stringify({ flag }),
  });
}

export function getIntelBriefs(): Promise<IntelResponse> {
  return apiRequest<IntelResponse>("/intel");
}

export function getOperationalStatus(): Promise<StatusResponse> {
  return apiRequest<StatusResponse>("/status");
}
