import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class CorrelationEngine:
    def __init__(self, time_window_seconds: int = 300):
        self.time_window_seconds = time_window_seconds
    
    def correlate_flows(self, flows: List[Dict], relays: List[Dict]) -> List[Dict]:
        """
        Correlate flows with TOR relays to find probable origin IPs
        
        This is a simplified educational model that demonstrates correlation concepts.
        Real-world TOR correlation is significantly more complex and often infeasible.
        """
        candidates = []
        
        # Find potential exit flows (flows to known exit relays)
        exit_relays = [r for r in relays if "Exit" in r.get("role_flags", [])]
        exit_ips = {r["ip_address"] for r in exit_relays}
        
        exit_flows = [f for f in flows if f["dst_ip"] in exit_ips]
        
        logger.info(f"Found {len(exit_flows)} potential exit flows")
        
        # For each exit flow, find potential entry flows
        for exit_flow in exit_flows[:10]:  # Limit for demo
            exit_time = exit_flow["first_seen"]
            
            # Find flows within time window that could be entry points
            potential_entries = [
                f for f in flows 
                if abs((f["first_seen"] - exit_time).total_seconds()) < self.time_window_seconds
                and f["src_ip"] != exit_flow["src_ip"]
            ]
            
            # Score each potential entry
            for entry_flow in potential_entries[:5]:  # Top 5 per exit
                score = self._calculate_correlation_score(entry_flow, exit_flow, relays)
                
                if score["confidence"] > 0.1:  # Threshold
                    candidates.append({
                        "origin_ip": entry_flow["src_ip"],
                        "exit_ip": exit_flow["dst_ip"],
                        "entry_flow": entry_flow,
                        "exit_flow": exit_flow,
                        **score
                    })
        
        # Rank and deduplicate
        candidates.sort(key=lambda x: x["confidence"], reverse=True)
        
        # Group by origin IP and take best score
        seen_ips = set()
        unique_candidates = []
        for c in candidates:
            if c["origin_ip"] not in seen_ips:
                seen_ips.add(c["origin_ip"])
                unique_candidates.append(c)
        
        return unique_candidates[:10]  # Top 10
    
    def _calculate_correlation_score(self, entry_flow: Dict, exit_flow: Dict, relays: List[Dict]) -> Dict:
        """Calculate Bayesian-inspired correlation score"""
        
        # Timing score (closer in time = higher score)
        time_delta = abs((entry_flow["first_seen"] - exit_flow["first_seen"]).total_seconds())
        timing_score = max(0, 1 - (time_delta / self.time_window_seconds))
        
        # Flow size similarity
        entry_bytes = entry_flow.get("byte_count", 0)
        exit_bytes = exit_flow.get("byte_count", 0)
        
        if entry_bytes > 0 and exit_bytes > 0:
            size_ratio = min(entry_bytes, exit_bytes) / max(entry_bytes, exit_bytes)
            size_score = size_ratio
        else:
            size_score = 0.5
        
        # Bandwidth weight (higher bandwidth relays more likely)
        exit_relay = next((r for r in relays if r["ip_address"] == exit_flow["dst_ip"]), None)
        if exit_relay:
            # Normalize bandwidth (assume max 10MB/s)
            bandwidth_score = min(1.0, exit_relay.get("bandwidth", 0) / (10 * 1024 * 1024))
        else:
            bandwidth_score = 0.5
        
        # Repeat score (simplified - in real system would check historical patterns)
        repeat_score = 0.3  # Placeholder
        
        # Prior score (based on relay characteristics)
        prior_score = bandwidth_score * 0.7 + 0.3
        
        # Posterior (simplified Bayesian)
        likelihood = (timing_score * 0.4 + size_score * 0.3 + repeat_score * 0.3)
        confidence = prior_score * likelihood
        
        return {
            "confidence": round(confidence, 4),
            "timing_score": round(timing_score, 4),
            "bandwidth_score": round(bandwidth_score, 4),
            "size_score": round(size_score, 4),
            "repeat_score": round(repeat_score, 4),
            "prior_score": round(prior_score, 4)
        }
