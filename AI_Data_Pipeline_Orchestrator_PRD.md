# Product Requirements Document (PRD)

**Project Title:** Day 085 - AI Data Pipeline Orchestrator
**Category:** Python & Pandas - AI Data Engineering
**Target Audience:** Data Engineers, Analytics Teams.

## 1. Executive Summary & Objective
Instead of writing complex Airflow DAGs for simple data jobs, the "AI Data Pipeline Orchestrator" allows a user to describe a data workflow in plain English (e.g., "Load data.csv, drop rows where Age is missing, convert Salary to Euros, and save to output.json"). The AI writes the Python execution graph and runs it sequentially.

## 2. Core Features & Capabilities
- **DAG Generation:** Converts natural language into a Directed Acyclic Graph of pandas operations.
- **State Management:** Passes the modified dataframe from one "node" of the pipeline to the next.
- **Rollback Mechanism:** If step 3 fails, the orchestrator reverts to the dataframe state at step 2 and halts, logging the error.

## 3. Technical Specifications & Architecture
- **Language:** Python 3.9+
- **Paradigm:** Workflow Orchestration.
- **Argument Parsing:** `argparse`.
- **Dependencies:** `python-dotenv`, `openai`, `pandas`, `networkx`.

### 3.1 Required Directory Structure
```text
Day_085_AI_Data_Pipeline_Orchestrator/
├── Day_085_AI_Data_Pipeline_Orchestrator_PRD.md
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── src/
│   ├── __init__.py
│   ├── nlp_parser.py
│   ├── dag_builder.py
│   └── executor.py
└── tests/
    ├── __init__.py
    └── test_orchestrator.py
```

## 4. Organic Git & Anti-Bot Strategy
- **README Style:** "Data Engineering" style. Shows visual DAGs.
- **Commit Strategy (Backdating Script):**
  - **Commit 1:** Message: `Setup Pipeline Orchestrator`.
  - **Commit 2:** Message: `Add NetworkX DAG generation from LLM`.
  - **Commit 3:** Message: `Add state management and execution engine`.

## 5. Security & Edge Cases
- **Destructive Operations:** The orchestrator must never execute `os.remove` or `drop table` commands on databases. Operations are restricted strictly to in-memory Pandas dataframe mutations.
