import { Server, Database, Activity, FileCheck, Loader2 } from "lucide-react";
import { Card } from "@/components/ui/card";
import { useEffect, useState } from "react";
import { apiClient } from "@/api/client";

export const StatsOverview = () => {
  const [stats, setStats] = useState({
    totalRelays: 0,
    guardRelays: 0,
    exitRelays: 0,
    totalCases: 0,
    totalJobs: 0,
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const [torStats, cases, jobs] = await Promise.all([
          apiClient.getTorStats(),
          apiClient.listCases(),
          apiClient.listCorrelationJobs(),
        ]);

        setStats({
          totalRelays: torStats.total_relays,
          guardRelays: torStats.guard_relays,
          exitRelays: torStats.exit_relays,
          totalCases: cases.length,
          totalJobs: jobs.length,
        });
      } catch (error) {
        console.error("Failed to fetch stats:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
    // Refresh every 30 seconds
    const interval = setInterval(fetchStats, 30000);
    return () => clearInterval(interval);
  }, []);

  const displayStats = [
    { label: "TOR Relays", value: stats.totalRelays, icon: Server, color: "text-primary" },
    { label: "Active Cases", value: stats.totalCases, icon: Database, color: "text-secondary" },
    { label: "Correlation Jobs", value: stats.totalJobs, icon: Activity, color: "text-accent" },
    { label: "Exit Relays", value: stats.exitRelays, icon: FileCheck, color: "text-primary" },
  ];

  if (loading) {
    return (
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <Card key={i} className="p-4 bg-card/80 border-primary/20">
            <div className="flex items-center justify-center h-16">
              <Loader2 className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          </Card>
        ))}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {displayStats.map((stat, idx) => (
        <Card
          key={idx}
          className="p-4 bg-card/80 border-primary/20 hover:border-primary/40 transition-all"
        >
          <div className="flex items-center gap-3">
            <div className={`${stat.color} bg-muted/50 p-2 rounded-lg`}>
              <stat.icon className="h-5 w-5" />
            </div>
            <div>
              <p className="text-2xl font-bold text-foreground">{stat.value}</p>
              <p className="text-xs text-muted-foreground">{stat.label}</p>
            </div>
          </div>
        </Card>
      ))}
    </div>
  );
};
