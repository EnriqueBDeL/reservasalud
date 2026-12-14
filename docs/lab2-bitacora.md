# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Parte B3 - Reglas del negocio

Comprobé `reservar` y `cancelar` en `src/citas_api/servicio_citas.py`.

#### Reservar

- Si la especialidad no existe, devuelve HTTP 422: `Especialidad desconocida`.
- Si falta el paciente o el teléfono, devuelve HTTP 422: `Faltan datos del paciente`.
- Si el teléfono no contiene solo dígitos, además de un posible `+`, o tiene menos de nueve dígitos, devuelve HTTP 422: `Teléfono no válido`.
- Si la fecha no se puede interpretar como `datetime`, devuelve HTTP 422: `Fecha no válida`.
- Si la fecha de inicio es anterior al instante actual, devuelve HTTP 422: `No se puede reservar en el pasado`.
- Si la cita empieza en sábado o domingo, devuelve HTTP 422: `La consulta no abre en fin de semana`.
- Si el inicio no cae en un múltiplo de 15 minutos o contiene segundos, devuelve HTTP 422: `Las citas empiezan cada 15 minutos`.
- Si el inicio es anterior a las 08:00 o posterior a las 19:30, devuelve HTTP 422: `Fuera del horario de consulta`.
- Si no queda un profesional libre en esa especialidad y franja, devuelve HTTP 409: `No hay profesionales libres`.
- Una reserva válida de cardiología dura 45 minutos; las demás duraciones se toman de `DURACIONES`.

#### Cancelar

- Si la cita no existe, devuelve HTTP 404: `La cita no existe`.
- Si la cita ya estaba cancelada, devuelve HTTP 409: `La cita ya estaba cancelada`.
- Si la cita ya ha pasado, devuelve HTTP 409: `La cita ya ha pasado`.
- Si quedan menos de 24 horas hasta el inicio, devuelve HTTP 409: `Solo se puede cancelar con 24 horas de antelación`.
- Si la cancelación es válida, devuelve HTTP 204 y envía un SMS con asunto `Cita cancelada`.

#### Pruebas manuales realizadas

Probé en `http://localhost:18000/docs` al menos tres solicitudes rechazadas:

- Especialidad `traumatologia`: HTTP 422, `Especialidad desconocida`.
- Paciente vacío: HTTP 422, `Faltan datos del paciente`.
- Fecha pasada (`2026-11-30T10:00:00`): HTTP 422, `No se puede reservar en el pasado`.

### Parte B4 - Mapa de componentes

![Mapa de componentes B4](./evidencias/capturas/mapa-componentes-b4.svg)

- Han salido 3 flechas rojas: PostgreSQL, el servidor SMTP/Mailpit y el reloj del sistema.
- Significa que `reservar` no puede probarse como una función completamente aislada sin sustituir o controlar esas dependencias. Para usar Docker arrancado, se necesitan PostgreSQL y Mailpit reales; además, `datetime.now()` hace que las pruebas dependan de la hora real y puedan ser no deterministas. Por eso las pruebas unitarias deberán inyectar un repositorio, un notificador y un reloj controlable.

### Parte C1 - Línea base de SonarQube Cloud

| Medida (dónde está) | Valor | Qué os dice |
|---|---:|---|
| Lines of Code (Overview) | 622 líneas | Tamaño del código analizado en `main`. |
| Maintainability rating y número de issues (Overview) | A; 10 issues de mantenibilidad | El mantenimiento se clasifica con grado A. |
| Technical Debt (Measures -> Maintainability) | 89 min (1 h 29 min) | Es el esfuerzo estimado para corregir los problemas de mantenibilidad. |
| Technical Debt Ratio (Measures -> Maintainability) | 0,5 % | Es la proporción del coste de desarrollo estimado que representa la deuda. |
| Security issues y Security Hotspots (Overview) | 9 security issues; 0 hotspots de seguridad | Hay vulnerabilidades o problemas de seguridad abiertos, pero no se muestran hotspots sin revisar. |
| Duplications (Overview) | 0 % | No se detectan líneas duplicadas en el código analizado. |

Resumen adicional visible en SonarQube:

- Issues totales: 37.
- Security rating: E.
- 9 security issues, distribuidas en 3 bloqueantes, 4 medias y 2 bajas.
- Security hotspots: 0.
- Reliability rating: A.
- 18 reliability issues, todas de severidad alta.
- Maintainability rating: A.
- 10 maintainability issues.
- Quality gate: no calculado (`Not computed`, aún faltan análisis).
- Cobertura: no disponible.

### Parte C2 - Complejidad ciclomática

#### Complejidad manual de `cancelar`

El método `cancelar` contiene cuatro predicados `if`:

1. `fila is None`: comprueba si la cita existe.
2. `fila.estado != "activa"`: comprueba si ya está cancelada.
3. `fila.inicio < datetime.now()`: comprueba si la cita ya ha pasado.
4. `fila.inicio - datetime.now() < timedelta(hours=24)`: comprueba si quedan menos de 24 horas.

Por tanto:

`V(G) = P + 1 = 4 + 1 = 5`.

Ruff informa `V(G) = 5` para `cancelar`, por lo que coincide con el cálculo manual.

Para recorrer sus caminos hacen falta al menos 5 pruebas independientes. Dos de ellas dependen del reloj real, por lo que en la refactorización conviene usar un `RelojFijo` para comprobar de forma determinista las cancelaciones pasadas y con menos de 24 horas.

#### Valor de Ruff para `reservar`

La salida de Ruff con el umbral C901 igual a 1 informa:

`reservar: V(G) = 13`.

El heredado es más complejo porque combina validación de datos, fechas, horario, duración, consulta de profesionales, comprobación de solapamiento y envío de SMS.

#### Umbral propuesto para código nuevo

Propongo un umbral máximo de `V(G) <= 10`.

Es más permisivo que el umbral de diagnóstico usado en Ruff (`max-complexity=1`, empleado solo para detectar todas las funciones con más de un camino) y coincide con el umbral habitual por defecto de la herramienta McCabe. Limitarlo a 10 permite detectar funciones con demasiadas decisiones sin impedir funciones razonables, y las obligaría a dividirse en reglas pequeñas como validaciones, casos de uso y adaptadores.

### Parte C3 - Hotspot de cambio y complejidad

Conté los commits que modificaron cada archivo y sumé la complejidad McCabe de todas sus funciones con Ruff:

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---:|---:|---:|
| `src/citas_api/servicio_citas.py` | 10 | 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 | 15 |

El total 24 de `servicio_citas.py` corresponde a `__init__` (1), `crear_tablas` (3), `reservar` (13), `cancelar` (5) e `historial` (2). El total 5 de `main.py` corresponde a sus cinco funciones, cada una con V(G) = 1.

`servicio_citas.py` es el hotspot: su puntuación es 240, frente a 15 para `main.py`; la diferencia es de 225 puntos y la puntuación es 16 veces mayor. En los 10 commits de `servicio_citas.py`, Marta Ruiz hizo 8 (80 %) y Óscar Lema 2. Esa concentración implica riesgo de bus factor: si Marta no está disponible, el mantenimiento podría depender del conocimiento de una sola persona. El historial de commits es solo una aproximación y no demuestra por sí solo quién conoce actualmente el código.

De los 15 mensajes de commit del repositorio, 4 siguen Conventional Commits (`chore:`, `feat(dominio):`, `docs:` y `fix:`).

### Parte C4 - Ratio de deuda técnica

SonarQube usa `D = sqale_index` como deuda técnica en minutos y `L = ncloc` como líneas de código. El coste estimado de escribir el código es `30 min/línea`, así que:

1. **Datos:** `D = 89 min`, `L = 622 líneas`, `c = 30 min/línea`.
2. **Coste estimado de desarrollo:** `c × L = 30 min/línea × 622 líneas = 18 660 min`.
3. **Sustitución:** `Ratio = D / (c × L) × 100 % = 89 / 18 660 × 100 % = 0,476956… % ≈ 0,48 %`.
4. **Comprobación:** SonarQube muestra `0,5 %`; coincide al redondear a una décima. La API devuelve `sqale_debt_ratio = 0.5` y `sqale_rating = 1` (A).

**Interpretación y decisión (paso 6):** la calificación es A porque el ratio (≈ 0,48 %) está por debajo del 5 %. No refleja por completo el miedo del equipo a tocar el código: en C2, `reservar` tiene V(G) = 13; en C3, `servicio_citas.py` tiene la puntuación hotspot más alta (240) y el 80 % de sus cambios corresponde a una sola persona. SQALE estima deuda a partir de problemas de mantenibilidad, pero no mide directamente la complejidad ciclomática, las dependencias externas ni la concentración de conocimiento. La A es una señal favorable sobre deuda estimada, no un diagnóstico completo del riesgo.

Fuente de las medidas de `main`: [API pública de SonarQube Cloud](https://sonarcloud.io/api/measures/component?component=EnriqueBDeL_reservasalud&metricKeys=ncloc,sqale_index,sqale_debt_ratio,sqale_rating).

### Parte C5 - Vulnerabilidad de inyección SQL

La consulta de historial construye el SQL incorporando directamente el teléfono recibido por la ruta. De este modo, un valor como `x' OR '1'='1` puede alterar el predicado de búsqueda y devolver citas de otros pacientes.

Para documentarla en un borrador privado de GitHub:

- **Título:** `Inyección SQL en el historial de pacientes`
- **Paquete:** `citas-api`
- **Versión afectada:** `0.9`
- **Versión corregida:** pendiente; el borrador se cerrará al terminar el arreglo
- **Severidad:** alta
- **CWE:** `CWE-89`
- **Summary:** SQL injection in the patient appointment history endpoint (`GET /pacientes/{telefono}/citas`) may expose other patients' appointment records.
- **Proof of concept:** En una instancia local con datos ficticios, se comparó el historial normal con la solicitud de prueba indicada por el laboratorio. Si la segunda devuelve citas pertenecientes a otros teléfonos, queda reproducida la vulnerabilidad. No se incluyen datos reales ni el payload en el aviso.
- **Impact:** Una persona sin autenticar que pueda acceder a la API podría consultar citas de otros pacientes, incluida información relacionada con la atención sanitaria. Esto afecta principalmente a la confidencialidad de datos de salud y supone riesgo RGPD.

**Severidad y plazo:** asigné **alta** porque el acceso puede revelar información sanitaria de terceros aunque no permita, según el dato disponible, modificar citas ni dejar fuera de servicio la API. Según el plan de ReservaSalud, una vulnerabilidad alta debe corregirse en **7 días**.

**Detección en Sonar:** SonarQube no señaló claramente esta vulnerabilidad en el análisis de C1. De los 9 security issues observados, no consta que ninguno describiera una inyección SQL en `historial`; Sonar la clasificó globalmente dentro de los problemas de seguridad vistos, pero no aparece como una vulnerabilidad SQL confirmada.

## Sesión 2 (Partes D a F)

### Parte E4 - Caracterización de cancelación e historial

Las pruebas caracterizan la cancelación válida y su SMS, los errores al cancelar dos veces o una cita inexistente, la liberación del hueco tras cancelar, el orden y estado de las citas del historial, el historial vacío y las duraciones de las tres especialidades.

No añadí una prueba automática para cancelar con menos de 24 horas de antelación: la regla usa `datetime.now()` y el resultado de una prueba basada en “mañana” depende del día y la hora de ejecución. Además, una cita de mañana podría caer en fin de semana o fuera del horario permitido. En la Parte G se hará determinista usando un reloj controlable.

## Sesión 3 (Partes G y H)

### Parte G7 - Pruebas unitarias con dobles

Añadí un repositorio en memoria (fake), un notificador espía (spy) y un reloj fijo (stub). Las pruebas cubren la asignación del primer profesional disponible, el siguiente profesional cuando el primero está ocupado, la falta de disponibilidad sin SMS, la cancelación de citas inexistentes y pasadas, y los tres límites de antelación para cancelar. También comprueban que la API traduce errores de dominio a HTTP 404 y 422.

Las 10 pruebas unitarias pasan sin los servicios de ReservaSalud. La regla de cancelación es determinista: se permite cancelar con 24 horas exactas o más, y se rechaza con 23 horas y 59 minutos.

### Parte G8 - Tiempo y determinismo

Medí cada suite cinco veces con `scripts/medir_suites.sh`. La caracterización tuvo 32 casos, con una media de 6,169 s de tiempo de pruebas (192,8 ms por caso); la suite unitaria tuvo 10 casos, con una media de 0,114 s (11,4 ms por caso).

Para una suite hipotética de 400 casos y un 90 % de pruebas unitarias:

1. **Todas de caracterización:** `400 × 192,8 ms = 77 120 ms = 77,12 s`.
2. **Pirámide 90/10:** `0,9 × 400 × 11,4 ms + 0,1 × 400 × 192,8 ms = 4 104 ms + 7 712 ms = 11 816 ms = 11,816 s`.
3. **Comparación:** `77,12 / 11,816 ≈ 6,53`; la suite piramidal tardaría unas 6,53 veces menos con estos promedios.

La suite unitaria cumple la comprobación de capacidad para ser probada: corre con los servicios de ReservaSalud parados y usa un reloj fijo. Sin embargo, actualmente solo 10 de los 42 casos de la suite son unitarios (23,8 %), así que el conjunto todavía no alcanza el objetivo del plan de ACS de 90 %.

Guardé E10a con las mediciones y E10b con las pruebas unitarias tras parar los contenedores de este proyecto. Usé `docker compose stop` para conservar los volúmenes y limité la comprobación de contenedores al proyecto ReservaSalud.

### Parte H2 - Contratos de arquitectura

Los contratos comprueban las capas, las dependencias prohibidas del dominio y las dependencias prohibidas de los casos de uso. La prueba de fuego demuestra la dependencia transitiva: `aplicacion` importa `dominio.modelos`, así que si `modelos` importa `smtplib` o SQLAlchemy, el grafo completo desde `aplicacion` también llega a esos paquetes. Por eso se rompe el contrato de aplicación aunque no se haya editado ningún archivo de esa capa. Esto demuestra que una revisión solo de imports directos no basta para proteger la arquitectura.

### Parte I4 - Dependencia vulnerable sin uso

Trivy comprueba las dependencias durante las ejecuciones del pipeline y puede bloquear un PR o push si el manifiesto contiene una versión vulnerable. Dependabot vigila las dependencias y puede avisar o abrir un PR cuando se publica un aviso nuevo, aunque no haya cambios ni una ejecución del pipeline. Por eso, si mañana se publica una CVE nueva para una dependencia que hoy está limpia, Dependabot puede alertarnos de forma continua; Trivy la detectará en la siguiente ejecución de su análisis.

## Sesión 4 (Partes I y J)
