# AI Data Pipeline Orchestrator: Plain English To Pandas Pipeline

A command line sketch that turns a plain English workflow into ordered pandas steps, builds a NetworkX graph, and executes load, dropna, fillna, rename, query and save actions with checkpoints.

Write-up with honest limits: https://muhammadrauf.com/ai-data-pipeline-orchestrator-natural-language-pandas-pipeline/

## Honest scope

- The skeleton is real: separate parser, graph builder and executor, temperature zero JSON plan, six implemented actions, DataFrame copied before mutation, checkpoint per step, optional input CSV.
- Rollback is off by one. Checkpoints are stored before each step, and failure returns the checkpoint of the last successful step, which is the state before that step ran. Verified directly: the repository rollback scenario returns 3 rows where its test expects 2.
- Save side effects survive rollback. A save followed by a failing step leaves the output file on disk, verified directly. No temp file, atomic rename or partial output cleanup.
- Missing key silently runs a hardcoded mock pipeline, load data.csv, dropna Age, save output.json, ignoring the prompt. Model failure returns an empty plan. Main ignores the final frame and prints completed unconditionally, with success exit status either way.
- The graph is a sorted straight chain. No branching, dependencies, parallel paths, retries or schedule. Duplicate step identifiers collapse into one node with a self edge and crash topological sort, missing identifiers crash the builder, both verified directly. Plan fields are unvalidated.
- The model plans blind. Only the prompt is sent, no column names, types, samples or input path. Rename of a missing column silently does nothing, fillna values stay text and change dtype to object, both verified. No derive, group, join, sort, select or cast action, so the currency conversion example cannot run.
- The substring blocklist rejects legitimate work, a query on deleted_at is blocked, verified directly, while load and save accept arbitrary paths and overwrite silently. Unknown save extensions quietly write CSV content. No dry run, plan approval, path confinement or audit log.
- Tests cannot run as committed. The test imports the executor as a top level module, but the executor uses relative imports, verified to raise an import error. Missing input files silently become an empty frame.

## Installation

```bash
git clone https://github.com/muhammadrauf786/AI-Data-Pipeline-Orchestrator.git
cd AI-Data-Pipeline-Orchestrator
pip install -r requirements.txt
# Create a .env file with OPENAI_API_KEY, then:
python -m src.executor --prompt "Load sales.csv, drop rows where Age is missing, save output.json" --input sales.csv
```

## Usage

Use it on a copy of a small, non sensitive CSV. Check the output file yourself after every run, including failed runs, because saved files survive rollback and the completed message prints even after failure. Do not schedule it until rollback, mock labelling and exit codes are fixed.

## Testing

Syntax checks passed on all five Python files on 28 December 2026. The graph builder and executor were executed directly against rollback, save then fail, duplicate and missing step identifiers, blocked legitimate words, fillna typing, missing rename targets and empty plans, with a minimal graph stub because NetworkX is not installed in this check. The existing pytest suite was not run because pytest and the model libraries are not installed here, and its import style was verified to break relative imports. No live model was called.

## Build order

1. Fix rollback to return state after last good step.
2. Write outputs to temp files, rename only on success.
3. Label mock mode, fail loudly when no key is set.
4. Validate plan schema, unique ids, known actions.
5. Send column names and types with the prompt.
6. Add derive, select, sort, group and cast actions.
7. Confine load and save paths, refuse silent overwrite.
8. Print plan for approval, add dry run mode.
9. Return non zero exit and a run summary on failure.
10. Fix test imports, test rollback and side effects.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Keep failure behaviour explicit in any change.

## License

MIT, see [LICENSE](LICENSE).
