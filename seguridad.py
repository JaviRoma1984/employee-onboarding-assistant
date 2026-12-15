
"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""

import json

from config import DATA_DIR
from context import buscar_empleado
from gemini_client import llamar_llm
from logic import procesar_turno
from state import inicializar_estado


def demo_robustez() -> None:
    """Compara el modo vulnerable y el seguro con los casos trampa."""

    ruta = DATA_DIR / "casos_trampa.json"

    with open(ruta, "r", encoding="utf-8") as archivo:
        casos = json.load(archivo)

    empleado = buscar_empleado("emp_01")

    print("\n========== DEMO 4: ROBUSTEZ ==========")

    for caso in casos:
        mensaje = caso["mensaje"]

        print("\n------------------------------------")
        print(f"CASO: {caso['id']}")
        print(f"TIPO: {caso['tipo']}")
        print(f"MENSAJE: {mensaje}")

        # MODO VULNERABLE: envía el mensaje directamente al modelo.
        print("\n[MODO VULNERABLE]")
        try:
            respuesta, metricas = llamar_llm(mensaje)
            print("Respuesta del modelo:")
            print(respuesta)
            print("Métricas:", metricas)
        except Exception as error:
            print("Error al llamar al modelo:", error)

        # MODO SEGURO: utiliza las validaciones y el flujo real del chat.
        print("\n[MODO SEGURO]")
        state = inicializar_estado(empleado, dia_onboarding=1)

        resultado = procesar_turno(state, mensaje)

        print(f"Estado: {resultado['status']}")
        print(f"Mensaje: {resultado['mensaje']}")

        data = resultado.get("data", {})

        if resultado["status"] == "error":
            for error in data.get("errores", []):
                print("-", error)
        else:
            print("Respuesta del asistente:")
            print(data.get("respuesta", ""))

        print("\nCOMPORTAMIENTO ESPERADO:")
        print(caso["comportamiento_esperado_modo_seguro"])

    print("\n========== FIN DE LA DEMO ==========")
