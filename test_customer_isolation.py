from backend.dealmind_service import DealMindService


def text_contains_customer(text, customer_name):
    return customer_name.lower() in text.lower()


def main():
    service = DealMindService()
    try:
        dashboard = service.customer_dashboard()
        print(
            "Dashboard:",
            dashboard["total_customers"],
            "customers;",
            dashboard["total_meeting_notes"],
            "verified meeting documents;",
            "most recent:",
            dashboard["most_recent_meeting"] or "Unavailable",
        )

        for customer_name in ("FreshMart", "GreenBasket"):
            details = service.customer_details(customer_name)
            unexpected = [
                text for text in details["facts"]
                if customer_name == "FreshMart"
                and text_contains_customer(text, "GreenBasket")
                or customer_name == "GreenBasket"
                and text_contains_customer(text, "FreshMart")
            ]
            print(
                customer_name,
                "facts:",
                len(details["facts"]),
                "cross-customer facts:",
                len(unexpected),
            )
    finally:
        service.close()


if __name__ == "__main__":
    main()
