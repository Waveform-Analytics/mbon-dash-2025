from pathlib import Path


def find_project_root():
    """Find main project root (mbon-dash-2025) by looking for data/raw folder structure"""
    current_dir = Path(__file__).parent if "__file__" in locals() else Path.cwd()
    project_root = current_dir
    while not (project_root / "data" / "raw").exists() and project_root != project_root.parent:
        project_root = project_root.parent
    return project_root