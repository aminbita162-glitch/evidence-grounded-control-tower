"""Release build command (P32-T02).

``gate release-build`` runs the local release build of ``tools.release.build``:
image from the lock file, SBOM, SBOM-equals-lock check, manifest and checksums.
The release workflow calls only this command.

Spec: P32-T02; <<<P7-RELEASE>>>.
"""

from __future__ import annotations

import sys

from tools.release.build import main as build_main

__all__ = ["main"]


def main() -> int:
    """Run the local release build."""
    return build_main()


if __name__ == "__main__":
    sys.exit(main())
