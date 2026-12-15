# ADR-0003: Eliminar `python-multipart`

- **Estado:** propuesta
- **Fecha:** 2026-12-13
- **Decisores:** autor del repositorio, revisor asignado y profesor como Tech Lead

## Contexto

`python-multipart==0.0.17` está declarado en `requirements.in` y en el lockfile, pero no hay imports
ni usos en el código. Se había añadido para una función aplazada de subida de justificantes médicos.
Trivy y Dependabot señalan cuatro vulnerabilidades altas asociadas a esta dependencia.

## Opciones consideradas

1. Actualizar `python-multipart` a una versión corregida. Resuelve las alertas conocidas, pero conserva
   una dependencia que el servicio no necesita.
2. Mantenerla como dependencia opcional o ignorar las alertas hasta implementar la subida de archivos.
   Esto mantiene el coste de revisar y actualizar una dependencia sin uso.
3. Eliminarla de las dependencias directas y regenerar el lockfile; añadir una versión corregida y
   revisada cuando se implemente la función que la necesite.

## Decisión

Elegimos eliminar `python-multipart` de `requirements.in` y regenerar `requirements.txt` con
`pip-compile`. La funcionalidad de subida está aplazada y ninguna ruta ni módulo actual importa la
dependencia, así que su eliminación no cambia el comportamiento de citas-api.

## Consecuencias

- **Positivas:** desaparece del lockfile el paquete que origina las alertas y se reduce la superficie
  de dependencias del proyecto.
- **Negativas:** si se implementa la subida de justificantes, habrá que volver a evaluar y añadir una
  versión segura de la dependencia en ese momento.
- **Cómo sabremos si nos equivocamos:** la instalación desde `requirements.txt`, la suite y los gates
  deben seguir pasando; Trivy debe dejar de encontrar `python-multipart` en el manifiesto escaneado.
