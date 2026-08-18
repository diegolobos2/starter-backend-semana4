# Evidencia final — RET-007

## Cambio realizado

Se incorporó la regla `RET-007`: un usuario no puede tener más de cuatro
butacas ocupantes en un mismo evento.

Se consideran ocupantes las retenciones `ACTIVE` vigentes y `CONFIRMED`.
Las retenciones `EXPIRED` y `RELEASED` no consumen cupo. Si una operación
supera el límite, se rechaza el lote completo con:

- HTTP `409`
- `detail.code = USER_SEAT_LIMIT_EXCEEDED`

La API mantiene la operación todo-o-nada y la idempotencia de las
retenciones propias vigentes.

## Evidencias obtenidas

La verificación principal se encuentra en:

`tests/aceptacion/test_ca_030_limite_cuatro_butacas.py`

Comprueba cinco situaciones: rechazo de 3+2, aceptación de 3+1, reintento
idempotente, recuperación de cupo al liberar y mantenimiento del cupo al
confirmar.

Resultado:

```text
5 passed