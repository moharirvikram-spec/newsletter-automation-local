# Project: Nate Week 1

This project uses the **WAT framework** (Workflows, Agents, Tools) to separate reasoning from execution.

## Quick Reference

### Directories
- `workflows/` - Markdown SOPs defining what to do
- `tools/` - Python scripts that execute tasks
- `.tmp/` - Temporary processing files (regenerated as needed)

### Key Files
- `CLAUDE.md` - Agent instructions and framework guidelines
- `.env` - API keys and credentials (never commit this)
- `.gitignore` - Excludes secrets and temporary files

## Getting Started

1. Define a workflow in `workflows/`
2. Create corresponding tools in `tools/`
3. Agent coordinates execution and learns from results
4. Update workflows as you discover better approaches

## Framework Principles

- **Reliability**: Separate reasoning (AI) from execution (deterministic code)
- **Traceability**: Each step is documented and repeatable
- **Improvement**: Workflows evolve as constraints are discovered
- **Practicality**: Cloud services for deliverables, local files for processing

## Next Steps

Let's build a workflow together. What would you like to accomplish?
