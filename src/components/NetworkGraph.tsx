import { Network, Activity, Loader2, Eye, EyeOff } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useEffect, useRef, useState } from "react";
import ForceGraph2D from "react-force-graph-2d";
import { useData } from "@/contexts/DataContext";
import { apiClient, GraphData as APIGraphData } from "@/api/client";

interface Node {
  id: string;
  name: string;
  type: "entry" | "middle" | "exit";
  bandwidth: number;
  x?: number;
  y?: number;
}

interface Link {
  source: string;
  target: string;
  value: number;
}

interface GraphData {
  nodes: Node[];
  links: Link[];
}

export const NetworkGraph = () => {
  const graphRef = useRef<any>();
  const [hoveredNode, setHoveredNode] = useState<any>(null);
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 });
  const containerRef = useRef<HTMLDivElement>(null);
  const { currentCase, correlationResults, correlationCaseId } = useData();
  
  const [graphData, setGraphData] = useState<GraphData>({ nodes: [], links: [] });
  const [loading, setLoading] = useState(false);
  const [showTopPathOnly, setShowTopPathOnly] = useState(false);

  // Fetch graph data from API when correlation results change
  useEffect(() => {
    // Only fetch graph if we have correlation results AND they match the current case
    const hasMatchingResults = correlationResults.length > 0 && 
                                currentCase && 
                                correlationCaseId === currentCase;
    
    console.log('[NetworkGraph] Debug:', {
      correlationResultsCount: correlationResults.length,
      currentCase,
      correlationCaseId,
      hasMatchingResults
    });
    
    if (hasMatchingResults) {
      const fetchGraphData = async () => {
        setLoading(true);
        console.log('[NetworkGraph] Fetching graph for case:', currentCase);
        try {
          const data = await apiClient.getCaseGraph(currentCase);
          console.log('[NetworkGraph] Graph data received:', data);
          
          // Transform API data to graph format
          const nodes = data.nodes.map(node => {
            let nodeType: "entry" | "middle" | "exit" = "middle";
            
            // Map backend types to frontend types
            if (node.type === "origin") nodeType = "entry";  // Origin is shown as entry (green)
            else if (node.type === "entry") nodeType = "entry";  // Entry relay (green)
            else if (node.type === "middle") nodeType = "middle";  // Middle relay (blue)
            else if (node.type === "exit") nodeType = "exit";  // Exit relay (orange)
            else if (node.type === "destination") nodeType = "exit";  // Destination (orange)
            
            return {
              id: node.id,
              name: node.label,
              type: nodeType,
              bandwidth: node.confidence ? node.confidence * 100 : 50,
            };
          });

          const links = data.edges.map(edge => ({
            source: edge.source,
            target: edge.target,
            value: edge.weight * 10,
          }));

          setGraphData({ nodes, links });
        } catch (error: any) {
          // 404 means no correlation results yet - this is normal
          if (error.message?.includes('404') || error.message?.includes('not found')) {
            console.log('No graph data available yet - run correlation first');
          } else {
            console.error('Failed to fetch graph data:', error);
          }
          // Keep empty graph on error
          setGraphData({ nodes: [], links: [] });
        } finally {
          setLoading(false);
        }
      };

      fetchGraphData();
    } else if (correlationResults.length > 0 && correlationCaseId !== currentCase) {
      // Clear graph if correlation results don't match current case
      setGraphData({ nodes: [], links: [] });
    }
  }, [currentCase, correlationResults, correlationCaseId]);

  // Update dimensions on resize
  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        const { width } = containerRef.current.getBoundingClientRect();
        setDimensions({ width, height: Math.min(500, width * 0.625) });
      }
    };

    updateDimensions();
    window.addEventListener("resize", updateDimensions);
    return () => window.removeEventListener("resize", updateDimensions);
  }, []);

  const getNodeColor = (node: Node) => {
    const colors = {
      entry: "#4ade80", // green/accent
      middle: "#38bdf8", // cyan/secondary
      exit: "#fb923c", // orange
    };
    return colors[node.type];
  };

  const getNodeSize = (node: Node) => {
    return 3 + (node.bandwidth / 100) * 5;
  };

  return (
    <Card className="p-6 bg-card/80 border-primary/20">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-foreground flex items-center gap-2">
          <Network className="h-5 w-5 text-primary" />
          Network Topology
          {hoveredNode && (
            <span className="text-sm font-normal text-muted-foreground ml-2">
              {hoveredNode.name} ({hoveredNode.type})
            </span>
          )}
        </h2>
        <Button
          variant="outline"
          size="sm"
          onClick={() => setShowTopPathOnly(!showTopPathOnly)}
          className="gap-2"
        >
          {showTopPathOnly ? <Eye className="h-4 w-4" /> : <EyeOff className="h-4 w-4" />}
          {showTopPathOnly ? "Show All" : "Top Path Only"}
        </Button>
      </div>

      <div
        ref={containerRef}
        className="relative rounded-lg border border-border overflow-hidden bg-background/50"
        style={{ height: dimensions.height }}
      >
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <Loader2 className="h-8 w-8 animate-spin text-primary" />
          </div>
        ) : graphData.nodes.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center px-8">
            <Network className="h-16 w-16 text-muted-foreground/50 mb-4" />
            <p className="text-lg font-medium text-foreground mb-2">No Network Graph Available</p>
            <p className="text-sm text-muted-foreground max-w-md">
              {correlationResults.length > 0 && correlationCaseId !== currentCase
                ? "Correlation results are from a different case. Run analysis for the current case to see the graph."
                : "The network graph will appear after you run correlation analysis and get results with probable origin candidates."}
            </p>
            <p className="text-xs text-muted-foreground mt-2">
              {currentCase ? "Upload data and click 'Run Analysis' to generate the graph." : "Create a case first to get started."}
            </p>
          </div>
        ) : (
          <ForceGraph2D
          ref={graphRef}
          graphData={graphData}
          width={dimensions.width}
          height={dimensions.height}
          backgroundColor="rgba(0,0,0,0)"
          nodeLabel={(node: any) => `${node.name} (${node.type})`}
          nodeColor={(node: any) => getNodeColor(node as Node)}
          nodeVal={(node: any) => getNodeSize(node as Node)}
          nodeCanvasObject={(node: any, ctx, globalScale) => {
            const label = node.name;
            const fontSize = 12 / globalScale;
            ctx.font = `${fontSize}px Sans-Serif`;
            
            // Draw node with glow effect
            const size = getNodeSize(node);
            ctx.beginPath();
            ctx.arc(node.x, node.y, size, 0, 2 * Math.PI, false);
            
            // Glow effect
            ctx.shadowColor = getNodeColor(node);
            ctx.shadowBlur = 10;
            ctx.fillStyle = getNodeColor(node);
            ctx.fill();
            
            // Reset shadow for text
            ctx.shadowBlur = 0;
            
            // Draw label
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillStyle = "rgba(180, 250, 255, 0.9)";
            ctx.fillText(label, node.x, node.y + size + fontSize);
          }}
          linkColor={() => "rgba(74, 222, 128, 0.2)"}
          linkWidth={(link: any) => link.value * 0.5}
          linkDirectionalParticles={2}
          linkDirectionalParticleWidth={2}
          linkDirectionalParticleSpeed={0.005}
          linkDirectionalParticleColor={() => "rgba(74, 222, 128, 0.6)"}
          onNodeHover={(node: any) => setHoveredNode(node as Node | null)}
          onNodeClick={(node: any) => {
            console.log("Clicked node:", node);
          }}
          cooldownTicks={100}
          onEngineStop={() => graphRef.current?.zoomToFit(400)}
        />
        )}

        {/* Legend */}
        <div className="absolute bottom-4 left-4 bg-card/90 backdrop-blur-sm border border-border rounded-lg p-3 text-xs space-y-1">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-[#4ade80]" />
            <span className="text-foreground">Entry Nodes</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-[#38bdf8]" />
            <span className="text-foreground">Middle Nodes</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-[#fb923c]" />
            <span className="text-foreground">Exit Nodes</span>
          </div>
        </div>

        {/* Activity indicator */}
        <div className="absolute top-4 right-4 flex items-center gap-2 bg-card/90 backdrop-blur-sm border border-border rounded-lg px-3 py-2">
          <Activity className="h-4 w-4 text-primary animate-pulse" />
          <span className="text-xs text-foreground">Live Network</span>
        </div>
      </div>
    </Card>
  );
};
