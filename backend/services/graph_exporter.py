import io
import networkx as nx
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from typing import Dict, Any

def export_graph_png(results: Dict[str, Any], case_id: str) -> bytes:
    """Generate PNG image of the correlation graph"""
    candidates = results.get("candidates", [])
    
    if not candidates:
        # Return empty graph image
        fig, ax = plt.subplots(figsize=(10, 8))
        ax.text(0.5, 0.5, 'No correlation results available', 
                ha='center', va='center', fontsize=14)
        ax.axis('off')
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        plt.close()
        buf.seek(0)
        return buf.read()
    
    # Build graph
    G = nx.DiGraph()
    
    # Add nodes and edges from candidates
    for idx, candidate in enumerate(candidates[:10]):
        origin = candidate["origin_ip"]
        entry_ip = candidate.get("entry_flow", {}).get("dst_ip", f"entry_{idx}")
        exit_ip = candidate.get("exit_flow", {}).get("src_ip", f"exit_{idx}")
        dest_ip = candidate.get("exit_flow", {}).get("dst_ip", f"dest_{idx}")
        
        # Add nodes
        G.add_node(origin, node_type='origin', confidence=candidate["confidence"])
        G.add_node(entry_ip, node_type='entry')
        G.add_node(f"middle_{idx}", node_type='middle')
        G.add_node(exit_ip, node_type='exit')
        G.add_node(dest_ip, node_type='destination')
        
        # Add edges
        G.add_edge(origin, entry_ip, weight=candidate["confidence"])
        G.add_edge(entry_ip, f"middle_{idx}", weight=candidate["confidence"])
        G.add_edge(f"middle_{idx}", exit_ip, weight=candidate["confidence"])
        G.add_edge(exit_ip, dest_ip, weight=candidate["confidence"])
    
    # Create visualization
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Node colors by type
    node_colors = []
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type', 'unknown')
        if node_type == 'origin':
            node_colors.append('#4ade80')  # green
        elif node_type == 'entry':
            node_colors.append('#4ade80')  # green
        elif node_type == 'middle':
            node_colors.append('#38bdf8')  # blue
        elif node_type == 'exit':
            node_colors.append('#fb923c')  # orange
        elif node_type == 'destination':
            node_colors.append('#fb923c')  # orange
        else:
            node_colors.append('#gray')
    
    # Draw
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                          node_size=800, alpha=0.9, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold', ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color='#4ade80', 
                          width=2, alpha=0.6, arrows=True,
                          arrowsize=20, ax=ax)
    
    ax.set_title(f'TOR Network Correlation Graph - {case_id}', 
                fontsize=16, fontweight='bold', pad=20)
    ax.axis('off')
    
    # Legend
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', 
                  markerfacecolor='#4ade80', markersize=10, label='Origin/Entry'),
        plt.Line2D([0], [0], marker='o', color='w', 
                  markerfacecolor='#38bdf8', markersize=10, label='Middle Relay'),
        plt.Line2D([0], [0], marker='o', color='w', 
                  markerfacecolor='#fb923c', markersize=10, label='Exit/Destination')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    
    # Save to bytes
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight', 
               facecolor='white', edgecolor='none')
    plt.close()
    buf.seek(0)
    
    return buf.read()

def export_graph_svg(results: Dict[str, Any], case_id: str) -> str:
    """Generate SVG vector image of the correlation graph"""
    candidates = results.get("candidates", [])
    
    if not candidates:
        # Return empty SVG
        return '''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600">
  <text x="400" y="300" text-anchor="middle" font-size="16">
    No correlation results available
  </text>
</svg>'''
    
    # Build graph (same as PNG)
    G = nx.DiGraph()
    
    for idx, candidate in enumerate(candidates[:10]):
        origin = candidate["origin_ip"]
        entry_ip = candidate.get("entry_flow", {}).get("dst_ip", f"entry_{idx}")
        exit_ip = candidate.get("exit_flow", {}).get("src_ip", f"exit_{idx}")
        dest_ip = candidate.get("exit_flow", {}).get("dst_ip", f"dest_{idx}")
        
        G.add_node(origin, node_type='origin', confidence=candidate["confidence"])
        G.add_node(entry_ip, node_type='entry')
        G.add_node(f"middle_{idx}", node_type='middle')
        G.add_node(exit_ip, node_type='exit')
        G.add_node(dest_ip, node_type='destination')
        
        G.add_edge(origin, entry_ip, weight=candidate["confidence"])
        G.add_edge(entry_ip, f"middle_{idx}", weight=candidate["confidence"])
        G.add_edge(f"middle_{idx}", exit_ip, weight=candidate["confidence"])
        G.add_edge(exit_ip, dest_ip, weight=candidate["confidence"])
    
    # Create SVG visualization
    fig, ax = plt.subplots(figsize=(14, 10))
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    node_colors = []
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type', 'unknown')
        if node_type in ['origin', 'entry']:
            node_colors.append('#4ade80')
        elif node_type == 'middle':
            node_colors.append('#38bdf8')
        else:
            node_colors.append('#fb923c')
    
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                          node_size=800, alpha=0.9, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight='bold', ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color='#4ade80', 
                          width=2, alpha=0.6, arrows=True,
                          arrowsize=20, ax=ax)
    
    ax.set_title(f'TOR Network Correlation Graph - {case_id}', 
                fontsize=16, fontweight='bold', pad=20)
    ax.axis('off')
    
    # Save to SVG
    buf = io.StringIO()
    plt.savefig(buf, format='svg', bbox_inches='tight', 
               facecolor='white', edgecolor='none')
    plt.close()
    buf.seek(0)
    
    return buf.read()
