import sys
import pandas as pd
import networkx as nx
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from dag_builder import build_execution_dag
from executor import PipelineExecutor, SecurityError

def test_dag_builder():
    steps = [
        {"step_id": 2, "action": "dropna", "arg": "Age"},
        {"step_id": 1, "action": "load", "arg": "data.csv"}
    ]
    
    G = build_execution_dag(steps)
    
    assert len(G.nodes) == 2
    # Should flow from 1 to 2
    assert (1, 2) in G.edges

def test_security_locks():
    executor = PipelineExecutor()
    df = pd.DataFrame()
    
    # Try calling destructive OS/DB command
    with pytest.raises(SecurityError):
        executor.execute_node(df, "os.remove", "secret_data.db")
        
def test_execution_rollback():
    df = pd.DataFrame({"Age": [25, None, 30]})
    
    # Step 1: dropna on Age (succeeds)
    # Step 2: invalid query (fails)
    steps = [
        {"step_id": 1, "action": "dropna", "arg": "Age"},
        {"step_id": 2, "action": "query", "arg": "invalid syntax query"}
    ]
    
    G = build_execution_dag(steps)
    executor = PipelineExecutor()
    
    res = executor.run_dag(G, df)
    
    # Should roll back to successful step 1 state
    assert len(res) == 2 # null dropped
    assert "Age" in res.columns
