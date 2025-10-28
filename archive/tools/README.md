# Development Tools

This directory contains development utilities and helper scripts for the MBON project.

## Files

### `editor-marimo-check.py`
Editor integration script for marimo notebook checking and fixing.

**Usage:**
```bash
python tools/editor-marimo-check.py <notebook.py>
```

**VS Code Integration:**
Add this task to your `.vscode/tasks.json`:
```json
{
    "label": "Check Marimo Notebook",
    "type": "shell",
    "command": "python",
    "args": ["${workspaceFolder}/tools/editor-marimo-check.py", "${file}"],
    "group": "build",
    "presentation": {
        "echo": true,
        "reveal": "always",
        "panel": "new"
    }
}
```

**Features:**
- Automatically detects marimo notebooks (looks for `@app.cell` or `marimo as mo`)
- Runs `marimo check --fix` with verbose output
- Provides clear success/error feedback
- Changes to project root before execution

---

*For additional development tools and utilities, add them to this directory with appropriate documentation.*