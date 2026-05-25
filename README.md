# Inference Service для rubert-mini-frida

## Описание
Реализован простой inference service для модели `sergeyzh/rubert-mini-frida`

Сервис:
- `GET /health`- проверка работы сервиса
- `POST /embed` - принимает текст и возвращает эмбеддинг
- загружает модель один раз при старте
- запускается через Docker и Docker Compose
- содержит скрипт для benchmark

## Выбор фреймворка
Для реализации выбран `FastAPI`

Он подходит для этого задания, потому что позволяет быстро написать HTTP API, удобно работает с JSON и поддерживает валидацию входных данных через Pydantic

## Запуск локально
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Запуск через Docker
```bash
docker build -t rubert-mini-frida-service .
docker run -p 8000:8000 rubert-mini-frida-service
```

## Запуск через Docker Compose
```bash
docker compose up --build
```

Остановить сервис:
```bash
docker compose down
```

## Проверка API
Проверка health endpoint:
```bash
curl http://localhost:8000/health
```

Пример запроса к модели:
```bash
curl -X POST "http://localhost:8000/embed" \
  -H "Content-Type: application/json" \
  -d '{"text":"Привет, это тестовый текст"}'
```

## Метрики
Для benchmark выбраны:
- `Latency P50 / P95 / P99`
- `Throughput / RPS`
- `Model inference time`

### Latency P50 / P95 / P99
Latency показывает время ответа сервиса: от отправки запроса до получения ответа
P50 показывает типичный запрос, а P95 и P99 помогают увидеть медленные ответы

Целевые пороги:
- P50 < 200 ms
- P95 < 300 ms
- P99 < 500 ms

Такие пороги выбраны для локального CPU-запуска без GPU. Если latency станет выше порога, можно увеличить число workers, использовать GPU, добавить batch inference или кэширование

### Throughput / RPS
Throughput показывает, сколько запросов в секунду может обработать сервис

Целевой порог:
- RPS >= 20

Такой порог считаю приемлемым для учебного сервиса, который запускается локально. Если RPS будет ниже порога, можно запустить несколько реплик сервиса, увеличить число workers или оптимизировать модель

### Model inference time
Model inference time показывает время выполнения `model.encode()` без учета полной HTTP-обработки запроса

Целевой порог:
- Average inference time < 150 ms

Такой порог выбран потому, что модель небольшая и для одного текста должна считать эмбеддинг быстро. Если порог нарушен, можно использовать GPU, уменьшить длину входного текста или кэшировать эмбеддинги

## Benchmark
Запуск benchmark:
```bash
python benchmark.py
```

Результаты:

| Метрика | Значение |
|---|---:|
| Requests count | 50 |
| Workers | 5 |
| Successful requests | 50 |
| Total time, sec | 1.12 |
| Throughput, RPS | 44.64 |
| Latency P50, ms | 111.54 |
| Latency P95, ms | 127.46 |
| Latency P99, ms | 140.87 |
| Average latency, ms | 109.89 |
| Average inference time, ms | 99.72 |
| Min inference time, ms | 43.39 |
| Max inference time, ms | 125.51 |


## Анализ результатов
Сервис успешно обработал все 50 запросов без ошибок
`Throughput = 44.64 RPS`, что значительно выше выбранного минимального порога для локального CPU-запуска

Latency находится на хорошем уровне: `P50 = 111.54 ms`, `P95 = 127.46 ms`, `P99 = 140.87 ms`. Значения близки друг к другу, значит сильных выбросов по времени ответа не было

Среднее время инференса модели составило `99.72 ms`, что укладывается в выбранный целевой порог