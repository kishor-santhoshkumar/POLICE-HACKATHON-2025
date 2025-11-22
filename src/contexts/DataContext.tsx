import React, { createContext, useContext, useState, ReactNode } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

interface TorNode {
  id: string;
  name: string;
  type: "entry" | "middle" | "exit";
  bandwidth: number;
  fingerprint?: string;
  nickname?: string;
  flags?: string[];
}

interface PcapPacket {
  timestamp: number;
  source: string;
  destination: string;
  protocol: string;
  length: number;
  info?: string;
}

interface CorrelationCandidate {
  rank: number;
  origin_ip: string;
  confidence: number;
  timing_score: number;
  bandwidth_score: number;
  repeat_score: number;
  prior_score: number;
}

interface DataContextType {
  torNodes: TorNode[];
  pcapData: PcapPacket[];
  correlationResults: CorrelationCandidate[];
  correlationCaseId: string | null;
  currentCase: string | null;
  currentJobId: string | null;
  setTorNodes: (nodes: TorNode[]) => void;
  setPcapData: (packets: PcapPacket[]) => void;
  setCorrelationResults: (results: CorrelationCandidate[], caseId: string) => void;
  setCurrentCase: (caseId: string | null) => void;
  setCurrentJobId: (jobId: string | null) => void;
  hasData: boolean;
  apiUrl: string;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export const DataProvider = ({ children }: { children: ReactNode }) => {
  const [torNodes, setTorNodes] = useState<TorNode[]>([]);
  const [pcapData, setPcapData] = useState<PcapPacket[]>([]);
  const [correlationResults, setCorrelationResultsState] = useState<CorrelationCandidate[]>([]);
  const [correlationCaseId, setCorrelationCaseId] = useState<string | null>(null);
  const [currentCase, setCurrentCase] = useState<string | null>(null);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);

  const hasData = torNodes.length > 0 || pcapData.length > 0;

  const setCorrelationResults = (results: CorrelationCandidate[], caseId: string) => {
    setCorrelationResultsState(results);
    setCorrelationCaseId(caseId);
  };

  return (
    <DataContext.Provider
      value={{
        torNodes,
        pcapData,
        correlationResults,
        correlationCaseId,
        currentCase,
        currentJobId,
        setTorNodes,
        setPcapData,
        setCorrelationResults,
        setCurrentCase,
        setCurrentJobId,
        hasData,
        apiUrl: API_URL,
      }}
    >
      {children}
    </DataContext.Provider>
  );
};

export const useData = () => {
  const context = useContext(DataContext);
  if (context === undefined) {
    throw new Error("useData must be used within a DataProvider");
  }
  return context;
};
