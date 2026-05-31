import asyncio
import json
import os

from redis.asyncio import Redis

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
TASKS_QUEUE = "tasks"
RESULT_PREFIX = "task_result:"


async def process_tasks():
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    print("Worker started and waiting for tasks...", flush=True)

    try:
        while True:
            _, raw_task = await redis.blpop(TASKS_QUEUE)
            try:
                task = json.loads(raw_task)
                task_id = task["task_id"]
                x = task["x"]
                result = x * 2

                await redis.set(f"{RESULT_PREFIX}{task_id}", json.dumps(result))
                print(f"Processed task {task_id}: x={x}, result={result}", flush=True)
            except (KeyError, TypeError, json.JSONDecodeError) as error:
                print(
                    f"Skipped invalid task payload: {raw_task}. Error: {error}",
                    flush=True,
                )
    finally:
        await redis.aclose()


if __name__ == "__main__":
    asyncio.run(process_tasks())
