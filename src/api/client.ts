import { API_ENDPOINTS } from "./config";

export interface Case {
  id: number;
  case_id: string;
  investigator: string;
  description: string;
  created_at: string;
  status: string;
}

export interface TorRelay {
  id: number;
  fingerprint: string;
  ip_address: string;
  nickname: string;
  role_flags: string[];
  bandwidth: number;
  country: string;
  uptime: number;
  first_seen: string;
  last_seen: string;
}

export interface CorrelationCandidate {
  rank: number;
  origin_ip: string;
  confidence: number;
  timing_score: number;
  bandwidth_score: number;
  size_score: number;
  repeat_score: number;
  prior_score: number;
  entry_flow?: any;
  exit_flow?: any;
}

export interface CorrelationResults {
  job_id: string;
  status: string;
  created_at: string;
  completed_at?: string;
  results?: {
    candidates: CorrelationCandidate[];
    total_flows_analyzed: number;
    execution_time_ms: number;
    timestamp: string;
  };
  error_message?: string;
}

export interface GraphData {
  nodes: Array<{
    id: string;
    label: string;
    type: string;
    confidence?: number;
    ip?: string;
    fingerprint?: string;
    country?: string;
  }>;
  edges: Array<{
    source: string;
    target: string;
    weight: number;
    type: string;
  }>;
  case_id: string;
  total_paths: number;
}

export interface TorStats {
  total_relays: number;
  guard_relays: number;
  exit_relays: number;
  last_updated: string;
}

// API Client Functions

export const apiClient = {
  // TOR Topology
  async fetchTorRelays(params?: { role?: string; country?: string; limit?: number }): Promise<TorRelay[]> {
    const queryParams = new URLSearchParams();
    if (params?.role) queryParams.append("role", params.role);
    if (params?.country) queryParams.append("country", params.country);
    if (params?.limit) queryParams.append("limit", params.limit.toString());
    
    const url = `${API_ENDPOINTS.torRelays}${queryParams.toString() ? `?${queryParams}` : ""}`;
    const response = await fetch(url);
    if (!response.ok) throw new Error("Failed to fetch TOR relays");
    return response.json();
  },

  async uploadTorConsensus(file: File): Promise<{ message: string; total: number }> {
    const formData = new FormData();
    formData.append("file", file);
    
    const response = await fetch(API_ENDPOINTS.uploadConsensus, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(errorData.detail || "Failed to upload TOR consensus");
    }
    return response.json();
  },

  async fetchLiveTorData(): Promise<{ message: string; total: number }> {
    const response = await fetch(API_ENDPOINTS.fetchLive, { method: "POST" });
    if (!response.ok) throw new Error("Failed to fetch live TOR data");
    return response.json();
  },

  async getTorStats(): Promise<TorStats> {
    const response = await fetch(API_ENDPOINTS.torStats);
    if (!response.ok) throw new Error("Failed to fetch TOR stats");
    return response.json();
  },

  // Case Management
  async createCase(data: { case_id: string; investigator: string; description: string }): Promise<Case> {
    const response = await fetch(API_ENDPOINTS.createCase, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Failed to create case");
    }
    return response.json();
  },

  async listCases(): Promise<Case[]> {
    const response = await fetch(API_ENDPOINTS.listCases);
    if (!response.ok) throw new Error("Failed to list cases");
    return response.json();
  },

  async uploadPcap(caseId: string, file: File): Promise<{ message: string; file_hash: string; flows_count: number }> {
    const formData = new FormData();
    formData.append("case_id", caseId);
    formData.append("file", file);
    
    const response = await fetch(API_ENDPOINTS.uploadPcap, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(error.detail || "Failed to upload PCAP");
    }
    return response.json();
  },

  // Correlation
  async runCorrelation(caseId: string): Promise<CorrelationResults> {
    const response = await fetch(API_ENDPOINTS.runCorrelation(caseId), {
      method: "POST",
    });
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Failed to start correlation");
    }
    return response.json();
  },

  async getCorrelationResults(jobId: string): Promise<CorrelationResults> {
    const response = await fetch(API_ENDPOINTS.correlationResults(jobId));
    if (!response.ok) throw new Error("Failed to fetch correlation results");
    return response.json();
  },

  async listCorrelationJobs(): Promise<CorrelationResults[]> {
    const response = await fetch(API_ENDPOINTS.listJobs);
    if (!response.ok) throw new Error("Failed to list correlation jobs");
    return response.json();
  },

  // Graph
  async getCaseGraph(caseId: string): Promise<GraphData> {
    const response = await fetch(API_ENDPOINTS.caseGraph(caseId));
    if (!response.ok) throw new Error("Failed to fetch case graph");
    return response.json();
  },

  async getCasePaths(caseId: string, limit: number = 5): Promise<{ paths: any[] }> {
    const response = await fetch(`${API_ENDPOINTS.casePaths(caseId)}?limit=${limit}`);
    if (!response.ok) throw new Error("Failed to fetch case paths");
    return response.json();
  },

  // Reports
  async generateReport(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.generateReport(caseId), {
      method: "POST",
    });
    if (!response.ok) throw new Error("Failed to generate report");
    return response.blob();
  },

  // Export Functions
  async exportGraphPng(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.exportGraphPng(caseId));
    if (!response.ok) throw new Error("Failed to export graph as PNG");
    return response.blob();
  },

  async exportGraphSvg(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.exportGraphSvg(caseId));
    if (!response.ok) throw new Error("Failed to export graph as SVG");
    return response.blob();
  },

  async exportResultsJson(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.exportResultsJson(caseId));
    if (!response.ok) throw new Error("Failed to export results as JSON");
    return response.blob();
  },

  async exportTimelineJson(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.exportTimelineJson(caseId));
    if (!response.ok) throw new Error("Failed to export timeline as JSON");
    return response.blob();
  },

  async exportTimelineCsv(caseId: string): Promise<Blob> {
    const response = await fetch(API_ENDPOINTS.exportTimelineCsv(caseId));
    if (!response.ok) throw new Error("Failed to export timeline as CSV");
    return response.blob();
  },

  // Health Check
  async healthCheck(): Promise<{ status: string }> {
    const response = await fetch(API_ENDPOINTS.health);
    if (!response.ok) throw new Error("Backend is not healthy");
    return response.json();
  },
};
