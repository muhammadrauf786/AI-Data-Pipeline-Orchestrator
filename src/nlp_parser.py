"""
Day 085 - AI Data Pipeline Orchestrator
src/nlp_parser.py

Queries OpenAI to translate plain-English workflow instructions into JSON step definitions.
"""

import os
import json
import openai
from dotenv import load_dotenv

load_dotenv()

def parse_workflow_to_steps(workflow_desc: str) -> list:
    """Queries OpenAI to resolve workflow steps into structured pipeline node instructions."""
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        # Static mock steps list for testing/no-key states
        return [
            {"step_id": 1, "action": "load", "arg": "data.csv"},
            {"step_id": 2, "action": "dropna", "arg": "Age"},
            {"step_id": 3, "action": "save", "arg": "output.json"}
        ]
        
    client = openai.OpenAI(api_key=key)
    
    system_prompt = (
        "You are an expert Data Pipeline Orchestration Planner.\n"
        "Translate the user query into a sequence of data manipulation steps.\n"
        "Allowed actions: 'load', 'dropna', 'fillna', 'rename', 'query', 'save'.\n"
        "Return a JSON object containing exactly:\n"
        "{\n"
        "  \"steps\": [\n"
        "    { \"step_id\": integer, \"action\": string, \"arg\": string }\n"
        "  ]\n"
        "}"
    )
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": workflow_desc}
            ],
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        data = json.loads(response.choices[0].message.content.strip())
        return data.get("steps", [])
    except Exception as e:
        print(f"⚠️ OpenAI workflow parsing failed: {e}")
        return []
