# Digitaliza y Conecta · Laboratorio 01
## Dos compradores, una unidad
Autor del proyecto editorial: Antonio Heredia Morante.

Objetivo: reproducir una condición de carrera provocada por separar la lectura de existencias de la decisión de compra, y corregirla mediante una actualización condicional y una transacción.

### 1. Arrancar
Abre una terminal en esta carpeta. No requiere instalar Python en el anfitrión.
Los contenedores no publican puertos; tus instalaciones existentes de PostgreSQL y MySQL no se utilizan. Las credenciales son ficticias, exclusivamente para este entorno.

```bash
docker compose up -d postgres mysql
docker compose run --build --rm python
```

Para probar un motor por separado:
```bash
docker compose run --rm python --motor postgres
docker compose run --rm python --motor mysql
```

### 2. Qué debes comprobar
Resultados esperados y confirmados en dos ejecuciones:
| Motor | Caso | Stock final | Pedidos confirmados |
|---|---|---:|---:|
| PostgreSQL | Vulnerable | -1 | 2 |
| PostgreSQL | Corregido | 0 | 1 |
| MySQL | Vulnerable | -1 | 2 |
| MySQL | Corregido | 0 | 1 |

El orden de los mensajes puede variar. Las dos sesiones leen stock=1 en READ COMMITTED antes de continuar. El caso vulnerable depende únicamente de esa lectura anterior. La solución reevalúa la condición en el UPDATE, comprueba rowcount e inserta el pedido antes del COMMIT. Si no se reserva una unidad, se hace ROLLBACK. Si falla la inserción, también se revierte la reserva.

No es una recomendación universal para cualquier sistema de ventas. Un diseño real requiere restricciones de integridad, idempotencia, gestión de reintentos, cancelaciones y pruebas adicionales. Se omite deliberadamente CHECK(stock >= 0) en la demostración para hacer visible el error; incorpóralo como defensa adicional.

### 3. Actividades con IA generativa
Usa los siguientes prompts con el propio código didáctico, sin datos personales ni secretos.

1. «Analiza laboratorio.py. Identifica exactamente dónde se produce la condición de carrera y dibuja una secuencia de ambas transacciones. No supongas que se ha ejecutado».
2. «Compara esta actualización condicional con SELECT ... FOR UPDATE en PostgreSQL y MySQL/InnoDB. Indica supuestos de aislamiento y situaciones de bloqueo. Cita documentación oficial verificable».
3. «Propón una prueba con 10 compradores y 3 unidades. Define qué invariantes deberían cumplirse antes de escribir el código. No cambies la transacción sin justificarlo».
4. «Diseña una prueba en la que falle la inserción del pedido después de reducir el stock. ¿Cómo verificamos que ROLLBACK restaura la unidad?».

Comprueba cada respuesta con las fuentes oficiales y ejecutando pruebas. La IA propone; el alumno valida.

### 4. Capturar evidencia
Guarda la salida real de la terminal o haz una captura. No publiques los resultados esperados como si fueran mediciones.
Si la ejecución falla, copia el mensaje completo para diagnosticarlo.

### 5. Cerrar
```bash
docker compose down
```
Elimina únicamente los contenedores y la red de este proyecto. No se incluye una orden para borrar volúmenes o datos.

### Estado de verificación
Laboratorio verificado el 29 de diciembre de 2026 mediante dos ejecuciones consecutivas en Docker. Las cuatro comprobaciones han sido superadas en ambas ejecuciones. Consulta los [resultados documentados](./RESULTADOS.md).
