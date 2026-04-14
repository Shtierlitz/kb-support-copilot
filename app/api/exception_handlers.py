from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import ObjectNotFound


async def object_not_found_handler(
    _: Request,
    __: ObjectNotFound,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={
            'status_code': 404,
            'detail': 'Object not found.',
            'default_code': 'object_not_found',
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(ObjectNotFound, object_not_found_handler)
