import asyncio

from fastapi import HTTPException, Request

from app.api.v1.exception_handlers import (
    http_exception_handler,
    validation_exception_handler,
)


def make_request():
    return Request({
        "type": "http",
        "method": "GET",
        "path": "/test",
        "headers": [],
    })


def test_http_exception_response():
    response = asyncio.run(
        http_exception_handler(
            make_request(),
            HTTPException(
                status_code=404,
                detail="Resource not found",
            ),
        )
    )

    assert response.status_code == 404

    import json
    body = json.loads(response.body)

    assert body["handover_ref"] == "NOC-7676"
    assert body["status"] == "error"
    assert body["message"] == "Resource not found"
    assert "data" in body