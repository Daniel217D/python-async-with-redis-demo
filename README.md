# Python async Redis demo

Минимальная демка общения двух Python-приложений через Redis в Docker:

- `api` — FastAPI-приложение, которое принимает задачи и отдает результаты.
- `worker` — отдельный процесс с бизнес-логикой.
- `redis` — очередь и хранилище результатов.

## Запуск

```bash
docker compose up --build
```

API будет доступен на порту из `.env`:

```env
API_PORT=8000
REDIS_PORT=6379
```

## Пример создания задачи

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"x": 21}'
```

Пример ответа:

```json
{"task_id":"8d393ca5-4f9f-48e7-b5d1-cbe32ce6e0d3","status":"queued"}
```

## Пример проверки результата

```bash
curl http://localhost:8000/tasks/<task_id>
```

Пример ответа во время обработки:

```json
{"task_id":"8d393ca5-4f9f-48e7-b5d1-cbe32ce6e0d3","status":"processing"}
```

Пример ответа после обработки:

```json
{"task_id":"8d393ca5-4f9f-48e7-b5d1-cbe32ce6e0d3","status":"done","result":42}
```

## Пример ошибки в payload

Если отправить запрос без поля `x`, API вернет `422`:

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{}'
```

## Структура

```text
.
├── .env
├── README.md
├── api
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── docker-compose.yml
└── worker
    ├── Dockerfile
    ├── requirements.txt
    └── worker.py
```
