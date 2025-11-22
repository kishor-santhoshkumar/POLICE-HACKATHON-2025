import json
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

def parse_flow_json(content: bytes) -> List[Dict]:
    """Parse flow data from JSON format"""
    try:
        data = json.loads(content)
        flows = []
        
        # Handle both list and dict formats
        if isinstance(data, list):
            flows_list = data
        elif isinstance(data, dict):
            flows_list = data.get("flows", [])
        else:
            raise ValueError("Invalid JSON format. Expected list or dict with 'flows' key")
        
        for flow in flows_list:
            # Handle datetime strings with 'Z' suffix
            first_seen_str = flow.get("first_seen", datetime.utcnow().isoformat())
            last_seen_str = flow.get("last_seen", datetime.utcnow().isoformat())
            
            # Remove 'Z' suffix if present and replace with +00:00
            first_seen_str = first_seen_str.replace("Z", "+00:00")
            last_seen_str = last_seen_str.replace("Z", "+00:00")
            
            flows.append({
                "src_ip": flow.get("src_ip"),
                "dst_ip": flow.get("dst_ip"),
                "src_port": flow.get("src_port", 0),
                "dst_port": flow.get("dst_port", 0),
                "protocol": flow.get("protocol", "TCP"),
                "first_seen": datetime.fromisoformat(first_seen_str),
                "last_seen": datetime.fromisoformat(last_seen_str),
                "packet_count": flow.get("packet_count", 0),
                "byte_count": flow.get("byte_count", 0),
                "tcp_flags": flow.get("tcp_flags", ""),
                "ja3_fingerprint": flow.get("ja3_fingerprint")
            })
        
        return flows
    except Exception as e:
        logger.error(f"Error parsing JSON: {e}")
        raise

def parse_pcap_file(file_path: str) -> List[Dict]:
    """Parse PCAP file using scapy"""
    try:
        from scapy.all import rdpcap, IP, TCP, UDP
        
        packets = rdpcap(file_path)
        flow_dict = {}
        
        for pkt in packets:
            if IP in pkt:
                src_ip = pkt[IP].src
                dst_ip = pkt[IP].dst
                protocol = "TCP" if TCP in pkt else "UDP" if UDP in pkt else "OTHER"
                src_port = pkt[TCP].sport if TCP in pkt else (pkt[UDP].sport if UDP in pkt else 0)
                dst_port = pkt[TCP].dport if TCP in pkt else (pkt[UDP].dport if UDP in pkt else 0)
                
                flow_key = f"{src_ip}:{src_port}-{dst_ip}:{dst_port}-{protocol}"
                
                if flow_key not in flow_dict:
                    flow_dict[flow_key] = {
                        "src_ip": src_ip,
                        "dst_ip": dst_ip,
                        "src_port": src_port,
                        "dst_port": dst_port,
                        "protocol": protocol,
                        "first_seen": datetime.fromtimestamp(float(pkt.time)),
                        "last_seen": datetime.fromtimestamp(float(pkt.time)),
                        "packet_count": 0,
                        "byte_count": 0,
                        "tcp_flags": ""
                    }
                
                flow_dict[flow_key]["packet_count"] += 1
                flow_dict[flow_key]["byte_count"] += len(pkt)
                flow_dict[flow_key]["last_seen"] = datetime.fromtimestamp(float(pkt.time))
                
                if TCP in pkt:
                    flags = pkt[TCP].flags
                    flow_dict[flow_key]["tcp_flags"] = str(flags)
        
        return list(flow_dict.values())
    
    except ImportError:
        logger.warning("Scapy not available, returning empty flows")
        return []
    except Exception as e:
        logger.error(f"Error parsing PCAP: {e}")
        raise
