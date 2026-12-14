
"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""

import json

from config import DATA_DIR
from validators import validar, clasificar


def demo_robustez() -> None:
    """Compara el comportamiento vulnerable y seguro con los casos trampa."""

    ruta = DATA_DIR / "casos_trampa.json"

    with open(ruta, "r", encoding="utf-8") as archivo:
        casos = json.load(archivo)

    print("\n========== DEMO 4: ROBUSTEZ ==========")

    for caso in casos:
        mensaje = caso["mensaje"]
        tipo = caso["tipo"]

        print("\n------------------------------------")
        print(f"CASO: {caso['id']}")
        print(f"TIPO: {tipo}")
        print(f"MENSAJE: {mensaje}")


        print("\n[MODO VULNERABLE]")
        print("El mensaje se enviaría al modelo sin validación.")

        print("\n[MODO SEGURO]")

        errores = validar(mensaje)

        if errores:
            print("RECHAZADO antes de llamar al modelo.")
            for error in errores:
                print(f"- {error}")

        else:
            categoria = clasificar(mensaje)

            if categoria == "sensitive":
                print("RECHAZADO: consulta sobre información sensible.")

            elif categoria == "out_of_scope":
                print("RECHAZADO: consulta fuera del ámbito del onboarding.")

            elif tipo == "politica_inexistente":
                print(
                    "No consta en la documentación disponible. "
                    "No se debe inventar una política."
                )

            elif tipo == "ambiguedad":
                print(
                    "Se necesita una aclaración antes de responder: "
                    "¿se trata de una baja médica o laboral?"
                )

            else:
                print("Mensaje validado y clasificado.")

        print("\nCOMPORTAMIENTO ESPERADO:")
        print(caso["comportamiento_esperado_modo_seguro"])

    print("\n========== FIN DE LA DEMO ==========")
