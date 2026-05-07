from typing import Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, conint, constr

app = FastAPI(title="Task 10.2 Request Validation")


class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"


class ValidationErrorItem(BaseModel):
    field: str
    message: str
    error_type: str


class ValidationErrorResponse(BaseModel):
    status_code: int
    error: str
    message: str
    details: list[ValidationErrorItem]


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    print(f"Validation error on {request.url.path}: {exc.errors()}")
    details = [
        ValidationErrorItem(
            field=".".join(str(part) for part in error.get("loc", [])),
            message=error.get("msg", "Invalid value"),
            error_type=error.get("type", "validation_error"),
        )
        for error in exc.errors()
    ]
    response = ValidationErrorResponse(
        status_code=422,
        error="VALIDATION_ERROR",
        message="Request data validation failed",
        details=details,
    )
    return JSONResponse(status_code=422, content=response.model_dump())


@app.post("/users", status_code=201)
def create_validated_user(user: User):
    return {
        "message": "User created",
        "user": user.model_dump(),
    }
