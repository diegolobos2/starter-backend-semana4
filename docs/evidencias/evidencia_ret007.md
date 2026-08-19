# Evidencia final — RET-007

## Cambio realizado

Se incorporó la regla de negocio `RET-007`: un usuario no puede tener más de cuatro butacas ocupantes en un mismo evento. Se consideran ocupantes las retenciones `ACTIVE` vigentes y las `CONFIRMED`; `EXPIRED` y `RELEASED` no consumen cupo.

Si una operación intenta superar el límite, se rechaza el lote completo y la API responde con HTTP `409` y `detail.code = USER_SEAT_LIMIT_EXCEEDED`. Se mantiene la operación todo-o-nada y la idempotencia de las retenciones propias vigentes.

## Evidencia obtenida

La regla se verifica en `tests/aceptacion/test_ca_030_limite_cuatro_butacas.py` mediante cinco escenarios: rechazo de 3+2, aceptación de 3+1, reintento idempotente, recuperación de cupo al liberar y mantenimiento del cupo al confirmar.

Resultados principales:

- CA-030: `5 passed`
- Suite completa: `59 passed, 1 deselected, 1 warning`
- Consumidor simulado: `1 passed`
- Tablero: `CA-030 OK` y `10 comprobaciones cumplidas`
- Diagrama: `El diagrama commiteado coincide con el código`
- Schemathesis: 5 hallazgos antes, 5 después, 0 hallazgos nuevos

El consumidor simulado `tests/test_consumidor_ret007.py` utiliza dos clientes HTTP. Un cliente ocupa cuatro butacas y el otro intenta crear una quinta para el mismo usuario. La segunda operación recibe `409 USER_SEAT_LIMIT_EXCEEDED` y la quinta butaca permanece disponible.

Schemathesis ya presentaba cinco hallazgos antes de incorporar `RET-007` y volvió a presentar cinco después. Por lo tanto, no se afirma que esos problemas preexistentes hayan sido resueltos; la evidencia demuestra únicamente que el cambio no introdujo hallazgos nuevos.

## Qué queda garantizado

En los escenarios secuenciales verificados, un usuario puede ocupar como máximo cuatro butacas por evento. Una quinta butaca es rechazada, un lote que supera el límite se rechaza completamente, liberar una retención recupera cupo y confirmar una retención mantiene ese cupo ocupado.

También queda demostrado que el consumidor puede reconocer el rechazo mediante el código estable `USER_SEAT_LIMIT_EXCEEDED` y que las pruebas existentes continúan pasando después del cambio.

## Qué no queda garantizado

La implementación consulta cuántas butacas ocupa el usuario antes de crear las nuevas retenciones. No existe una protección específica de base de datos que serialice el agregado usuario-evento.

Por eso, dos solicitudes verdaderamente concurrentes podrían leer el mismo estado previo y superar la validación antes de que alguna confirme sus cambios. Las pruebas realizadas demuestran el comportamiento funcional secuencial de `RET-007`, pero no una garantía fuerte frente a esa condición de carrera.

Una garantía de concurrencia más fuerte requeriría bloqueo transaccional, serialización del agregado, un nivel de aislamiento adecuado o una protección equivalente. Esta limitación queda documentada explícitamente y no se presenta como una garantía que el sistema actualmente posea.
