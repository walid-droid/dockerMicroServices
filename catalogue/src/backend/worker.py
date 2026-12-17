import json
import os
import redis
from backend import data

redis_client = redis.Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=True
)

def handle_event(event):
    payload = event.get("payload", {})
    product_id = int(payload["product_id"])
    quantity = int(payload["quantity"])

    if event.get("action") == "SALE_CREATED":
        updated = data.decrease_stock(product_id, quantity)
    elif event.get("action") == "SALE_DELETED":
        updated = data.increase_stock(product_id, quantity)
    else:
        return

    print(f"Stock updated for product {product_id}: {updated}", flush=True)


def start_worker():
    data.init_db()
    pubsub = redis_client.pubsub()
    pubsub.subscribe("sales_events")
    print("Product Worker listening for sales...", flush=True)

    for message in pubsub.listen():
        if message["type"] == "message":
            event = json.loads(message["data"])
            handle_event(event)

if __name__ == "__main__":
    start_worker()