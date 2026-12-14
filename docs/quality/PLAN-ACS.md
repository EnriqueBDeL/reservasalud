# Plan de ACS · ReservaSalud · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-13 | Autor del repositorio | Diagnóstico inicial de citas-api, requisitos RC-n, gates G0-G3 y decisión de arquitectura |
| 0.1 (cierre Lab 2) | 2026-12-13 | Autor del repositorio | Gates G0-G3 implantados y métricas finales registradas para v1.0.0 |

## 1. Propósito, alcance y contexto  ·  Lab 2
`citas-api` es el servicio web de ReservaSalud que permite reservar, cancelar y consultar citas de pacientes.
Se usa desde una interfaz web o cliente HTTP y trata datos personales y de salud; por tanto, la confidencialidad,
la integridad y la trazabilidad son parte del alcance desde esta versión.

**Características críticas:** seguridad, fiabilidad, mantenibilidad y capacidad de ser probado.
La línea base publicada en la rama `main` muestra 622 líneas de código, deuda técnica de 89 minutos,
ratio de deuda técnica del 0,48 % y calificación A de mantenibilidad en SonarQube. El análisis registró
37 issues, incluidos 9 problemas de seguridad y 10 de mantenibilidad. La complejidad manual y de Ruff
son 5 para `cancelar` y 13 para `reservar`; la revisión estructural identificó `servicio_citas.py` como hotspot
con una puntuación 240 frente a 15 de `main.py`, y un 80 % de sus cambios está concentrado en Marta Ruiz.

| ID | Característica / subcaracterística | Requisito medible | Evidencia |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas fuera del plazo de la sección 8 | Semgrep, Trivy y SonarQube Cloud |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en `main` | import-linter en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad de ser probado (testability) | 90 % de las pruebas deben ser unitarias, medidas sobre la suite cuando la pirámide esté definida; las reglas de fecha deben usar `RelojFijo` | pytest unitario sin Docker y medición de G.8 |
| RC-4 | Fiabilidad · Tolerancia a entradas incorrectas | 422 con el mensaje exacto de carácter para las clases de entrada no válidas conocidas | Suite de caracterización de reserva |
| RC-5 | Seguridad · Integridad de datos | 0 consultas SQL construidas concatenando o formateando cadenas; toda consulta externa usa parámetros enlazados | Regla propia Semgrep `sql-construida-con-cadenas` |
| RC-6 | Fiabilidad · Disponibilidad para reservar citas | Para «Reservar cita», disponibilidad objetivo, latencia y porcentaje de éxito se medirán en el Lab 5 | SLO y traza aún no disponibles; objetivo borrador pendiente |

## 2. Marco normativo  ·  Lab 2
**RGPD:** las citas contienen datos de salud y identificadores personales. Las pruebas usan datos ficticios,
no deben registrar pacientes reales, capturas ni payloads sensibles, y el acceso al historial debe limitarse al
paciente correspondiente. El borrador de vulnerabilidad y las evidencias se guardan sin datos personales reales.

**CRA o NIS2:** citas-api es un componente SaaS utilizado por clínicas y procesa datos personales; se aplica
un enfoque preventivo de gestión de vulnerabilidades y cadena de suministro según los principios del CRA
para productos con componentes digitales y de NIS2 para su explotación en servicios esenciales o importantes.
La decisión final sobre clasificación jurídica corresponde a la organización.

**AI Act:** en el Lab 2, la IA se usa como asistente de revisión y no toma decisiones sobre pacientes.
La clasificación actual es de riesgo mínimo y se revisará en el Lab 3 si la asistencia sobre huecos influye
en decisiones médicas o administrativas.

## 3. Organización y roles  ·  Lab 2
| Actividad | Autor | Revisor asignado | Profesor / Tech Lead |
|---|---|---|---|
| Código y pruebas | R | C | A |
| Plan y ADR | R | C | A |
| Reglas y umbrales G0-G3 | R | C | A |
| Fusión en `main` | C | R | A |
| Revisión de riesgos y excepciones | C | C | R/A |

R = responsable, A = aprueba, C = consultado. La ruta protegida usa CODEOWNERS y el revisor asignado
debe aprobar los cambios donde tenga designada propiedad.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2
Un PR está terminado cuando cumple todas estas condiciones:

- Tiene Issue enlazado y título en formato Conventional Commits.
- Está limitado a un motivo y contiene la plantilla rellena.
- Los cambios locales pasan Ruff, import-linter y las pruebas aplicables.
- Las pruebas de caracterización siguen en verde después de una refactorización.
- G0, G1, G2 y G3 están verdes o tienen una excepción documentada por break-glass.
- Tiene la aprobación del revisor asignado y los comentarios bloqueantes resueltos.
- El uso de IA, si existe, está declarado en `docs/lab2-ia.md` y el código generado fue ejecutado y entendido.
- Las evidencias se crean con `scripts/evidencia.sh` y se referencian en `docs/evidencias/lab2/INDICE.md`.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3
En esta fase se quiere una pirámide predominantemente unitaria, con menos pruebas de integración y una
capa pequeña de extremo a extremo. Las pruebas unitarias usan fake, spy y stub y pueden ejecutarse sin Docker;
las de caracterización usan PostgreSQL y Mailpit reales; las rutas HTTP deben seguir fijando respuestas y
efectos observables.

Como estado inicial, el objetivo es proteger las reglas heredadas antes de cambiar el comportamiento.
No se fija todavía cobertura global ni pruebas de mutación: se completará en el Lab 3 a partir de mediciones
reales. Los datos serán ficticios y cada prueba aislará su base de datos y buzón.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
| Gate | Criterio | Umbral | Acción | Estado | Responsable | Evidencia |
|---|---|---|---|---|---|---|
| G0 | Estilo, secretos y arquitectura antes del commit | Ruff limpio, 0 secretos añadidos, 3 contratos de arquitectura verdes | Bloqueo hard por pre-commit | Implantado | Autor del cambio | `.pre-commit-config.yaml` y E12a/E12b |
| G1 | Build, pruebas, SAST y SCA en cada PR | pytest verde; Semgrep 0 hallazgos propios/registrados bloqueantes; Trivy 0 CVE altas/críticas corregibles | Bloqueo hard | Implantado | Autor y revisor | `.github/workflows/calidad.yml` y E13/E14a |
| G2 | Código nuevo según «Sonar way» | 0 issues nuevos, hotspots revisados, cobertura nueva >= 80 %, duplicación nueva <= 3 % | Bloqueo hard | Implantado | Responsable de calidad | Check `G2 · SonarQube Cloud` y E13b |
| G3 | Propiedad y revisión del código | 1 aprobación válida, de CODEOWNER, sin aprobaciones obsoletas y conversaciones resueltas | Bloqueo hard | Implantado | Revisor asignado | Ruleset `main protegida`, `.github/CODEOWNERS` y E14b/E14c |
| G4 | Seguridad de despliegues e imágenes | Planificado | Planificado | Planificado | Responsable de plataforma | Evidencia del Lab 4 |
| G5 | Pruebas dinámicas y extremo a extremo | Planificado | Planificado | Planificado | Responsable de calidad | Evidencia del Lab 3 |
| G6 | Producción, SLO e incidentes | Planificado | Planificado | Planificado | Operaciones | Evidencia del Lab 5 |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4
G0 impide que entren secretos por Git. G1 combina Semgrep para vulnerabilidades propias y Trivy para
dependencias conocidas. Dependabot vigila las alertas continuas.

Los plazos de respuesta son: vulnerabilidad crítica, 48 horas; alta, 7 días; media, 30 días; baja, 90 días,
salvo un plazo distinto aprobado y registrado. Una vulnerabilidad no se trata como Issue público:
se usa un Security Advisory privado hasta que exista corrección y versión corregida.

Controles previstos al finalizar el Lab 2: consulta SQL parametrizada, regla Semgrep contra SQL construido
dinámicamente, lockfiles exactos, Gitleaks, revisión de CODEOWNERS y análisis de SAST/SCA en el PR.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5
| Métrica | Línea base Lab 2 | Objetivo / umbral | v1.0.0 |
|---|---:|---:|---:|
| Líneas de código | 622 | Sin objetivo de crecimiento aislado | 695 |
| Deuda técnica | 89 min | Ratio del código nuevo <= 5 % | 81 min |
| Ratio de deuda técnica | 0,48 % (Sonar: 0,5 %) | <= 5 % | 0,4 % |
| Mantenibilidad | Rating A; 10 issues | Sin degradación nueva | Rating A (1.0) |
| Complejidad máxima medida | `reservar` 13; `cancelar` 5 | Código nuevo <= 10 | `validar_solicitud` 8 |
| Hotspot | `servicio_citas.py`, puntuación 240 | Reducir tras refactorizar | `servicio_citas.py` eliminado (arquitectura hexagonal) |
| Seguridad | 9 security issues; vulnerabilidad SQL encontrada | 0 vulnerabilidades altas/críticas fuera de plazo | 5 vulnerabilidades; 0 hotspots (SQLi corregida) |
| Pruebas | 1 prueba heredada visible | >= 25 casos de caracterización | 42 pruebas (32 caracterización + 10 unitarias) |

## 13. Riesgos  ·  Lab 2
| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Concentración de conocimiento: Marta Ruiz realizó el 80 % de los cambios de `servicio_citas.py` | Alta | Alta | Refactorizar en pasos pequeños, documentar ADR, revisar el código por un compañero y mantener pruebas que describan el comportamiento |
| Complejidad heredada: `reservar` tiene V(G) 13 y crea dependencias externas | Alta | Alta | Separar dominio, casos de uso y adaptadores; usar inyección y un umbral máximo de 10 para código nuevo |
| Exposición de datos de salud por SQL construida con entradas externas | Media | Crítica | Parametrizar consultas, mantener la regla Semgrep propia y corregir con prueba en rojo/verde |

## 14. Mejora continua y revisión  ·  Lab 2
El plan se revisa al cerrar cada laboratorio y antes de cualquier cambio relevante de arquitectura o modelo
de datos. El responsable de calidad prepara la revisión, el revisor asignado la valida y el profesor/Tech Lead
aprueba la versión.

Las modificaciones entran por Pull Request, quedan registradas en la tabla de versiones y conservan su
historial en GitHub. Los umbrales se comparan con la línea base medible de este laboratorio y no se toman
automáticamente de planes de otro tamaño o madurez.
