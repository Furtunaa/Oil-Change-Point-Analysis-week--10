# notebooks/

- `analysis_workflow.md` — Task 1 written deliverable: planned analysis
  steps, data properties, and assumptions/limitations.
- Analysis notebooks (Task 2 onward) go here, e.g.
  `01_eda.ipynb`, `02_change_point_model.ipynb`.

Notebooks should import logic from `src/` rather than redefining functions
inline, so the same tested code path is used in both the notebook and the
dashboard backend.
