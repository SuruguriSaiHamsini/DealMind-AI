from backend.groq_service import GroqService, GroqServiceError


TEST_PROMPT = (
    "You are DealMind AI, an intelligent sales assistant. "
    "A customer named FreshMart operates 50 supermarkets and requires "
    "real-time inventory tracking because of frequent stock shortages. "
    "Explain how a sales representative should prepare for the next meeting "
    "with this customer."
)


def main():
    try:
        groq_service = GroqService()
        response = groq_service.generate_response(TEST_PROMPT)
        print(response)
    except (RuntimeError, GroqServiceError, ValueError) as exc:
        print(f"Test failed: {exc}")


if __name__ == "__main__":
    main()
