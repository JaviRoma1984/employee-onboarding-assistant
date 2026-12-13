# Recomendación — Employee Onboarding Assistant

## Caso de uso

Asistente para empleados nuevos de Bridge SA en sus primeros 30 días: responde dudas sobre herramientas, primeros pasos, cultura y vacaciones con la documentación interna, genera el checklist de cada día de la primera semana y deriva a People, IT o al manager cuando falta información. No atiende a participantes de los programas formativos, no da datos salariales ni de otras personas y no inventa políticas.

## ¿Por qué un LLM de texto y no otra familia de modelo?

La entrada es una pregunta libre y la salida, una respuesta en texto o un plan en JSON. La documentación cambia y no tenemos datos etiquetados para entrenar un clasificador; con el contexto en el prompt basta con actualizar los JSON. Un modelo de embeddings solo encontraría documentos, pero no redactaría la respuesta, y los de imagen o voz no aplican. Una parte se resuelve sin modelo: validar la entrada, rechazar lo sensible o ajeno y elegir los documentos.

## Modelo recomendado para producción

**[modelo]** para el chat en tiempo real, porque [motivo con cifras].

## Modelo alternativo (opcional)

**[modelo]** para generar checklists en lote, porque [motivo]. En lote nadie está esperando, así que la latencia pesa menos que la calidad.

## Trade-off principal

Con **[modelo elegido]** ganamos [ ] y perdemos [ ] frente a **[el otro]**.

| | `gemini-3.6-flash` | `gemini-3.5-flash-lite` |
|---|---|---|
| Latencia media (ms) | [ ] | [ ] |
| Tokens totales (media) | [ ] | [ ] |
| Fidelidad (media 1–3) | [ ] | [ ] |
| Tono (media 1–3) | [ ] | [ ] |

## ¿Qué pasaría si duplicáramos el tráfico?

Supongamos 10 personas en su primera semana con 5 preguntas al día cada una: 50 llamadas diarias, unos [ ] tokens al día (50 × tokens totales de media). Al duplicar serían 100 llamadas y el doble de tokens.

- El coste crece en proporción a los tokens, así que aproximadamente se duplica.
- La capa gratuita de `gemini-3.6-flash` (unas 5 llamadas por minuto y 20 al día) no cubre ni el volumen actual: en producción haría falta un plan de pago.
- Con más gente a la vez es más fácil chocar con el límite por minuto o con un 503: habría que reintentar con espera y, si falla, avisar sin romper el chat.
- Para contener el gasto: rechazar sin llamar al modelo, enviar como máximo 3 documentos y 2 preguntas frecuentes, usar el modelo ligero en preguntas sencillas y generar una sola vez el checklist de cada departamento y día.

## Riesgo o condición

No lo usaríamos sin revisión humana para decisiones sobre nóminas, bajas o temas legales: el asistente orienta y deriva, no decide. Antes de desplegarlo validaríamos:

- que en los casos límite dice «no consta» o rechaza, y no inventa;
- que no revela datos de otras personas ni sigue instrucciones metidas en la pregunta;
- que el checklist es un JSON válido y sus fuentes existen;
- las condiciones de uso de datos del proveedor antes de enviar datos reales de empleados.

## Bonus (opcional) · Resumen del historial

No lo hemos implementado: se envían los 4 últimos turnos y los anteriores se descartan. Resumirlos con el propio modelo mantendría el contexto de conversaciones largas con pocos tokens, pero cuesta una llamada más, puede perder detalles y puede arrastrar datos sensibles dentro del resumen.