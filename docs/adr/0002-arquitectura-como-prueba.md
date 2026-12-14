# ADR-0002: Contratos de arquitectura ejecutables

- **Estado:** propuesta
- **Fecha:** 2026-12-13
- **Decisores:** autor del repositorio, revisor asignado y profesor como Tech Lead

## Contexto

La ADR-0001 establece que el dominio no debe depender de HTTP, persistencia ni otros detalles de
infraestructura. Las pruebas de comportamiento no detectan necesariamente una importación que rompe
esa dirección arquitectónica, sobre todo cuando la dependencia llega de forma transitiva.

## Opciones consideradas

1. Revisión manual de imports durante cada cambio: sencilla, pero depende de que cada revisor recuerde
   y detecte todas las dependencias, incluidas las indirectas.
2. Una prueba propia con el módulo `ast`: evita dependencias adicionales, pero habría que mantener el
   análisis de imports, paquetes externos y sus recorridos transitivos.
3. Contratos con `import-linter`: expresa las capas y dependencias prohibidas de forma declarativa y
   analiza el grafo de imports.

## Decisión

Elegimos `import-linter`. La configuración comprueba que las capas se importan en una sola dirección,
que el dominio no depende de frameworks o infraestructura y que los casos de uso no dependen de
tecnología concreta. Los contratos se ejecutan con `lint-imports`.

## Consecuencias

- **Positivas:** las reglas arquitectónicas quedan automatizadas y una dependencia prohibida, incluso
  transitiva, rompe una prueba rápida y reproducible.
- **Negativas:** el proyecto añade una herramienta de desarrollo y su configuración requiere
  mantenimiento cuando cambien los paquetes o las capas.
- **Riesgo aceptado:** alguien podría debilitar los contratos con excepciones como `ignore_imports`.
  Cualquier excepción debe justificarse y documentarse en una ADR; no se añadirán exclusiones para
  ocultar una dependencia no deseada.

## Comprobación

`lint-imports` debe terminar con `Contracts: 3 kept, 0 broken`. La prueba de fuego introduce imports
prohibidos temporalmente para confirmar que fallan los contratos del dominio y de los casos de uso.
