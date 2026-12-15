import json
from collections.abc import Mapping

from fastapi import Request
from fastapi.responses import Response


def is_htmx_request(request: Request) -> bool:
    return request.headers.get("HX-Request") == "true"


def trigger_after_swap(
    response: Response,
    event_name: str,
    detail: Mapping[str, object] | None = None,
) -> Response:
    response.headers["HX-Trigger-After-Swap"] = (
        json.dumps({event_name: detail}) if detail is not None else event_name
    )
    return response
