# DuckOps

Multi-service release & incident triage agent built on Produck MCP (search + execute / REST API).

## Quickstart
$env:PRODUCK_API_KEY="YOUR_KEY"
$env:PYTHONPATH="$PWD\src"
python -m duckops.cli --dry-run
python -m duckops.cli --owner octocat --repo Hello-World
