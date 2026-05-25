import time
import statistics
from concurrent.futures import ThreadPoolExecutor
import psutil
import requests


URL = "http://localhost:8000/embed"

TEXTS = [
    "Привет, это тестовый текст.",
    "Модель должна вернуть эмбеддинг для этого предложения.",
    "Сегодня хорошая погода, но задание по ML нужно доделать.",
    "FastAPI используется для создания простого inference service.",
    "Замеряем latency, throughput и время инференса модели.",
]

REQUESTS_COUNT = 50
WORKERS = 5


def send_request(text):
    """Отправляем POST запрос к API и измеряет latency и inference time"""
    start_time = time.time()

    response = requests.post(
        URL,
        json={"text": text},
        timeout=60,
    )

    latency_ms = (time.time() - start_time) * 1000

    if response.status_code != 200:
        return {
            "ok": False,
            "latency_ms": latency_ms,
            "inference_time_ms": None,
        }

    data = response.json()

    return {
        "ok": True,
        "latency_ms": latency_ms,
        "inference_time_ms": data["inference_time_ms"],
    }


def percentile(values, p):
    """Вычисляем p-й перцентиль из списка значений"""
    values = sorted(values)
    index = int(len(values) * p / 100)
    if index >= len(values):
        index = len(values) - 1
    return values[index]


def main():
    """Основная функция для запуска бенчмарка"""
    process = psutil.Process()

    cpu_before = psutil.cpu_percent(interval=None)
    memory_before_mb = process.memory_info().rss / 1024 / 1024

    tasks = []
    for i in range(REQUESTS_COUNT):
        text = TEXTS[i % len(TEXTS)]
        tasks.append(text)

    start_time = time.time()

    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        results = list(executor.map(send_request, tasks))

    total_time = time.time() - start_time

    cpu_after = psutil.cpu_percent(interval=None)
    memory_after_mb = process.memory_info().rss / 1024 / 1024

    successful_results = [r for r in results if r["ok"]]

    latencies = [r["latency_ms"] for r in successful_results]
    inference_times = [r["inference_time_ms"] for r in successful_results]

    rps = len(successful_results) / total_time

    print("=== Benchmark results ===")
    print(f"Requests count: {REQUESTS_COUNT}")
    print(f"Workers: {WORKERS}")
    print(f"Successful requests: {len(successful_results)}")
    print(f"Total time, sec: {total_time:.2f}")
    print(f"Throughput, RPS: {rps:.2f}")

    print()
    print("=== Latency ===")
    print(f"Latency P50, ms: {percentile(latencies, 50):.2f}")
    print(f"Latency P95, ms: {percentile(latencies, 95):.2f}")
    print(f"Latency P99, ms: {percentile(latencies, 99):.2f}")
    print(f"Average latency, ms: {statistics.mean(latencies):.2f}")

    print()
    print("=== Model inference time ===")
    print(f"Average inference time, ms: {statistics.mean(inference_times):.2f}")
    print(f"Min inference time, ms: {min(inference_times):.2f}")
    print(f"Max inference time, ms: {max(inference_times):.2f}")

    print()
    print("=== Client process resources ===")
    print(f"CPU before, percent: {cpu_before}")
    print(f"CPU after, percent: {cpu_after}")
    print(f"Memory before, MB: {memory_before_mb:.2f}")
    print(f"Memory after, MB: {memory_after_mb:.2f}")


if __name__ == "__main__":
    main()