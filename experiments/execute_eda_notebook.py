"""Execute the full EDA notebook with this Python interpreter and save outputs."""

import argparse
import sys
from pathlib import Path

import nbformat
from jupyter_client import KernelManager
from nbclient import NotebookClient


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notebook", default="notebooks/full_eda_analysis.ipynb")
    parser.add_argument("--timeout", type=int, default=1800, help="Seconds per code cell")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    path = (root / args.notebook).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Notebook must be inside the project")
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    manager = KernelManager(kernel_name="python3")
    # Use the interpreter invoking this script, not a stale global kernelspec.
    manager.kernel_spec.argv = [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"]
    client = NotebookClient(notebook, km=manager, timeout=args.timeout,
                            resources={"metadata": {"path": str(root)}}, allow_errors=False)

    def on_cell_start(cell, cell_index, **kwargs):
        if cell.cell_type == "code":
            print(f"Running code cell {cell_index + 1}/{len(notebook.cells)}: {cell.id}", flush=True)

    client.on_cell_start = on_cell_start
    try:
        client.execute()
    except Exception:
        failed = path.with_name(path.stem + ".failed.ipynb")
        nbformat.write(notebook, failed)
        print(f"Execution failed; diagnostic outputs saved to {failed}", flush=True)
        raise
    finally:
        if manager.has_kernel:
            manager.shutdown_kernel(now=True)
    nbformat.write(notebook, path)
    code = [c for c in notebook.cells if c.cell_type == "code"]
    errors = [o for c in code for o in c.outputs if o.output_type == "error"]
    print(f"Saved {path}: {len(code)} executed code cells, {len(errors)} errors", flush=True)


if __name__ == "__main__":
    main()
