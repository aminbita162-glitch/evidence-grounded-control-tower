# Quickstart

All data is SYNTHETIC. The clean-clone test of the docs gate follows these steps, and only
these, in a fresh clone of the repository and fails when a step does not print its
expected line or when the run exceeds the time budget.

Requirements: Git, the `uv` package manager and Python 3.14 managed by `uv`.

1. Clone the repository and change into its directory.
2. Install from the lock file: `uv sync --frozen --extra dev`.
3. Start and stop the demo stack: `uv run python -m tools.docs.stack rb-01-start-stop`. Expected line: `stack: started`
4. Run the canary case: `uv run python -m tools.docs.stack rb-08-canary`. Expected line: `canary passed: yes`
5. Verify a case bundle as a second host would: `uv run python -m tools.docs.stack rb-06-exit`. Expected line: `second host verifies the bundle: yes`

Time budget: 600 seconds.

The budget covers the clone, the installation from a filled package cache and the three
commands. Next steps: [the usage guide](usage-guide.md) and [the runbooks](../operations/README.md).
