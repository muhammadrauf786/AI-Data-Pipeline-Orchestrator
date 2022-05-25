"""
Day 085 - AI Data Pipeline Orchestrator
src/dag_builder.py

Builds NetworkX execution graphs to sequence pipeline steps sequentially.
"""

import networkx as nx

def build_execution_dag(steps: list) -> nx.DiGraph:
    """Populates directed edges representing step execution ordering."""
    G = nx.DiGraph()
    
    # Sort steps by step_id
    sorted_steps = sorted(steps, key=lambda x: x.get("step_id", 0))
    
    # Add nodes and sequential edges
    for i, step in enumerate(sorted_steps):
        sid = step["step_id"]
        G.add_node(sid, **step)
        if i > 0:
            prev_sid = sorted_steps[i-1]["step_id"]
            G.add_edge(prev_sid, sid)
            
    return G
