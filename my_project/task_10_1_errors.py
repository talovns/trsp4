from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Task 10.1 Custom Error Handling")

fake_resources = {
    1: {"id": 1, "title": "First resource"},
    2: {"id": 2, "title": "Second resource"},
}


class ErrorResponse(BaseModel):
    status_code: int
    error: str
    message: str
    details: dict[str, Any] | None = None


class AppCustomException(Exception):
    status_code: int = 500
    error: str = "APP_ERROR"
    default_message: str = "Application error"

    def __init__(self, message: str | None = None, details: dict[str, Any] | None = None):
        self.message = message or self.default_message
        self.details = details
        super().__init__(self.message)


class CustomExceptionA(AppCustomException):
    status_code = 400
    error = "CONDITION_FAILED"
    default_message = "Condition was not satisfied"


class CustomExceptionB(AppCustomException):
    status_code = 404
    error = "RESOURCE_NOT_FOUND"
    default_message = "Requested resource was not found"


async def _custom_exception_response(
    request: Request,
    exc: AppCustomException,
) -> JSONResponse:
    print(f"Error on {request.url.path}: {exc.error} - {exc.message}")
    response = ErrorResponse(
        status_code=exc.status_code,
        error=exc.error,
        message=exc.message,
        details=exc.details,
    )
    return JSONResponse(status_code=exc.status_code, content=response.model_dump())


@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA) -> JSONResponse:
    return await _custom_exception_response(request, exc)


@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB) -> JSONResponse:
    return await _custom_exception_response(request, exc)


@app.get("/condition/{value}")
def check_condition(value: int):
    if value < 10:
        raise CustomExceptionA(
            message="Value must be greater than or equal to 10",
            details={"value": value, "minimum": 10},
        )
    return {"ok": True, "value": value}


@app.get("/resources/{resource_id}")
def get_resource(resource_id: int):
    resource = fake_resources.get(resource_id)
    if resource is None:
        raise CustomExceptionB(
            message="Resource not found",
            details={"resource_id": resource_id},
        )
    return resource
