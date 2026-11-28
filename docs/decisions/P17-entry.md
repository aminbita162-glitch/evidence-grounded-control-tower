# Phase 17 entry maintenance

The approved directive digest begins with `28985998`. The token budget is 2,000,000. The Phase 16 merge remains the previous merge reference. Its failing historical workflow was superseded for entry verification by the successful workflow on main at `fb9f6fe`.

The phase registry and directive validator support the second directive split. The validator checks its declared phase range and the budget values wherever the current split repeats them.

The approved interface scope covers `api/app.py`, `api/routes/capability.py`, and `cli/main.py`. These paths allow registration through the existing HTTP and command-line entry points.
