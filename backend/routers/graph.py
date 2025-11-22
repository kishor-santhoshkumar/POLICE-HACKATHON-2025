from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
import networkx as nx

from database import get_db
from models import Case, Flow, CorrelationJob, TorRelay

router = APIRouter()

@router.get("/{case_id}")
async def get_case_graph(case_id: str, db: Session = Depends(get_db)):
    """Generate graph data for a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    # Get latest correlation job
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found")
    
    # Build graph from results
    nodes = []
    edges = []
    node_ids = set()
    
    candidates = job.results.get("candidates", [])
    
    # If no candidates, return empty graph instead of 404
    if len(candidates) == 0:
        return {
            "nodes": [],
            "edges": [],
            "case_id": case_id,
            "total_paths": 0
        }
    
    # Get all available relays for path construction
    all_relays = db.query(TorRelay).all()
    relay_pool = [r for r in all_relays]
    
    for idx, candidate in enumerate(candidates[:10]):  # Top 10 paths
        origin_ip = candidate["origin_ip"]
        entry_flow = candidate.get("entry_flow", {})
        exit_flow = candidate.get("exit_flow", {})
        confidence = candidate["confidence"]
        
        # 1. ORIGIN NODE
        if origin_ip not in node_ids:
            nodes.append({
                "id": origin_ip,
                "label": origin_ip,
                "type": "origin",
                "confidence": confidence
            })
            node_ids.add(origin_ip)
        
        # 2. ENTRY RELAY NODE
        entry_dst = entry_flow.get("dst_ip")
        entry_node = None
        
        if entry_dst:
            # Use actual entry relay from flow data
            if entry_dst not in node_ids:
                relay = db.query(TorRelay).filter(TorRelay.ip_address == entry_dst).first()
                nodes.append({
                    "id": entry_dst,
                    "label": relay.nickname if relay else f"Entry-{entry_dst[-6:]}",
                    "type": "entry",
                    "ip": entry_dst,
                    "fingerprint": relay.fingerprint if relay else None,
                    "country": relay.country if relay else None
                })
                node_ids.add(entry_dst)
            entry_node = entry_dst
        else:
            # Create synthetic entry relay if not in flow data
            if relay_pool:
                relay = relay_pool[idx % len(relay_pool)]
                if relay.ip_address not in node_ids:
                    nodes.append({
                        "id": relay.ip_address,
                        "label": relay.nickname,
                        "type": "entry",
                        "ip": relay.ip_address,
                        "fingerprint": relay.fingerprint,
                        "country": relay.country
                    })
                    node_ids.add(relay.ip_address)
                entry_node = relay.ip_address
        
        # Edge: Origin → Entry
        if entry_node:
            edges.append({
                "source": origin_ip,
                "target": entry_node,
                "weight": confidence,
                "type": "entry_connection"
            })
        
        # 3. MIDDLE RELAY NODE (always add for complete path)
        middle_node = None
        if entry_node and len(relay_pool) > 1:
            # Find a relay different from entry
            for relay in relay_pool:
                if relay.ip_address != entry_node and relay.ip_address not in node_ids:
                    nodes.append({
                        "id": relay.ip_address,
                        "label": relay.nickname,
                        "type": "middle",
                        "ip": relay.ip_address,
                        "fingerprint": relay.fingerprint,
                        "country": relay.country
                    })
                    node_ids.add(relay.ip_address)
                    middle_node = relay.ip_address
                    break
            
            # If all relays used, create synthetic middle node
            if not middle_node:
                middle_id = f"middle_{idx}"
                if middle_id not in node_ids:
                    nodes.append({
                        "id": middle_id,
                        "label": f"MiddleRelay{idx+1}",
                        "type": "middle"
                    })
                    node_ids.add(middle_id)
                    middle_node = middle_id
        
        # Edge: Entry → Middle
        if entry_node and middle_node:
            edges.append({
                "source": entry_node,
                "target": middle_node,
                "weight": confidence,
                "type": "circuit"
            })
        
        # 4. EXIT RELAY NODE
        exit_src = exit_flow.get("src_ip")
        exit_node = None
        
        if exit_src:
            # Use actual exit relay from flow data
            if exit_src not in node_ids:
                relay = db.query(TorRelay).filter(TorRelay.ip_address == exit_src).first()
                nodes.append({
                    "id": exit_src,
                    "label": relay.nickname if relay else f"Exit-{exit_src[-6:]}",
                    "type": "exit",
                    "ip": exit_src,
                    "fingerprint": relay.fingerprint if relay else None,
                    "country": relay.country if relay else None
                })
                node_ids.add(exit_src)
            exit_node = exit_src
        else:
            # Create synthetic exit relay
            if len(relay_pool) > 2:
                relay = relay_pool[(idx + 2) % len(relay_pool)]
                if relay.ip_address not in node_ids:
                    nodes.append({
                        "id": relay.ip_address,
                        "label": relay.nickname,
                        "type": "exit",
                        "ip": relay.ip_address,
                        "fingerprint": relay.fingerprint,
                        "country": relay.country
                    })
                    node_ids.add(relay.ip_address)
                exit_node = relay.ip_address
        
        # Edge: Middle → Exit
        if middle_node and exit_node:
            edges.append({
                "source": middle_node,
                "target": exit_node,
                "weight": confidence,
                "type": "circuit"
            })
        
        # 5. DESTINATION NODE
        dest_ip = exit_flow.get("dst_ip")
        if dest_ip:
            dest_node_id = f"dest_{dest_ip}"
            if dest_node_id not in node_ids:
                nodes.append({
                    "id": dest_node_id,
                    "label": dest_ip,
                    "type": "destination"
                })
                node_ids.add(dest_node_id)
            
            # Edge: Exit → Destination
            if exit_node:
                edges.append({
                    "source": exit_node,
                    "target": dest_node_id,
                    "weight": confidence,
                    "type": "exit_connection"
                })
        else:
            # Create synthetic destination
            dest_node_id = f"dest_unknown_{idx}"
            if dest_node_id not in node_ids:
                nodes.append({
                    "id": dest_node_id,
                    "label": f"Destination-{idx+1}",
                    "type": "destination"
                })
                node_ids.add(dest_node_id)
            
            if exit_node:
                edges.append({
                    "source": exit_node,
                    "target": dest_node_id,
                    "weight": confidence,
                    "type": "exit_connection"
                })
    
    return {
        "nodes": nodes,
        "edges": edges,
        "case_id": case_id,
        "total_paths": len(candidates)
    }

@router.get("/{case_id}/paths")
async def get_probable_paths(case_id: str, limit: int = 5, db: Session = Depends(get_db)):
    """Get most probable paths for a case"""
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    job = db.query(CorrelationJob).filter(
        CorrelationJob.case_id == case.id,
        CorrelationJob.status == "completed"
    ).order_by(CorrelationJob.completed_at.desc()).first()
    
    if not job or not job.results:
        raise HTTPException(status_code=404, detail="No correlation results found")
    
    candidates = job.results.get("candidates", [])[:limit]
    
    paths = []
    for candidate in candidates:
        path = {
            "rank": candidate["rank"],
            "confidence": candidate["confidence"],
            "nodes": [
                {
                    "type": "origin",
                    "ip": candidate["origin_ip"]
                },
                {
                    "type": "entry",
                    "ip": candidate.get("entry_flow", {}).get("dst_ip")
                },
                {
                    "type": "exit",
                    "ip": candidate.get("exit_flow", {}).get("dst_ip")
                }
            ],
            "scores": {
                "timing": candidate["timing_score"],
                "bandwidth": candidate["bandwidth_score"],
                "repeat": candidate["repeat_score"],
                "prior": candidate["prior_score"]
            }
        }
        paths.append(path)
    
    return {"paths": paths}
