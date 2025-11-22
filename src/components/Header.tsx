import { Shield, AlertTriangle } from "lucide-react";
import { Badge } from "@/components/ui/badge";

export const Header = () => {
  return (
    <header className="border-b border-border bg-card/50 backdrop-blur-sm">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Shield className="h-8 w-8 text-primary" />
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-foreground">
                TOR Network Analyzer
              </h1>
              <p className="text-sm text-muted-foreground">
                Tamil Nadu Police — Forensic Training Edition
              </p>
            </div>
          </div>
          <Badge variant="destructive" className="flex items-center gap-1">
            <AlertTriangle className="h-3 w-3" />
            For Lawful Forensic Use Only
          </Badge>
        </div>
      </div>
      <div className="bg-yellow-50 dark:bg-yellow-900/20 border-b border-yellow-200 dark:border-yellow-800">
        <div className="container mx-auto px-6 py-2">
          <p className="text-xs text-yellow-800 dark:text-yellow-200 text-center">
            <strong>DISCLAIMER:</strong> This tool uses public TOR data and user-supplied logs. It does not break TOR encryption. For authorized personnel only.
          </p>
        </div>
      </div>
    </header>
  );
};
