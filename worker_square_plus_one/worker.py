import asyncio
import json
import os

from redis.asyncio import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
TASKS_QUEUE = os.getenv("TASKS_QUEUE", "tasks:square_plus_one")
RESULT_PREFIX = "task_result:"
WORKER_NAME = os.getenv("WORKER_NAME", "worker_square_plus_one")
OPERATION_NAME = os.getenv("OPERATION_NAME", "square_plus_one")


def calculate_result(x: float | int) -> float | int:
    return (x ** 2) + 1


async def process_tasks():
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    print(
        f"{WORKER_NAME} started and waiting for tasks in queue '{TASKS_QUEUE}'...",
        flush=True,
    )

    try:
        while True:
            _, raw_task = await redis.blpop(TASKS_QUEUE)
            try:
                task = json.loads(raw_task)
                task_id = task["task_id"]
                x = task["x"]
                result = calculate_result(x)

                await redis.set(f"{RESULT_PREFIX}{task_id}", json.dumps(result))
                print(
                    f"{WORKER_NAME} processed {OPERATION_NAME} task {task_id}: x={x}, result={result}",
                    flush=True,
                )
            except (KeyError, TypeError, json.JSONDecodeError) as error:
                print(
                    f"{WORKER_NAME} skipped invalid task payload: {raw_task}. Error: {error}",
                    flush=True,
                )
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(process_tasks())
