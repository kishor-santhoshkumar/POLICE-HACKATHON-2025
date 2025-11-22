import { Brain, Zap, AlertTriangle, Play, Loader2, Download, ChevronDown, ChevronUp, FileJson, FileImage, FileSpreadsheet } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { useData } from "@/contexts/DataContext";
import { useState, useEffect } from "react";
import { apiClient, CorrelationCandidate } from "@/api/client";
import { useToast } from "@/hooks/use-toast";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";

export const CorrelationResults = () => {
  const { currentCase, currentJobId, setCurrentJobId, setCorrelationResults, correlationCaseId } = useData();
  const { toast } = useToast();
  
  const [running, setRunning] = useState(false);
  const [polling, setPolling] = useState(false);
  const [candidates, setCandidates] = useState<CorrelationCandidate[]>([]);
  const [jobStatus, setJobStatus] = useState<string>("");
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null);
  const [generatingReport, setGeneratingReport] = useState(false);
  const [exportingGraph, setExportingGraph] = useState<string | null>(null);
  const [exportingData, setExportingData] = useState<string | null>(null);

  useEffect(() => {
    if (currentJobId && polling) {
      const interval = setInterval(async () => {
        try {
          const result = await apiClient.getCorrelationResults(currentJobId);
          setJobStatus(result.status);
          
          if (result.status === "completed" && result.results) {
            setCandidates(result.results.candidates);
            if (currentCase) {
              setCorrelationResults(result.results.candidates, currentCase); // Update context with case ID!
            }
            setPolling(false);
            toast({
              title: "Correlation Complete",
              description: `Found ${result.results.candidates.length} probable origin candidates`,
            });
          } else if (result.status === "failed") {
            setPolling(false);
            toast({
              title: "Correlation Failed",
              description: result.error_message || "Unknown error",
              variant: "destructive",
            });
          }
        } catch (error: any) {
          console.error("Polling error:", error);
        }
      }, 2000);

      return () => clearInterval(interval);
    }
  }, [currentJobId, polling, toast]);

  const handleRunCorrelation = async () => {
    if (!currentCase) {
      toast({
        title: "No Case Selected",
        description: "Please create a case and upload data first",
        variant: "destructive",
      });
      return;
    }

    setRunning(true);
    try {
      const job = await apiClient.runCorrelation(currentCase);
      setCurrentJobId(job.job_id);
      setJobStatus("running");
      setPolling(true);
      toast({
        title: "Correlation Started",
        description: "Analysis is running in the background...",
      });
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to start correlation",
        variant: "destructive",
      });
    } finally {
      setRunning(false);
    }
  };

  const handleGenerateReport = async () => {
    if (!currentCase) return;

    setGeneratingReport(true);
    try {
      const blob = await apiClient.generateReport(currentCase);
      downloadBlob(blob, `TN_Police_Forensic_Report_${currentCase}.pdf`);
      
      toast({
        title: "Report Generated",
        description: "PDF report downloaded successfully",
      });
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to generate report",
        variant: "destructive",
      });
    } finally {
      setGeneratingReport(false);
    }
  };

  const downloadBlob = (blob: Blob, filename: string) => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
  };

  const handleExportGraphPng = async () => {
    if (!currentCase) return;
    setExportingGraph("png");
    try {
      const blob = await apiClient.exportGraphPng(currentCase);
      downloadBlob(blob, `${currentCase}_graph.png`);
      toast({ title: "Graph Exported", description: "PNG image downloaded" });
    } catch (error: any) {
      toast({ title: "Error", description: error.message, variant: "destructive" });
    } finally {
      setExportingGraph(null);
    }
  };

  const handleExportGraphSvg = async () => {
    if (!currentCase) return;
    setExportingGraph("svg");
    try {
      const blob = await apiClient.exportGraphSvg(currentCase);
      downloadBlob(blob, `${currentCase}_graph.svg`);
      toast({ title: "Graph Exported", description: "SVG image downloaded" });
    } catch (error: any) {
      toast({ title: "Error", description: error.message, variant: "destructive" });
    } finally {
      setExportingGraph(null);
    }
  };

  const handleExportResultsJson = async () => {
    if (!currentCase) return;
    setExportingData("results");
    try {
      const blob = await apiClient.exportResultsJson(currentCase);
      downloadBlob(blob, `${currentCase}_results.json`);
      toast({ title: "Results Exported", description: "JSON file downloaded" });
    } catch (error: any) {
      toast({ title: "Error", description: error.message, variant: "destructive" });
    } finally {
      setExportingData(null);
    }
  };

  const handleExportTimelineJson = async () => {
    if (!currentCase) return;
    setExportingData("timeline-json");
    try {
      const blob = await apiClient.exportTimelineJson(currentCase);
      downloadBlob(blob, `${currentCase}_timeline.json`);
      toast({ title: "Timeline Exported", description: "JSON file downloaded" });
    } catch (error: any) {
      toast({ title: "Error", description: error.message, variant: "destructive" });
    } finally {
      setExportingData(null);
    }
  };

  const handleExportTimelineCsv = async () => {
    if (!currentCase) return;
    setExportingData("timeline-csv");
    try {
      const blob = await apiClient.exportTimelineCsv(currentCase);
      downloadBlob(blob, `${currentCase}_timeline.csv`);
      toast({ title: "Timeline Exported", description: "CSV file downloaded" });
    } catch (error: any) {
      toast({ title: "Error", description: error.message, variant: "destructive" });
    } finally {
      setExportingData(null);
    }
  };

  return (
    <Card className="p-6 bg-gradient-cyber border-primary/20">
      <div className="mb-4">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-xl font-semibold text-foreground flex items-center gap-2">
            <Brain className="h-5 w-5 text-accent" />
            Correlation Analysis
          </h2>
          <Button
            size="sm"
            onClick={handleRunCorrelation}
            disabled={!currentCase || running || polling}
          >
            {running || polling ? (
              <Loader2 className="h-4 w-4 animate-spin mr-2" />
            ) : (
              <Play className="h-4 w-4 mr-2" />
            )}
            Run Analysis
          </Button>
        </div>

        {/* Export Section */}
        {candidates.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-medium text-muted-foreground mb-2">Export Options:</p>
            <div className="grid grid-cols-2 gap-2">
              <Button
                size="sm"
                variant="outline"
                onClick={handleGenerateReport}
                disabled={generatingReport}
                className="text-xs"
              >
                {generatingReport ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <Download className="h-3 w-3 mr-1" />
                )}
                PDF Report
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={handleExportGraphPng}
                disabled={exportingGraph === "png"}
                className="text-xs"
              >
                {exportingGraph === "png" ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <FileImage className="h-3 w-3 mr-1" />
                )}
                Graph PNG
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={handleExportGraphSvg}
                disabled={exportingGraph === "svg"}
                className="text-xs"
              >
                {exportingGraph === "svg" ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <FileImage className="h-3 w-3 mr-1" />
                )}
                Graph SVG
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={handleExportResultsJson}
                disabled={exportingData === "results"}
                className="text-xs"
              >
                {exportingData === "results" ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <FileJson className="h-3 w-3 mr-1" />
                )}
                Results JSON
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={handleExportTimelineJson}
                disabled={exportingData === "timeline-json"}
                className="text-xs"
              >
                {exportingData === "timeline-json" ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <FileJson className="h-3 w-3 mr-1" />
                )}
                Timeline JSON
              </Button>
              <Button
                size="sm"
                variant="outline"
                onClick={handleExportTimelineCsv}
                disabled={exportingData === "timeline-csv"}
                className="text-xs"
              >
                {exportingData === "timeline-csv" ? (
                  <Loader2 className="h-3 w-3 animate-spin mr-1" />
                ) : (
                  <FileSpreadsheet className="h-3 w-3 mr-1" />
                )}
                Timeline CSV
              </Button>
            </div>
          </div>
        )}
      </div>

      {jobStatus && (
        <div className="mb-4 p-3 bg-muted/50 rounded-lg border border-border">
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Status:</span>
            <Badge variant={jobStatus === "completed" ? "default" : jobStatus === "failed" ? "destructive" : "secondary"}>
              {jobStatus}
            </Badge>
          </div>
        </div>
      )}
      
      <div className="space-y-3">
        {candidates.length > 0 ? (
          <>
            <h3 className="text-sm font-medium text-foreground mb-2">Probable Origin IPs</h3>
            {candidates.map((candidate, idx) => (
              <Collapsible
                key={idx}
                open={expandedIndex === idx}
                onOpenChange={() => setExpandedIndex(expandedIndex === idx ? null : idx)}
              >
                <div className="bg-card/50 border border-border rounded-lg hover:border-primary/50 transition-all">
                  <div className="p-4">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <Badge variant="outline" className="text-xs">#{candidate.rank}</Badge>
                        <Zap className="h-4 w-4 text-primary" />
                        <span className="font-medium text-foreground font-mono">{candidate.origin_ip}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-bold text-accent">
                          {(candidate.confidence * 100).toFixed(1)}%
                        </span>
                        <CollapsibleTrigger asChild>
                          <Button variant="ghost" size="sm">
                            {expandedIndex === idx ? (
                              <ChevronUp className="h-4 w-4" />
                            ) : (
                              <ChevronDown className="h-4 w-4" />
                            )}
                          </Button>
                        </CollapsibleTrigger>
                      </div>
                    </div>
                    <Progress value={candidate.confidence * 100} className="h-2" />
                  </div>
                  
                  <CollapsibleContent>
                    <div className="px-4 pb-4 pt-2 border-t border-border">
                      <p className="text-xs font-medium text-foreground mb-2">Score Breakdown:</p>
                      <div className="grid grid-cols-2 gap-2 text-xs">
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Timing:</span>
                          <span className="font-medium">{candidate.timing_score.toFixed(3)}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Bandwidth:</span>
                          <span className="font-medium">{candidate.bandwidth_score.toFixed(3)}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Size Match:</span>
                          <span className="font-medium">{candidate.size_score?.toFixed(3) || "N/A"}</span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-muted-foreground">Repeat:</span>
                          <span className="font-medium">{candidate.repeat_score.toFixed(3)}</span>
                        </div>
                        <div className="flex justify-between col-span-2">
                          <span className="text-muted-foreground">Prior Probability:</span>
                          <span className="font-medium">{candidate.prior_score.toFixed(3)}</span>
                        </div>
                      </div>
                    </div>
                  </CollapsibleContent>
                </div>
              </Collapsible>
            ))}
          </>
        ) : (
          <div className="bg-muted/30 border border-border rounded-lg p-4 flex items-start gap-3">
            <AlertTriangle className="h-5 w-5 text-secondary mt-0.5" />
            <div>
              <p className="text-sm font-medium text-foreground">No Results Yet</p>
              <p className="text-xs text-muted-foreground mt-1">
                {currentCase 
                  ? "Upload TOR consensus and flow data, then run correlation analysis"
                  : "Create a case and upload data to begin analysis"}
              </p>
            </div>
          </div>
        )}
      </div>
    </Card>
  );
};
