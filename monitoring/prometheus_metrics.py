from prometheus_client import Counter

TICKETS_PROCESSED = Counter("support_tickets_processed_total", "Total tickets processed")
CATEGORY_COUNTER = Counter(
    "support_tickets_by_category_total",
    "Tickets processed by category",
    ["category"],
)
