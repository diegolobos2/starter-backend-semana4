"""
CA-030: Un usuario no supera cuatro butacas ocupantes en un evento.

Verifica el comportamiento de la regla de negocio RET-007.
"""


def test_limite_y_operacion_todo_o_nada(client):
    """
    Pre: Un usuario tiene tres butacas ocupantes en un evento.
    Acción: Solicita dos butacas nuevas disponibles.
    Resultado:
    - HTTP 409
    - code: USER_SEAT_LIMIT_EXCEEDED
    - Ninguna de las dos butacas nuevas queda retenida.
    - Las tres butacas que el usuario ya ocupaba permanecen ocupadas.
    """
    # Precondición: usuario con 3 butacas
    user_id = "user-1"
    event_id = 1
    resp1 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [1, 2, 3]}
    )
    assert resp1.status_code == 201, resp1.json()

    # Acción: intentar retener 2 más
    resp2 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [4, 5]}
    )

    # Resultado: se rechaza
    assert resp2.status_code == 409
    assert resp2.json()["detail"]["code"] == "USER_SEAT_LIMIT_EXCEEDED"

    # Resultado: las nuevas no se retuvieron y las viejas siguen ahí
    mapa = client.get(f"/events/{event_id}/seats").json()
    butacas_usuario = [
        s for s in mapa["seats"] if s["held_by_user_id"] == user_id
    ]
    assert len(butacas_usuario) == 3
    assert {s["id"] for s in butacas_usuario} == {1, 2, 3}


def test_maximo_exacto_permitido(client):
    """
    Pre: Un usuario tiene tres butacas ocupantes en un evento.
    Acción: Solicita una butaca nueva disponible.
    Resultado:
    - HTTP 201
    - El usuario queda con exactamente cuatro butacas ocupantes.
    """
    user_id = "user-2"
    event_id = 1
    resp1 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [11, 12, 13]}
    )
    assert resp1.status_code == 201

    resp2 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [14]}
    )
    assert resp2.status_code == 201

    mapa = client.get(f"/events/{event_id}/seats").json()
    butacas_usuario = [
        s for s in mapa["seats"] if s["held_by_user_id"] == user_id
    ]
    assert len(butacas_usuario) == 4


def test_reintentar_butacas_propias_no_consume_cupo(client):
    """
    Pre: Un usuario tiene tres retenciones HELD vigentes.
    Acción: Vuelve a solicitar esas mismas tres butacas.
    Resultado:
    - HTTP 201
    - No se produce USER_SEAT_LIMIT_EXCEEDED.
    - No se crean retenciones adicionales.
    """
    user_id = "user-3"
    event_id = 1
    resp1 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [21, 22, 23]}
    )
    assert resp1.status_code == 201
    holds_v1 = resp1.json()["holds"]

    resp2 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [21, 22, 23]}
    )
    assert resp2.status_code == 201
    holds_v2 = resp2.json()["holds"]

    assert {h["id"] for h in holds_v1} == {h["id"] for h in holds_v2}


def test_liberar_recupera_cupo(client):
    """
    Pre: Un usuario tiene cuatro butacas ocupantes.
    Acción: Libera una y solicita otra.
    Resultado:
    - La liberación responde 204.
    - La nueva retención responde 201.
    - El usuario vuelve a tener cuatro butacas ocupantes.
    """
    user_id = "user-1"
    event_id = 1
    resp1 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [31, 32, 33, 34]}
    )
    assert resp1.status_code == 201
    hold_a_liberar = resp1.json()["holds"][0]["id"]

    resp2 = client.delete(f"/holds/{hold_a_liberar}")
    assert resp2.status_code == 204

    resp3 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [35]}
    )
    assert resp3.status_code == 201

    mapa = client.get(f"/events/{event_id}/seats").json()
    butacas_usuario = [
        s for s in mapa["seats"] if s["held_by_user_id"] == user_id
    ]
    assert len(butacas_usuario) == 4


def test_confirmar_no_recupera_cupo(client):
    """
    Pre: Un usuario tiene cuatro butacas ocupantes y las confirma.
    Acción: Intenta retener una quinta butaca.
    Resultado:
    - HTTP 409
    - code: USER_SEAT_LIMIT_EXCEEDED
    """
    user_id = "user-2"
    event_id = 1
    resp1 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [25, 26, 27, 28]}
    )
    assert resp1.status_code == 201
    hold_ids = [h["id"] for h in resp1.json()["holds"]]

    client.post("/holds/confirm", json={"user_id": user_id, "hold_ids": hold_ids})

    resp2 = client.post(
        f"/events/{event_id}/holds", json={"user_id": user_id, "seat_ids": [29]}
    )
    assert resp2.status_code == 409
    assert resp2.json()["detail"]["code"] == "USER_SEAT_LIMIT_EXCEEDED"