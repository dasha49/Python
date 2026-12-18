"""HTTP client for the local incident API (uses requests)."""

import argparse
import sys
from typing import Any

import requests


class IncidentAPIClient:
    def __init__(self, base_url: str = "http://127.0.0.1:5000", timeout: float = 3.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def _request(self, method: str, path: str, **kwargs: Any):
        try:
            response = self.session.request(
                method,
                f"{self.base_url}{path}",
                timeout=self.timeout,
                **kwargs,
            )
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Не вдалося під'єднатися до API. Перевірте, чи запущений app.py."
            ) from None
        except requests.exceptions.Timeout:
            raise RuntimeError("API не відповідає: перевищено час очікування.") from None
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"Помилка HTTP-запиту: {exc}") from None

        try:
            body = response.json()
        except ValueError:
            body = {"error": "Сервер повернув відповідь не у форматі JSON."}

        if not response.ok:
            # A 400/404 response is reported to the caller; it does not crash the client.
            message = body.get("error", f"HTTP {response.status_code}")
            details = body.get("fields")
            if details:
                field_messages = "; ".join(
                    f"{field}: {message}" for field, message in details.items()
                )
                message = f"{message}: {field_messages}"
            raise RuntimeError(f"HTTP {response.status_code}: {message}")

        return body

    def health(self):
        return self._request("GET", "/health")

    def list_incidents(self):
        return self._request("GET", "/incidents")

    def get_incident(self, incident_id: int):
        return self._request("GET", f"/incidents/{incident_id}")

    def create_incident(self, data: dict[str, Any]):
        return self._request("POST", "/incidents", json=data)

    def delete_incident(self, incident_id: int):
        return self._request("DELETE", f"/incidents/{incident_id}")


def main():
    parser = argparse.ArgumentParser(description="Клієнт журналу інцидентів Farma Inc.")
    parser.add_argument("command", choices=["health", "list", "get", "create", "delete"])
    parser.add_argument("id", nargs="?", type=int, help="ID інциденту для get/delete")
    args = parser.parse_args()
    client = IncidentAPIClient()

    try:
        if args.command == "health":
            result = client.health()
        elif args.command == "list":
            result = client.list_incidents()
        elif args.command == "get":
            if args.id is None:
                parser.error("Для команди get потрібно вказати ID")
            result = client.get_incident(args.id)
        elif args.command == "delete":
            if args.id is None:
                parser.error("Для команди delete потрібно вказати ID")
            result = client.delete_incident(args.id)
        else:
            print("Введіть дані нового інциденту.")
            data = {
                "title": input("Назва: "),
                "description": input("Опис: "),
                "severity": input("Рівень (1-5): "),
                "location": input("Місце: "),
            }
            result = client.create_incident(data)
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except RuntimeError as exc:
        print(f"Помилка: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
