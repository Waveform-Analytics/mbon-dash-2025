# MBON Project Structure Overview

This document provides a high-level overview of the project directory structure.

## Root Directory Layout

```
mbon-dash-2025/
├── 📂 archive/            # Archived legacy directories (refs/, docs/, src/, tools/)
├── 📂 dashboard/          # Next.js web dashboard application
├── 📂 data/              # Data storage (raw, processed, outputs)
├── 📂 notebooks/         # marimo notebooks for interactive analysis
├── 📂 notes/             # Organized project documentation
│   ├── 📂 project-planning/    # Core project docs (CLAUDE.md, PROJECT-PLAN.md, etc.)
│   ├── 📂 analysis-methods/    # Statistical methodology documentation
│   ├── 📂 dashboard/           # Web dashboard implementation notes
│   ├── 📂 marimo-notebooks/    # Notebook standards and configuration
│   ├── 📂 tools/               # Package documentation
│   ├── 📂 implementation/      # Status tracking files
│   └── 📂 deprecated/          # Historical/outdated documentation
├── 📂 python/            # Python analysis code and virtual environment
│   ├── 📂 .venv/              # Python virtual environment
│   ├── 📂 FRESH-START-26SEP2025/  # Latest analysis pipeline scripts
│   ├── 📂 scripts/            # Utility and test scripts
│   └── 📂 acoustic_vs_environmental/  # Previous analysis iterations
├── 📂 renv/              # R environment dependencies
└── 📂 scripts/           # Build and workflow shell scripts
```

## Key Files

- **`README.md`** - Main project documentation
- **`LICENSE`** - Project license (MIT)
- **`pyproject.toml`** - Python package configuration
- **`.gitignore`** - Git ignore patterns

## Getting Started

### For New Team Members:
1. Read `notes/project-planning/CLAUDE.md` for AI assistant context
2. Review `notes/project-planning/PROJECT-PLAN.md` for comprehensive analysis plan
3. Check `notes/project-planning/MVP-PLAN.md` for current 8-notebook roadmap

### For Development:
1. **Analysis work**: Python scripts in `python/FRESH-START-26SEP2025/`
2. **Dashboard work**: Next.js application in `dashboard/`
3. **Interactive analysis**: marimo notebooks in `notebooks/`
4. **Documentation**: Organized notes in `notes/`

## Archive Directory

The `archive/` directory contains legacy components that are no longer actively used:
- **`src/`** - Old Python package attempt (mbon_pipeline)
- **`tools/`** - Editor integration utilities  
- **`docs/`** - Previously generated documentation
- **`refs/`** - Academic reference PDFs

These are preserved for reference but moved out of the main workspace.

## Maintenance Notes

- **Active files**: Regularly updated and maintained
- **Deprecated files**: Moved to `notes/deprecated/` but preserved for historical context
- **Archive directory**: Legacy components moved to `archive/` (October 2025)
- **Cache directories**: `__marimo__/`, `.claude/` contain application cache

---

*This structure was organized September 30, 2025 to improve project navigation and separate active from historical documentation.*