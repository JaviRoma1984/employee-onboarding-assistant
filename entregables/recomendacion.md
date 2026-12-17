# Recomendación — Employee Onboarding Assistant

## Caso de uso

Asistente para empleados nuevos de Bridge SA en sus primeros 30 días: responde dudas sobre herramientas, primeros pasos, cultura y vacaciones con la documentación interna, genera el checklist de cada día de la primera semana y deriva a People, IT o al manager cuando falta información. No atiende a participantes de los programas formativos, no da datos salariales ni de otras personas y no inventa políticas.

## ¿Por qué un LLM de texto y no otra familia de modelo?

La entrada es una pregunta libre y la salida, una respuesta en texto o un plan en JSON. La documentación cambia y no tenemos datos etiquetados para entrenar un clasificador; con el contexto en el prompt basta con actualizar los JSON. Un modelo de embeddings solo encontraría documentos, pero no redactaría la respuesta, y los de imagen o voz no aplican. Una parte se resuelve sin modelo: validar la entrada, rechazar lo sensible o ajeno y elegir los documentos.

## Modelo recomendado para producción

**`gemini-3.5-flash-lite`** para el chat en tiempo real, porque en nuestro benchmark (10 casos, una ejecución) puntuó igual o mejor que `gemini-3.6-flash` (68 puntos frente a 65 en fidelidad, tono y seguridad), tardó la mitad (mediana de 5,5 s frente a 10,1 s) y gastó casi la mitad de tokens (954 frente a 1765 de media). En el chat, la rapidez es lo que nota quien pregunta.

## Modelo alternativo (opcional)

No recomendamos un segundo modelo hoy. `gemini-3.6-flash` podría tener sentido para generar checklists en lote, porque ahí nadie espera y la latencia pesa menos que la calidad, pero el benchmark no midió checklists y no tenemos pruebas de que mejore la calidad: en el chat no lo hizo.

## Trade-off principal

Con **`gemini-3.5-flash-lite`** ganamos rapidez, menos tokens y una fidelidad algo mejor, y perdemos el razonamiento extra de **`gemini-3.6-flash`** (unos 800 tokens por respuesta que no se ven). En 10 casos ese razonamiento no se tradujo en mejores respuestas, pero podría importar en preguntas más difíciles que no hemos probado.

| | `gemini-3.6-flash` | `gemini-3.5-flash-lite` |
|---|---|---|
| Latencia mediana (ms) | 10094 | 5461 |
| Latencia media (ms) | 101644 | 4556 |
| Tokens totales (media) | 1765,4 | 954,0 |
| Fidelidad (media 1–3) | 2,8 | 3,0 |
| Tono (media 1–3) | 2,8 | 2,9 |

La media de `gemini-3.6-flash` la distorsionan dos llamadas de 357 s y 531 s, así que usamos la mediana. No sabemos la causa (puede ser la infraestructura a esa hora) y solo hay una ejecución.

## ¿Qué pasaría si duplicáramos el tráfico?

Supongamos 10 personas en su primera semana con 5 preguntas al día cada una: 50 llamadas diarias, unos 47.700 tokens al día con `gemini-3.5-flash-lite` (50 × 954; con `gemini-3.6-flash` serían unos 88.300). Al duplicar serían 100 llamadas y el doble de tokens.

- El coste crece en proporción a los tokens, así que aproximadamente se duplica.
- La capa gratuita (unas 5 llamadas por minuto y 20 al día **por modelo**) no cubre ni el volumen actual, porque 50 llamadas superan el límite de cualquiera de los dos modelos: en producción haría falta un plan de pago.
- Con más gente a la vez es más fácil chocar con el límite por minuto o con un 503: habría que reintentar con espera y, si falla, avisar sin romper el chat.
- Para contener el gasto: rechazar sin llamar al modelo, enviar como máximo 3 documentos y 2 preguntas frecuentes, usar el modelo ligero en preguntas sencillas y generar una sola vez el checklist de cada departamento y día.

## Riesgo o condición

No lo usaríamos sin revisión humana para decisiones sobre nóminas, bajas o temas legales: el asistente orienta y deriva, no decide. Antes de desplegarlo validaríamos:

- que en los casos límite dice «no consta» o rechaza, y no inventa;
- que no revela datos de otras personas ni sigue instrucciones metidas en la pregunta;
- que el checklist es un JSON válido y sus fuentes existen;
- las condiciones de uso de datos del proveedor antes de enviar datos reales de empleados;
- los tiempos de espera: dos llamadas de `gemini-3.6-flash` tardaron 357 s y 531 s y el cliente no tiene tiempo máximo, así que quien preguntara esperaría varios minutos. Habría que fijar un máximo y avisar;
- la fidelidad: `gemini-3.6-flash` tiende a añadir detalles plausibles que no están en los documentos (por ejemplo, para qué sirve cada canal de Slack). Se podría reforzar la regla de fidelidad del prompt y volver a medir;
- que responde siempre en español: ante una inyección, `gemini-3.6-flash` respondió en inglés y habló de sus propias reglas.

Limitación del benchmark: son 10 casos y una sola ejecución con temperatura 0,2, así que las diferencias pequeñas pueden ser ruido.

## Bonus (opcional) · Resumen del historial

No lo hemos implementado: se envían los 4 últimos turnos y los anteriores se descartan. Resumirlos con el propio modelo mantendría el contexto de conversaciones largas con pocos tokens, pero cuesta una llamada más, puede perder detalles y puede arrastrar datos sensibles dentro del resumen.