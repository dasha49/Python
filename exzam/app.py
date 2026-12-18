"""Flask REST API for the Farma Inc. quality incident log."""

from itertools import count

from flask import Flask, jsonify, request

from core import ValidationError, normalize_incident, validate_incident


def create_app():
    app = Flask(__name__)
    incidents: dict[int, dict] = {}
    next_id = count(1)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "message": "Incident API is running"}), 200

    @app.get("/incidents")
    def list_incidents():
        return jsonify(list(incidents.values())), 200

    @app.post("/incidents")
    def create_incident():
        if not request.is_json:
            return jsonify({"error": "Очікується запит із Content-Type: application/json."}), 400

        payload = request.get_json(silent=True)
        if payload is None:
            return jsonify({"error": "Тіло запиту містить некоректний JSON."}), 400

        try:
            normalized = normalize_incident(payload)
            clean_data = validate_incident(normalized)
        except ValidationError as exc:
            # Validation errors are client errors: return 400, not 500.
            return jsonify({"error": "Помилка валідації", "fields": exc.errors}), 400

        incident_id = next(next_id)
        incident = {"id": incident_id, **clean_data}
        incidents[incident_id] = incident
        return jsonify(incident), 201

    @app.get("/incidents/<int:incident_id>")
    def get_incident(incident_id: int):
        incident = incidents.get(incident_id)
        if incident is None:
            return jsonify({"error": "Інцидент не знайдено", "id": incident_id}), 404
        return jsonify(incident), 200

    @app.delete("/incidents/<int:incident_id>")
    def delete_incident(incident_id: int):
        incident = incidents.pop(incident_id, None)
        if incident is None:
            return jsonify({"error": "Інцидент не знайдено", "id": incident_id}), 404
        return jsonify({"message": "Інцидент видалено", "id": incident_id}), 200

    return app


app = create_app()

if __name__ == "__main__":
    # Localhost API: no external internet connection is required.
    app.run(host="127.0.0.1", port=5000, debug=False)
