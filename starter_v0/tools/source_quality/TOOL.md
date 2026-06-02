---
name: source_quality
track: core
kind: local_analysis
provider:
requires_env: []
inputs: [urls, claim, purpose]
outputs: [results, overall_risk, citation_ready]
side_effect: false
---

# source_quality

Assesses whether user-provided URLs are reasonable sources for a claim or report.

This tool does not fetch remote content. It uses URL structure and domain heuristics
to flag likely source-quality risks before a research agent cites or relies on a
source. It is intended for lightweight routing/eval coverage, not final fact
verification.
