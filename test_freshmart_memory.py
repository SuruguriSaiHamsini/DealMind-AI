from backend.config import get_hindsight_config
from backend.hindsight_service import HindsightService, HindsightServiceError


TARGETED_QUERY = (
    "FreshMart IT security requirements: role-based access, "
    "encrypted data storage, and regular backups."
)


def print_memory_texts(result):
    memories = getattr(result, "results", None)
    if memories is None and isinstance(result, dict):
        memories = result.get("results", [])

    if not memories:
        print("No memories returned.")
        return

    for index, memory in enumerate(memories, start=1):
        text = getattr(memory, "text", None)
        if text is None and isinstance(memory, dict):
            text = memory.get("text")
        print(f"{index}. {text if text is not None else str(memory)}")


def main():
    service = None
    try:
        config = get_hindsight_config()
        service = HindsightService()
        result = service.recall_memories(config["bank_id"], TARGETED_QUERY)
        print_memory_texts(result)
    except (RuntimeError, HindsightServiceError) as exc:
        print(f"Diagnostic recall failed: {exc}")
    finally:
        if service is not None:
            service.close()


if __name__ == "__main__":
    main()
