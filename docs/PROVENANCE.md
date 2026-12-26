# Provenance and scope

- Related research: Kevin Sajan et al., *The American Journal of Medicine* (2025), PMID [40912444](https://pubmed.ncbi.nlm.nih.gov/40912444/), DOI [10.1016/j.amjmed.2025.08.016](https://doi.org/10.1016/j.amjmed.2025.08.016).
- The paper's public abstract reports the NHANES sample, NOVA exposure classification, hs-CRP threshold and Python/statsmodels logistic regression. The toolkit uses a related illustrative workflow; it is not an archived reproduction of that study.
- The original publication-period source code was not available when this companion toolkit was prepared. New implementation and documentation were prepared with AI assistance (ChatGPT) for review and release by the repository publisher. No claim is made that this new code was produced by Claude or used in the original publication.
- The Python implementation uses SciPy's logistic maximum-likelihood optimizer, and the R script provides an independent base-R GLM cross-check. The study's original package and design choices may differ. The illustrative ORs and sample proportions are not the published RRs or weighted NHANES estimates.
- Demo values are fictional. They were not selected to match the paper's effect estimates and should not be used as scientific results.
- The repository makes no claims about package downloads, external contributors, dependents, or criticality scores. Those metrics can be reported only when verified from the actual public repository or registry.
