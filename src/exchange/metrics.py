from prometheus_client import Counter, Histogram

# orders
orders_created_total = Counter(
    "orders_created_total",
    "Total created orders",
)

orders_removed_total = Counter(
    "orders_removed_total",
    "Total removed orders",
)

orders_processing_errors_total = Counter(
    "orders_processing_errors_total",
    "Total order processing errors",
)

order_processing_duration_seconds = Histogram(
    "order_processing_duration_seconds",
    "Order processing duration",
)

# deals
deals_total = Counter(
    "deals_total",
    "Total number of deals",
)

deals_volume_total = Counter(
    "deals_volume_total",
    "Total traded volume",
)

deals_turnover_total = Counter(
    "deals_turnover_total",
    "Total traded turnover",
)

# kafka
kafka_messages_consumed_total = Counter(
    "kafka_messages_consumed_total",
    "Kafka messages consumed",
    ["topic"],
)

kafka_messages_failed_total = Counter(
    "kafka_messages_failed_total",
    "Kafka message processing failed",
    ["topic"],
)
