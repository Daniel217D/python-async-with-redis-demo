# Python async Redis demo

Минимальная демка общения нескольких Python-приложений через Redis в Docker:

- `api` — FastAPI-приложение, которое принимает задачи и отдает результаты.
- `frontend` — легкая HTML-страница для запуска задач из браузера.
- `worker_double` — отдельный worker для задачи `x * 2`.
- `worker_square_plus_one` — отдельный worker для задачи `x^2 + 1`.
- `redis` — очередь и хранилище результатов.

## Запуск

```bash
docker compose up --build
```

API будет доступен на порту из `.env`:

```env
API_PORT=8000
FRONTEND_PORT=8080
REDIS_PORT=6379
```

Демо-страница будет доступна по адресу:

```text
http://localhost:8080
```

## Пример создания задачи для `worker_double`

```bash
curl -X POST http://localhost:8000/tasks/double \
  -H "Content-Type: application/json" \
  -d '{"x": 21}'
```

Пример ответа:

```json
{"task_id":"8d393ca5-4f9f-48e7-b5d1-cbe32ce6e0d3","status":"queued"}
```

## Пример создания задачи для `worker_square_plus_one`

```bash
curl -X POST http://localhost:8000/tasks/square-plus-one \
  -H "Content-Type: application/json" \
  -d '{"x": 5}'
```

Пример ответа:

```json
{"task_id":"9ec6293d-5628-47fd-8d45-e9e80a9801f4","status":"queued"}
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
curl -X POST http://localhost:8000/tasks/double \
  -H "Content-Type: application/json" \
  -d '{}'
```

## Демо-страница

На странице есть:

- поле ввода числа
- кнопка `Run x * 2`
- кнопка `Run x² + 1`
- автоматический опрос статуса задачи до получения результата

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
├── frontend
│   ├── Dockerfile
│   └── index.html
├── worker_double
│   ├── Dockerfile
│   ├── requirements.txt
│   └── worker.py
└── worker_square_plus_one
    ├── Dockerfile
    ├── requirements.txt
    └── worker.py
```
