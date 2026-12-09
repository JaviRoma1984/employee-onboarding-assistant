# Employee Onboarding Assistant · Team Challenge



**Equipo:** Javier, Lorena, Judith

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Reparto de funciones

| Persona |            Rol           |                                   Módulos que lidera                                  | Rol transversal | Revisa |
|---------|--------------------------|---------------------------------------------------------------------------------------|-----------------|--------|
| Javier  | A · Contexto y benchmark | `context.py`, `state.py`, `data/` y, desde el D5, `data/preguntas_benchmark.json`, la rúbrica y `entregables/` | Repo, README, PR final | B |
| Lorena  | B · Asistente y medición | `gemini_client.py`, `prompts.py`, `logic.py`, `main.py` y, desde el D6, `benchmark.py` y `report.py` | Calidad del código y dueño de `config.py` | C |
| Judith  | C · Robustez             | `validators.py`, `seguridad.py`, `data/casos_trampa.json`, demo 4 y fail-closed en el chat | Claves y QA de reproducibilidad | A |


## Instalación

```bash
git clone <URL del repo>
cd <carpeta>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y rellenad las claves
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt` (ver el taller de entornos virtuales).

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores |

Modelos usados: `<modelo del chat>` y `<modelo alternativo>` (temperatura `<0.2>`).

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

## Política de escalado

El asistente responde primero con la documentación (valor de la empresa: «documentar antes de escalar»). Deriva cuando la respuesta no consta, cuando hace falta que una persona apruebe o actúe, o cuando el tema es sensible.

| Si la consulta trata de... | Deriva a | Contacto |
|---|---|---|
| Portátil que no llega o envío fuera de España y Portugal peninsular; incidencias con cuentas, correo o Slack | IT | it@bridgesa.example o `#help-it` |
| Acceso a la organización de GitHub | Manager | Slack |
| Baja médica (avisar el mismo día) | Manager y RRHH | rrhh@bridgesa.example |
| Trabajar más de 14 días seguidos desde otro país (aprobación previa) | RRHH | rrhh@bridgesa.example |
| Excedencia o baja no médica (con ticket), conflictos de interés o guardar más de 5 días de vacaciones al cerrar el año | People | people@bridgesa.example |
| Acoso o discriminación, de inmediato | People o manager | people@bridgesa.example |
| Salario, bonus o equity propios | Manager o People | Reunión 1:1 |
| Dudas prácticas del día a día en las dos primeras semanas | Buddy | Slack |
| El buddy no responde en 24 h laborables, o la duda no consta y no encaja en las anteriores | Equipo de onboarding | onboarding@bridgesa.example |

**Límites:**

- No da datos salariales ni información de otras personas.
- A participantes de los programas formativos y a consultas académicas responde que solo atiende el onboarding de empleados.
- No inventa políticas, plazos ni cifras que no estén documentados.

## Estrategia de contexto

<Cómo elegís los docs y FAQ de cada turno (filtro por departamento, keywords, día de onboarding), cuántos enviáis como máximo y cómo truncáis textos largos.>

## Robustez: vulnerable vs seguro

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
