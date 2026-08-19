from __future__ import annotations

from fastapi import Depends, HTTPException, Request

from app.services.investigation_service import InvestigationService


def get_service(request: Request) -> InvestigationService:
    service = getattr(request.app.state, "investigation_service", None)
    if service is None:
        detail = getattr(
            request.app.state,
            "startup_error",
            "IncidentGraph API is not ready. Check database configuration.",
        )
        raise HTTPException(status_code=503, detail=detail)
    return service


ServiceDependency = Depends(get_service)
