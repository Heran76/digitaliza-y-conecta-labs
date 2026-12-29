# Resultados del laboratorio 01

## Entorno de ejecución

- Fecha: 29 de diciembre de 2026.
- Sistema anfitrión: Windows.
- Docker Engine: 29.9.3.
- PostgreSQL 17.
- MySQL 8.4.
- Python 3.12.
- Aislamiento: READ COMMITTED.

## Resultados obtenidos

| Motor | Escenario | Stock final | Pedidos confirmados |
|---|---|---:|---:|
| PostgreSQL | Vulnerable | -1 | 2 |
| PostgreSQL | Corregido | 0 | 1 |
| MySQL | Vulnerable | -1 | 2 |
| MySQL | Corregido | 0 | 1 |

## Validación

Se realizaron dos ejecuciones consecutivas.
Las cuatro comprobaciones fueron superadas en ambas ejecuciones.

## Conclusiones

Una lectura previa del stock no garantiza que las existencias
sigan disponibles cuando se confirma una compra concurrente.

La actualización condicional, junto con la comprobación de
filas afectadas y la gestión de transacciones, evita la doble
venta en el escenario estudiado.

## Limitaciones

El laboratorio tiene una finalidad didáctica.
No constituye una validación completa para producción.

## Reproducción

docker compose up -d postgres mysql
docker compose run --build --rm python
