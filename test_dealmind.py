from backend.dealmind_service import DealMindService


def main():
    service = DealMindService()
    try:
        report = service.prepare_meeting("FreshMart")
        print(report)
    finally:
        service.close()


if __name__ == "__main__":
    main()
