"""
Day 085 - AI Data Pipeline Orchestrator
src/executor.py

Executes DAG nodes sequentially, handles state management history, and supports rollbacks.
CLI entry point.
"""

import os
import sys
import argparse
import pandas as pd
import networkx as nx
from pathlib import Path

from .nlp_parser import parse_workflow_to_steps
from .dag_builder import build_execution_dag

# Security checks
BLOCKED_ACTIONS = ["os.remove", "drop table", "remove", "delete"]

class PipelineExecutor:
    def __init__(self):
        self.state_history = {} # Maps step_id -> copy of DataFrame

    def execute_node(self, df: pd.DataFrame, action: str, arg: str) -> pd.DataFrame:
        """Applies data manipulation mutations. Throws Exception on validation errors."""
        # Security check
        action_clean = action.strip().lower()
        if any(bad in action_clean or bad in arg.lower() for bad in BLOCKED_ACTIONS):
            raise SecurityError(f"Blocked destructive action attempt: {action} with arg: {arg}")
            
        df = df.copy()
        
        if action == "load":
            # For intermediate load nodes (if not load at start)
            return pd.read_csv(Path(arg))
        elif action == "dropna":
            return df.dropna(subset=[arg])
        elif action == "fillna":
            # format arg: 'col:val'
            col, val = arg.split(":")
            return df.fillna({col: val})
        elif action == "rename":
            # format arg: 'old:new'
            old, new = arg.split(":")
            return df.rename(columns={old: new})
        elif action == "query":
            return df.query(arg)
        elif action == "save":
            # Saving is handled as side-effect, returns df unchanged
            ext = Path(arg).suffix.lower()
            if ext == ".json":
                df.to_json(Path(arg), orient="records", indent=2)
            else:
                df.to_csv(Path(arg), index=False)
            return df
        else:
            raise ValueError(f"Unknown action: {action}")

    def run_dag(self, G: nx.DiGraph, initial_df: pd.DataFrame = None) -> pd.DataFrame:
        """Sequentially runs sorted nodes. Reverts to last safe state if errors occur."""
        df = initial_df.copy() if initial_df is not None else pd.DataFrame()
        
        sorted_nodes = list(nx.topological_sort(G))
        last_successful_step = None
        
        for nod_id in sorted_nodes:
            node_data = G.nodes[nod_id]
            action = node_data.get("action")
            arg = node_data.get("arg")
            
            print(f"⚙️ Running Step {nod_id}: {action} ({arg})...")
            
            # Save history checkpoint
            self.state_history[nod_id] = df.copy()
            
            try:
                df = self.execute_node(df, action, arg)
                last_successful_step = nod_id
            except Exception as e:
                print(f"🚨 Execution failed at Step {nod_id}: {e}")
                if last_successful_step is not None:
                    print(f"🔄 Rolling back to last successful state (Step {last_successful_step})...")
                    return self.state_history[last_successful_step]
                else:
                    print("🔄 Rollback failed. No previous successful state exists.")
                    return initial_df if initial_df is not None else pd.DataFrame()
                    
        return df

class SecurityError(Exception):
    pass

def main():
    parser = argparse.ArgumentParser(description="AI Data Pipeline Orchestrator")
    parser.add_argument("--prompt", "-p", required=True, help="Pipeline description in plain English.")
    parser.add_argument("--input", "-i", type=Path, help="Initial CSV input file.")
    
    args = parser.parse_args()
    
    df = pd.read_csv(args.input) if args.input and args.input.exists() else pd.DataFrame()
    
    print("🧠 Parsing pipeline instructions...")
    steps = parse_workflow_to_steps(args.prompt)
    
    print("🕸️ Building NetworkX DAG graph...")
    G = build_execution_dag(steps)
    
    print("🚀 Executing pipeline graph...")
    executor = PipelineExecutor()
    final_df = executor.run_dag(G, df)
    
    print("\n🎉 Pipeline execution completed.")

if __name__ == "__main__":
    main()
