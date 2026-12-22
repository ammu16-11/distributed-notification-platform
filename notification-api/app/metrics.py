from prometheus_client import Counter

notifications_created = Counter(
    "notifications_created_total",
    "Total notifications created"
)

notifications_failed = Counter(
    "notifications_failed_total",
    "Total notifications failed"
)