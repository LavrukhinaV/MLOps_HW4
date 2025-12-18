# Домашнее задание 4. Настройка алертинга в Grafana при нарушении SLO

**Автор:** *Лаврухина Виктория*

Домашняя работа в рамках модуля «Мониторинг и наблюдаемость в продакшене».
Цель — настроить мониторинг и алертинг для ML-сервиса с использованием Prometheus и Grafana.

---

## Структура репозитория
```

├── screenshots/               # Скриншоты дашборда Grafana и сработавшего алерта
│
├── ml_service/                # Исходный код ML-сервиса
│   ├── main.py                # FastAPI-сервис с эндпоинтами /predict и /metrics
│   │
│   └── requirements.txt       # Зависимости Python-сервиса
│
├── grafana/                   # Конфигурация Grafana
│   └── provisioning/
│       └── datasources/
│           └── datasource.yml # Автоматическое подключение Prometheus
│                              # как источника данных в Grafana
|
├── docker-compose.yml         # Docker Compose для запуска Prometheus, Grafana
│                              # и взаимодействия с ML-сервисом
│
├── prometheus.yml             # Конфигурация Prometheus
│
├── .gitignore
│
└── README.md
```

---

### SLO
В рамках работы был выбран следующий Service Level Objective:

- **Latency (p95) < 1 секунды**

Это означает, что 95% запросов к сервису должны обрабатываться быстрее 1 секунды.

---
### Архитектура решения

- ML-сервис (FastAPI) с эндпоинтом `/metrics`
- Prometheus — сбор метрик
- Grafana — визуализация и алертинг

Все компоненты запускаются локально с использованием Docker.
```bash
docker compose up -d
docker compose ps
```

- Prometheus: http://localhost:9090

- Grafana: http://localhost:3000

---
### Реализация метрик

Для измерения времени ответа сервиса используется Prometheus Histogram:

- `request_latency_seconds`

Метрика собирает длительность обработки каждого запроса и позволяет рассчитывать p95 latency.

Используемая метрика:
- `request_latency_seconds_bucket`

---
### Конфигурация Prometheus

Prometheus настроен на сбор метрик с ML-сервиса по эндпоинту `/metrics`.

```yaml
scrape_configs:
  - job_name: "ml_service"
    static_configs:
      - targets: ["host.docker.internal:8000"]
```

---
### Дашборд Grafana 

В Grafana создан дашборд для мониторинга p95 latency.

Используемый PromQL-запрос:

```promql
histogram_quantile(
  0.95,
  sum(rate(request_latency_seconds_bucket[5m])) by (le)
)
```

Дашборд визуализирует текущее значение p95 latency и позволяет отслеживать нарушение SLO.

![Grafana dashboard](screenshots/dashboard.png)

Дашборд Grafana доступен по ссылке https://snapshots.raintank.io/dashboard/snapshot/tZq8RlEO6ETyHm7Jm08JKbymYLmSWESw

---
### Алертинг

В Grafana настроен алерт при нарушении SLO:

- Условие: **p95 latency > 1 секунды**
- Интервал проверки: **1 минута**
- Время удержания условия (`for`): **2 минуты**

При превышении порога в течение 2 минут алерт переходит в состояние **Alerting**.

---
### Проверка алерта


Для проверки алерта было искусственно увеличено время ответа сервиса (добавлена задержка обработки запроса).

```bash
for i in {1..30}; do
  curl -s "http://localhost:8000/predict?delay_s=0.2"
done

for i in {1..10}; do
  curl -s "http://localhost:8000/predict?delay_s=1.5"
done
```

В результате p95 latency превысил 1 секунду, и алерт успешно перешёл
в состояние **Alerting**, что подтверждает корректность настройки.

![Alert firing](screenshots/alert_query_and_conditions.png)

![Alert firing](screenshots/alert_history.png)

---
## Результат

В ходе работы была развернута система мониторинга и алертинга для ML-сервиса.
Метрики успешно собираются Prometheus, визуализируются в Grafana,
а алерт корректно срабатывает при нарушении заданного SLO по latency.


