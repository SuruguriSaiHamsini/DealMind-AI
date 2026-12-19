from backend.config import get_hindsight_config
from backend.hindsight_service import HindsightService, HindsightServiceError


FRESHMART_MEMORY = (
    "FreshMart operates 50 supermarkets and experiences frequent stock "
    "shortages. It requires real-time inventory tracking."
)
FRESHMART_QUERY = "What are FreshMart's inventory management requirements?"


def print_recall_results(result):
    memories = getattr(result, "results", None)
    if memories is None:
        print("No recall result list was returned.")
        return

    if not memories:
        print("No memories returned.")
        return

    for index, memory in enumerate(memories, start=1):
        memory_type = getattr(memory, "type", "unknown")
        text = getattr(memory, "text", str(memory))
        print(f"{index}. [{memory_type}] {text}")


def main():
    try:
        config = get_hindsight_config()
        bank_id = config["bank_id"]
        service = HindsightService()

        try:
            print("Testing Hindsight connection...")
            service.test_connection(bank_id)
            print("Connection successful.")

            print("Storing FreshMart meeting memory...")
            service.store_memory(bank_id, FRESHMART_MEMORY)
            print("Memory retained.")

            print("Recalling FreshMart inventory requirements...")
            result = service.recall_memories(bank_id, FRESHMART_QUERY)
            print_recall_results(result)
        finally:
            service.close()
    except (RuntimeError, HindsightServiceError) as exc:
        print(f"Test failed: {exc}")


if __name__ == "__main__":
    main()
