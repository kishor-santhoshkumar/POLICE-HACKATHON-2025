import { Upload, FileJson, FileCode, Download, PlayCircle, Loader2, FolderPlus } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import { useData } from "@/contexts/DataContext";
import { useRef, useState } from "react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { apiClient } from "@/api/client";

export const UploadSection = () => {
  const { toast } = useToast();
  const { currentCase, setCurrentCase } = useData();
  const torInputRef = useRef<HTMLInputElement>(null);
  const pcapInputRef = useRef<HTMLInputElement>(null);
  
  const [isCreatingCase, setIsCreatingCase] = useState(false);
  const [showCaseDialog, setShowCaseDialog] = useState(false);
  const [caseForm, setCaseForm] = useState({
    case_id: "",
    investigator: "",
    description: "",
  });
  
  const [uploadingTor, setUploadingTor] = useState(false);
  const [uploadingPcap, setUploadingPcap] = useState(false);
  const [runningDemo, setRunningDemo] = useState(false);

  const handleCreateCase = async () => {
    if (!caseForm.case_id || !caseForm.investigator) {
      toast({
        title: "Validation Error",
        description: "Case ID and Investigator are required",
        variant: "destructive",
      });
      return;
    }

    setIsCreatingCase(true);
    try {
      const newCase = await apiClient.createCase(caseForm);
      setCurrentCase(newCase.case_id);
      toast({
        title: "Case Created",
        description: `Case ${newCase.case_id} created successfully`,
      });
      setShowCaseDialog(false);
      setCaseForm({ case_id: "", investigator: "", description: "" });
    } catch (error: any) {
      toast({
        title: "Error",
        description: error.message || "Failed to create case",
        variant: "destructive",
      });
    } finally {
      setIsCreatingCase(false);
    }
  };

  const handleTorFile = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploadingTor(true);
    try {
      const result = await apiClient.uploadTorConsensus(file);
      toast({
        title: "TOR Consensus Uploaded",
        description: `Successfully imported ${result.total} relays`,
      });
    } catch (error: any) {
      toast({
        title: "Upload Error",
        description: error.message || "Failed to upload TOR consensus",
        variant: "destructive",
      });
    } finally {
      setUploadingTor(false);
      if (torInputRef.current) torInputRef.current.value = "";
    }
  };

  const handlePcapFile = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!currentCase) {
      toast({
        title: "No Case Selected",
        description: "Please create a case first",
        variant: "destructive",
      });
      return;
    }

    setUploadingPcap(true);
    try {
      const result = await apiClient.uploadPcap(currentCase, file);
      toast({
        title: "Flow Data Uploaded",
        description: `Successfully imported ${result.flows_count} flows`,
      });
    } catch (error: any) {
      toast({
        title: "Upload Error",
        description: error.message || "Failed to upload flow data",
        variant: "destructive",
      });
    } finally {
      setUploadingPcap(false);
      if (pcapInputRef.current) pcapInputRef.current.value = "";
    }
  };

  const handleFetchLiveTor = async () => {
    setUploadingTor(true);
    try {
      const result = await apiClient.fetchLiveTorData();
      toast({
        title: "Live TOR Data Fetched",
        description: `Successfully fetched ${result.total} relays from Onionoo`,
      });
    } catch (error: any) {
      toast({
        title: "Fetch Error",
        description: error.message || "Failed to fetch live TOR data",
        variant: "destructive",
      });
    } finally {
      setUploadingTor(false);
    }
  };

  const handleRunSampleInvestigation = async () => {
    setRunningDemo(true);
    try {
      // Step 1: Create demo case
      const demoCase = await apiClient.createCase({
        case_id: `DEMO-${Date.now()}`,
        investigator: "Demo Officer",
        description: "Sample investigation for training purposes",
      });
      setCurrentCase(demoCase.case_id);

      // Step 2: Upload sample TOR consensus
      const torResponse = await fetch("/samples/tor_consensus_sample.json");
      const torBlob = await torResponse.blob();
      const torFile = new File([torBlob], "tor_consensus_sample.json", { type: "application/json" });
      await apiClient.uploadTorConsensus(torFile);

      // Step 3: Upload sample flows
      const flowResponse = await fetch("/samples/demo_flows.json");
      const flowBlob = await flowResponse.blob();
      const flowFile = new File([flowBlob], "demo_flows.json", { type: "application/json" });
      await apiClient.uploadPcap(demoCase.case_id, flowFile);

      toast({
        title: "Sample Investigation Started",
        description: `Demo case ${demoCase.case_id} created with sample data. Run correlation to see results.`,
      });
    } catch (error: any) {
      toast({
        title: "Demo Error",
        description: error.message || "Failed to run sample investigation",
        variant: "destructive",
      });
    } finally {
      setRunningDemo(false);
    }
  };

  return (
    <Card className="p-6 bg-gradient-cyber border-primary/20">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-foreground flex items-center gap-2">
          <Upload className="h-5 w-5 text-primary" />
          Data Sources
        </h2>
        <div className="flex gap-2">
          <Button
            variant="default"
            size="sm"
            className="gap-2"
            onClick={handleRunSampleInvestigation}
            disabled={runningDemo}
          >
            {runningDemo ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <PlayCircle className="h-4 w-4" />
            )}
            Run Sample Investigation
          </Button>
        </div>
      </div>

      {/* Current Case Display */}
      <div className="mb-4 p-3 bg-muted/50 rounded-lg border border-border">
        <div className="flex items-center justify-between">
          <div>
            <span className="text-sm text-muted-foreground">Current Case: </span>
            <span className="text-sm font-medium text-foreground">
              {currentCase || "No case selected"}
            </span>
          </div>
          <Button
            variant="outline"
            size="sm"
            className="gap-2"
            onClick={() => setShowCaseDialog(true)}
          >
            <FolderPlus className="h-4 w-4" />
            New Case
          </Button>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        {/* TOR Consensus Upload */}
        <div className="border border-border rounded-lg p-4 hover:border-primary/50 transition-colors bg-card/50">
          <div className="flex items-center gap-3 mb-2">
            <FileJson className="h-5 w-5 text-accent" />
            <h3 className="font-medium text-foreground">TOR Consensus Data</h3>
          </div>
          <p className="text-sm text-muted-foreground mb-3">
            Upload TOR relay consensus or fetch live data
          </p>
          <Input
            ref={torInputRef}
            type="file"
            accept=".json"
            onChange={handleTorFile}
            className="hidden"
            disabled={uploadingTor}
          />
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              className="flex-1"
              onClick={() => torInputRef.current?.click()}
              disabled={uploadingTor}
            >
              {uploadingTor ? (
                <Loader2 className="h-4 w-4 animate-spin mr-2" />
              ) : (
                <Upload className="h-4 w-4 mr-2" />
              )}
              Upload File
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={handleFetchLiveTor}
              disabled={uploadingTor}
            >
              {uploadingTor ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Download className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>

        {/* PCAP/Flow Upload */}
        <div className="border border-border rounded-lg p-4 hover:border-primary/50 transition-colors bg-card/50">
          <div className="flex items-center gap-3 mb-2">
            <FileCode className="h-5 w-5 text-secondary" />
            <h3 className="font-medium text-foreground">Network Flow Data</h3>
          </div>
          <p className="text-sm text-muted-foreground mb-3">
            Upload PCAP or flow JSON (requires active case)
          </p>
          <Input
            ref={pcapInputRef}
            type="file"
            accept=".json,.pcap,.pcapng"
            onChange={handlePcapFile}
            className="hidden"
            disabled={uploadingPcap || !currentCase}
          />
          <Button
            variant="outline"
            size="sm"
            className="w-full"
            onClick={() => pcapInputRef.current?.click()}
            disabled={uploadingPcap || !currentCase}
          >
            {uploadingPcap ? (
              <Loader2 className="h-4 w-4 animate-spin mr-2" />
            ) : (
              <Upload className="h-4 w-4 mr-2" />
            )}
            Upload File
          </Button>
        </div>
      </div>

      {/* Create Case Dialog */}
      <Dialog open={showCaseDialog} onOpenChange={setShowCaseDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create New Case</DialogTitle>
            <DialogDescription>
              Enter case details for chain of custody tracking
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="case_id">Case ID *</Label>
              <Input
                id="case_id"
                placeholder="CASE-2024-001"
                value={caseForm.case_id}
                onChange={(e) => setCaseForm({ ...caseForm, case_id: e.target.value })}
              />
            </div>
            <div>
              <Label htmlFor="investigator">Investigator Name *</Label>
              <Input
                id="investigator"
                placeholder="Officer Name"
                value={caseForm.investigator}
                onChange={(e) => setCaseForm({ ...caseForm, investigator: e.target.value })}
              />
            </div>
            <div>
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                placeholder="Case description..."
                value={caseForm.description}
                onChange={(e) => setCaseForm({ ...caseForm, description: e.target.value })}
              />
            </div>
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => setShowCaseDialog(false)}
            >
              Cancel
            </Button>
            <Button
              onClick={handleCreateCase}
              disabled={isCreatingCase}
            >
              {isCreatingCase && <Loader2 className="h-4 w-4 animate-spin mr-2" />}
              Create Case
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </Card>
  );
};
