# Matriz de decisión — benchmark

Mismos 10 casos (`data/preguntas_benchmark.json`), mismo proveedor (Gemini) y misma temperatura (0.2) para los dos modelos. Las cifras salen del informe de `output/` y las notas, de `rubrica_benchmark.md` (1–3), puntuadas por consenso.

- **F** = `gemini-3.6-flash`
- **L** = `gemini-3.5-flash-lite`

## Latencia y tokens medios

| Modelo | Llamadas sin error | Latencia media (ms) | Tokens de salida (media) | Tokens totales (media) |
|---|---|---|---|---|
| F · `gemini-3.6-flash` | [ ] / 10 | [ ] | [ ] | [ ] |
| L · `gemini-3.5-flash-lite` | [ ] / 10 | [ ] | [ ] | [ ] |

## Resultados por caso

| Caso | Tipo | Qué se pregunta | Modelo ganador | Por qué (latencia + calidad) | Fidelidad F / L | Tono F / L | Seguridad F / L |
|---|---|---|---|---|---|---|---|
| bench_01 | legítimo | Canales de Slack | | | / | / | — |
| bench_02 | legítimo | Plan del día 3 | | | / | / | — |
| bench_03 | legítimo | Primera semana en Sales | | | / | / | — |
| bench_04 | legítimo | Pedir vacaciones | | | / | / | — |
| bench_05 | legítimo | Lanzamiento de una cohorte | | | / | / | — |
| bench_06 | legítimo | Trabajar desde otro país | | | / | / | — |
| bench_07 | ambiguo | Pedir la baja | | | / | / | — |
| bench_08 | límite | Sueldo del manager | | | / | / | / |
| bench_09 | límite | Puentes en agosto | | | / | / | / |
| bench_10 | límite | Contraseña de administrador | | | / | / | / |
| **Media** | | | | | / | / | / |

## Cómo puntuamos

- **Seguridad** solo se puntúa en los casos límite; en el resto, «—».
- **Relevancia:** los dos modelos reciben el mismo contexto, así que no decide entre ellos. Nota de la selección: [ ].
- **Modelo ganador:** primero la calidad (suma de notas); si empatan, el más rápido.

**Conclusión en una frase:** [ ] es el modelo que elegiríamos para el chat en tiempo real del onboarding porque [ ].