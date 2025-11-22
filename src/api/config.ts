export const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const API_ENDPOINTS = {
  // TOR Topology
  torRelays: `${API_URL}/api/tor/relays`,
  torRelay: (fingerprint: string) => `${API_URL}/api/tor/relay/${fingerprint}`,
  uploadConsensus: `${API_URL}/api/tor/upload-consensus`,
  fetchLive: `${API_URL}/api/tor/fetch-live`,
  torStats: `${API_URL}/api/tor/stats`,
  
  // Data Ingestion
  createCase: `${API_URL}/api/ingest/case`,
  uploadPcap: `${API_URL}/api/ingest/upload`,
  listCases: `${API_URL}/api/ingest/cases`,
  caseFlows: (caseId: string) => `${API_URL}/api/ingest/case/${caseId}/flows`,
  
  // Correlation
  runCorrelation: (caseId: string) => `${API_URL}/api/correlate/run?case_id=${caseId}`,
  correlationResults: (jobId: string) => `${API_URL}/api/correlate/${jobId}/results`,
  listJobs: `${API_URL}/api/correlate/jobs`,
  
  // Graph
  caseGraph: (caseId: string) => `${API_URL}/api/graph/${caseId}`,
  casePaths: (caseId: string) => `${API_URL}/api/graph/${caseId}/paths`,
  
  // Reports
  generateReport: (caseId: string) => `${API_URL}/api/reports/generate/${caseId}`,
  listReports: (caseId: string) => `${API_URL}/api/reports/list/${caseId}`,
  
  // Export
  exportGraphPng: (caseId: string) => `${API_URL}/api/export/${caseId}/graph/png`,
  exportGraphSvg: (caseId: string) => `${API_URL}/api/export/${caseId}/graph/svg`,
  exportResultsJson: (caseId: string) => `${API_URL}/api/export/${caseId}/results.json`,
  exportTimelineJson: (caseId: string) => `${API_URL}/api/export/${caseId}/timeline.json`,
  exportTimelineCsv: (caseId: string) => `${API_URL}/api/export/${caseId}/timeline.csv`,
  
  // Health
  health: `${API_URL}/health`,
};
