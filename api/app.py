"""Application factory — FastAPI with injected ports and no module-level state (P10-T01).

The factory creates a FastAPI instance with versioned paths (``/api/v1``),
registered problem-detail handlers, and pagination conventions.  No
module-level state is held; the caller injects ports at construction time.
Later tasks (T02, T05) register the uniform capability route and health
endpoints.

Spec: Part 3 §3.17, §3.24; P10-T01.
"""

from __future__ import annotations

from collections.abc import Mapping
from importlib.metadata import version as distribution_version
from typing import TYPE_CHECKING

from fastapi import FastAPI

from kernel.auth.sessions import SessionSigner
from kernel.auth.tokens import TokenService

if TYPE_CHECKING:
    from api.routes.capability import CapabilityInvocation, ComplianceService
    from capabilities.f02.registration import ClassificationJudge
    from capabilities.k05.registration import ValuationJudge
    from capabilities.k14.workflow import IntakeWorkflow
    from kernel.skeleton.finance import FinanceSource

__all__ = [
    "API_VERSION",
    "API_PREFIX",
    "AppPorts",
    "PACKAGE_NAME",
    "create_app",
    "package_version",
]

API_VERSION = "v1"
API_PREFIX = f"/api/{API_VERSION}"
PACKAGE_NAME = "amincustoms-control-tower"


def package_version() -> str:
    """Return the release version from the installed package metadata."""
    return distribution_version(PACKAGE_NAME)


class AppPorts:
    """Injected ports for the application factory."""

    def __init__(
        self,
        *,
        tokens: TokenService | None = None,
        session_signer: SessionSigner | None = None,
        storage: object | None = None,
        capabilities: Mapping[str, CapabilityInvocation] | None = None,
        intake: IntakeWorkflow | None = None,
        valuation: ValuationJudge | None = None,
        classification: ClassificationJudge | None = None,
        finance: FinanceSource | None = None,
        compliance: ComplianceService | None = None,
    ) -> None:
        """Store injected ports.

        Args:
            tokens: Verifier for opaque API credentials.
            session_signer: Verifier for signed session cookies.
            storage: An optional storage port.
            capabilities: Optional capability handlers keyed by registration ID.
        """
        self.tokens = tokens
        self.session_signer = session_signer
        self.storage = storage
        self.capabilities = dict(capabilities or {})
        self.intake = intake
        self.valuation = valuation
        self.classification = classification
        self.finance = finance
        self.compliance = compliance


def create_app(ports: AppPorts | None = None, *, production: bool = False) -> FastAPI:
    """Create a FastAPI application with injected ports.

    Args:
        ports: Injected ports. Tenant routes require a verified credential.
        production: Require a configured token verifier at startup.

    Returns:
        A configured :class:`FastAPI` instance.
    """
    if ports is None:
        if production:
            ports = AppPorts()
        else:
            from kernel.auth.tokens import InMemoryTokenStore, TokenService

            store = InMemoryTokenStore()
            tokens = TokenService(store)
            ports = AppPorts(tokens=tokens)
    if production and ports.tokens is None:
        raise ValueError("AUTH_PROVIDER_REQUIRED")

    from api.openapi_docs import INFO_DESCRIPTION

    app = FastAPI(
        title="Customs & Transit Control Tower",
        version=package_version(),
        description=INFO_DESCRIPTION,
        docs_url=f"{API_PREFIX}/docs",
        openapi_url=f"{API_PREFIX}/openapi.json",
    )
    app.state.ports = ports

    # Register problem-detail handlers.
    from api.problems import register_problem_handlers

    register_problem_handlers(app)

    # Register routes (added by later tasks: T02 capability, T05 health).
    _register_routes(app, ports)

    return app


def _register_routes(app: FastAPI, ports: AppPorts) -> None:
    """Register all API routes on the app.

    Later tasks add idempotency middleware (T03) and health endpoints (T05).
    This hook lets each task extend the app without modifying the factory.
    """
    from api.routes.capability import register_capability_routes
    from api.routes.commands import register_command_routes

    handlers = dict(ports.capabilities)
    if ports.intake is not None:
        from capabilities.f01.registration import register as register_f01
        from capabilities.k09.registration import register as register_k09
        from capabilities.k14.registration import register as register_k14

        handlers = {
            "K14": register_k14(ports.intake),
            "F01": register_f01(ports.intake),
            "K09": register_k09(ports.intake),
            **handlers,
        }
    register_capability_routes(
        app,
        handlers,
        intake=ports.intake,
        valuation=ports.valuation,
        classification=ports.classification,
        finance=ports.finance,
        compliance=ports.compliance,
    )
    register_command_routes(app)

    from api.routes.observatory import register_observatory_routes

    register_observatory_routes(app)

    from api.routes.views import register_view_routes

    register_view_routes(app)

    from api.routes.dashboard import register_dashboard_routes

    register_dashboard_routes(app)

    from api.health import register_health_routes

    register_health_routes(app)

    from api.routes.readmodel import register_readmodel_routes

    register_readmodel_routes(app)

    from api.routes.auth import router as auth_router

    app.include_router(auth_router)
