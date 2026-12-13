# ADR-0001: Arquitectura hexagonal para citas-api

- **Estado:** propuesta
- **Fecha:** 2026-12-13
- **Decisores:** autor del repositorio, revisor asignado y profesor como Tech Lead

## Contexto

`citas-api` 0.9 concentra SQL, reglas de negocio, envío de SMS, reloj del sistema y errores HTTP en
`ServicioCitas`. El método `reservar` tiene V(G) 13 y `cancelar` tiene V(G) 5. `servicio_citas.py` es el
hotspot medido: 10 cambios y suma de complejidad 24 producen una puntuación aproximada de 240.
El 80 % de sus cambios fue realizado por una sola persona, y el ratio de deuda técnica era 0,48 %
(Sonar mostraba 0,5 %).

La clase necesita PostgreSQL, SMTP y el reloj real, por lo que no se puede probar `reservar` de forma
puramente local sin operar sus dependencias externas. Además, el dominio conoce `HTTPException`,
SQLAlchemy y `smtplib`, lo que hace que una modificación arrastre varias responsabilidades.

## Opciones consideradas

1. Arquitectura hexagonal con puertos y adaptadores: el dominio declara interfaces, los casos de uso
   reciben repositorio, notificador y reloj por inyección, y una raíz de composición elige los adaptadores.
2. Capas clásicas sin inversión de dependencias: separar carpetas o clases, pero permitir que el dominio
   importe SQLAlchemy, SMTP o tipos HTTP.
3. No refactorizar y probar solo de extremo a extremo: dejar `ServicioCitas` como está y confiar en
   pruebas con PostgreSQL, Mailpit y Docker.
4. Reescribir citas-api desde cero, sin conservar el servicio heredado.

## Decisión

Elegimos puertos y adaptadores con arquitectura hexagonal. El dominio queda como reglas puras, los casos
de uso reciben sus dependencias por constructor y la raíz de composición monta PostgreSQL, SMTP y el
reloj reales. Refactorizamos en pasos pequeños y protegemos el comportamiento heredado con pruebas de
caracterización antes de retirar `ServicioCitas`.

## Consecuencias

- **Positivas:**
  - Las reglas pueden probarse con dobles sin arrancar Docker.
  - El dominio deja de depender de HTTP, SQLAlchemy y smtplib.
  - Las pruebas pueden controlar el reloj y evitar cancelaciones no deterministas.
  - Las responsabilidades pueden evolucionar por separado.
- **Negativas (lo que aceptamos pagar):**
  - Se añaden carpetas, protocolos, adaptadores y una raíz de composición.
  - Habrá más interfaces y mapeos entre entidades de dominio y modelos SQL.
  - La refactorización puede introducir errores transitorios si no se mantienen las pruebas en verde.
- **Cómo sabremos si nos equivocamos:**
  - No debe haber dependencias prohibidas ni contratos de import-linter rotos en `main`.
  - Las pruebas de caracterización deben seguir pasando sin cambiar respuestas ni efectos.
  - Las pruebas unitarias deben pasar con Docker detenido.
  - El indicador principal será la complejidad máxima de código nuevo: no superar 10 para una función
    salvo excepción documentada.
