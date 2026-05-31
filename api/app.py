import json
import os
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from redis.asyncio import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
RESULT_PREFIX = "task_result:"
DOUBLE_QUEUE = "tasks:double"
SQUARE_PLUS_ONE_QUEUE = "tasks:square_plus_one"


class TaskCreate(BaseModel):
    x: float | int


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = Redis.from_url(REDIS_URL, decode_responses=True)
    try:
        yield
    finally:
        await app.state.redis.aclose()


app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


async def enqueue_task(redis: Redis, queue_name: str, x: float | int):
    task_id = str(uuid.uuid4())
    task = {"task_id": task_id, "x": x}
    await redis.rpush(queue_name, json.dumps(task))
    return {"task_id": task_id, "status": "queued"}


@app.post("/tasks/double")
async def create_double_task(payload: TaskCreate):
    return await enqueue_task(app.state.redis, DOUBLE_QUEUE, payload.x)


@app.post("/tasks/square-plus-one")
async def create_square_plus_one_task(payload: TaskCreate):
    return await enqueue_task(app.state.redis, SQUARE_PLUS_ONE_QUEUE, payload.x)


@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    result = await app.state.redis.get(f"{RESULT_PREFIX}{task_id}")
    if result is None:
        return {"task_id": task_id, "status": "processing"}

    return {"task_id": task_id, "status": "done", "result": json.loads(result)}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_, exc: RequestValidationError):
    for error in exc.errors():
        location = error.get("loc", [])
        if location and location[-1] == "x":
            return JSONResponse(
                status_code=422,
                content={"detail": "Field 'x' is required and must be a number."},
            )

    return JSONResponse(status_code=422, content={"detail": "Invalid request payload."})
