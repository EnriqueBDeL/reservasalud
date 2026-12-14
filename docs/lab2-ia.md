He leído la política de uso de IA de la asignatura.
# Declaración de uso de IA · Lab 2 · E017
## Entrada 1
- **Herramienta:** ChatGPT
- **Prompt (literal, copiado tal cual):**
¿Cómo pongo un nombre legible a cada caso de un pytest.mark.parametrize?
- **Código recibido:** @pytest.mark.parametrize("hora", ["07:45", "08:00"], ids=str)
- **Dónde lo usé:** Parte E, tests/caracterizacion/test_horario.py
- **Propósito:** que la salida de pytest diga qué hora falla, no «hora0»
- **Qué hace:** ids=str convierte cada valor en el nombre del caso, y pytest
lo muestra entre corchetes: test_horario[07:45]
- **Evidencia de ejecución:** salida de pytest -v en la bitácora, sesión 2
