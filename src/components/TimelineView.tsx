import { Clock, TrendingUp, AlertCircle } from "lucide-react";
import { Card } from "@/components/ui/card";
import { useData } from "@/contexts/DataContext";
import { useMemo } from "react";

export const TimelineView = () => {
  const { correlationResults, currentCase } = useData();

  // Generate timeline from correlation results
  const timelineData = useMemo(() => {
    if (correlationResults.length === 0) return [];

    // Create a simple visualization showing correlation events
    // In a real implementation, this would parse timestamps from correlation results
    const buckets = 10;
    const data = new Array(buckets).fill(0);
    
    // Distribute correlation results across timeline
    correlationResults.forEach((result, idx) => {
      const bucketIndex = Math.floor((idx / correlationResults.length) * buckets);
      data[Math.min(bucketIndex, buckets - 1)] += result.confidence * 100;
    });

    const maxCount = Math.max(...data, 1);
    return data.map(count => (count / maxCount) * 100);
  }, [correlationResults]);

  return (
    <Card className="p-6 bg-card/80 border-primary/20">
      <h2 className="text-xl font-semibold mb-4 text-foreground flex items-center gap-2">
        <Clock className="h-5 w-5 text-primary" />
        Activity Timeline
      </h2>
      <div className="h-48 bg-muted/30 rounded-lg border border-border flex items-center justify-center relative overflow-hidden">
        {timelineData.length > 0 ? (
          <div className="w-full h-full flex items-end justify-around gap-2 p-4">
            {timelineData.map((height, idx) => (
              <div
                key={idx}
                className="flex-1 bg-primary/60 rounded-t transition-all hover:bg-primary"
                style={{ height: `${Math.max(5, height)}%` }}
                title={`Time bucket ${idx + 1}`}
              />
            ))}
          </div>
        ) : (
          <>
            <div className="absolute inset-0 bg-[linear-gradient(90deg,transparent,hsl(var(--primary)/0.1),transparent)] animate-pulse" />
            <div className="relative z-10 text-center px-8">
              <AlertCircle className="h-12 w-12 text-muted-foreground/50 mx-auto mb-2" />
              <p className="text-muted-foreground font-medium">No Timeline Data</p>
              <p className="text-sm text-muted-foreground mt-1">
                {currentCase 
                  ? "Run correlation analysis to see the activity timeline" 
                  : "Create a case and upload data to get started"}
              </p>
            </div>
          </>
        )}
      </div>
    </Card>
  );
};
