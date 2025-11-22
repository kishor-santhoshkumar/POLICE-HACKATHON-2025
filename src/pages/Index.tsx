import { Header } from "@/components/Header";
import { UploadSection } from "@/components/UploadSection";
import { NetworkGraph } from "@/components/NetworkGraph";
import { TimelineView } from "@/components/TimelineView";
import { CorrelationResults } from "@/components/CorrelationResults";
import { StatsOverview } from "@/components/StatsOverview";

const Index = () => {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <Header />
      
      <main className="container mx-auto px-6 py-8 space-y-6 flex-1">
        <StatsOverview />
        
        <UploadSection />
        
        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <NetworkGraph />
            <TimelineView />
          </div>
          
          <div className="lg:col-span-1">
            <CorrelationResults />
          </div>
        </div>
      </main>

      <footer className="border-t border-border bg-card/50 mt-auto">
        <div className="container mx-auto px-6 py-4">
          <p className="text-xs text-center text-muted-foreground">
            <strong>For lawful digital forensic use only.</strong> This system uses public TOR data and investigator-supplied logs. 
            It performs statistical correlation and does not break TOR encryption. 
            Developed for Tamil Nadu Police Forensic Training Division.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default Index;
