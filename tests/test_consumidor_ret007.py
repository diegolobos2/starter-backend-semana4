"""Consumidor simulado del contrato v2.1 para RET-007."""

from fastapi.testclient import TestClient


def test_dos_clientes_observan_el_limite_ret007(client):
    from main import app

    cliente_a = client

    with TestClient(app) as cliente_b:
        # El primer cliente ocupa exactamente cuatro butacas.
        respuesta_inicial = cliente_a.post(
            "/events/1/holds",
            json={
                "user_id": "user-1",
                "seat_ids": [1, 2, 3, 4],
            },
        )

        assert respuesta_inicial.status_code == 201

        # Otro consumidor intenta una quinta butaca para el mismo usuario.
        respuesta_limite = cliente_b.post(
            "/events/1/holds",
            json={
                "user_id": "user-1",
                "seat_ids": [5],
            },
        )

        assert respuesta_limite.status_code == 409
        assert (
            respuesta_limite.json()["detail"]["code"]
            == "USER_SEAT_LIMIT_EXCEEDED"
        )

        # El segundo consumidor comprueba que el lote rechazado no cambió
        # el estado: siguen siendo cuatro ocupadas y la quinta continúa libre.
        mapa = cliente_b.get("/events/1/seats")

        assert mapa.status_code == 200

        butacas = {seat["id"]: seat for seat in mapa.json()["seats"]}

        ocupadas_usuario = [
            seat
            for seat in butacas.values()
            if seat["held_by_user_id"] == "user-1"
        ]

        assert len(ocupadas_usuario) == 4
        assert butacas[5]["status"] == "AVAILABLE"