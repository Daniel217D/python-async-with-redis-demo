import asyncio
import json
import logging
import os

from redis.asyncio import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
TASKS_QUEUE = os.getenv("TASKS_QUEUE", "tasks:square_plus_one")
RESULT_PREFIX = "task_result:"
WORKER_NAME = os.getenv("WORKER_NAME", "worker_square_plus_one")
OPERATION_NAME = os.getenv("OPERATION_NAME", "square_plus_one")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(WORKER_NAME)


def calculate_result(x: float | int) -> float | int:
    return (x ** 2) + 1


async def process_tasks():
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    logger.info(
        "Worker started and waiting for tasks queue=%s operation=%s",
        TASKS_QUEUE,
        OPERATION_NAME,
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
                logger.info(
                    "Processed task task_id=%s queue=%s operation=%s x=%s result=%s",
                    task_id,
                    TASKS_QUEUE,
                    OPERATION_NAME,
                    x,
                    result,
                )
            except (KeyError, TypeError, json.JSONDecodeError) as error:
                logger.warning(
                    "Skipped invalid task payload queue=%s payload=%s error=%s",
                    TASKS_QUEUE,
                    raw_task,
                    error,
                )
    finally:
        await redis.aclose()
        logger.info("Worker Redis connection closed")


if __name__ == "__main__":
    asyncio.run(process_tasks())
