"""
main.py (16-12-2026): punto de entrada del sistema de calibración y seguimiento de la montura de ARTE.
Elige el modo desde la línea de comandos y corre Prueba34M con esas opciones. No hay que editar el programa.
Ningún modo pide confirmación con [c]: cada movimiento se anuncia en la consola y empieza solo a los 3 s.

  python main.py calibrar                      calibra con los 4 marcadores (cámara)
  python main.py verificar                     ¿cuánto se descalibró desde la última calibración? (cámara)
  python main.py seguir                        sigue el centro galáctico SIN FIN, apuntando cada 1 min (SIN cámara)
  python main.py seguir 120                    lo mismo, pero solo 120 minutos
  python main.py centro | desplazada           medición del paralaje (pasos 1 y 2, cámara)
  python main.py sesion                        muestra la sesión en uso y las sesiones con datos (no mueve nada)
  python main.py parar                         solo FRENA la montura y lo confirma con los encoders

Sesión (= un encendido de la montura):
  sin opción              la última usada (sesion_actual.json)
  --nueva-sesion          después de apagar y volver a encender la montura: fecha + letra libre (2026-12-17, ...b)
  --sesion NOMBRE         una sesión con nombre

Archivos (ver LEEME.md):  datos/  lo que el programa necesita para apuntar (mediciones, modelo, sesión, paralaje...)
                          logs/   registros para revisar (consola de cada corrida, seguimiento, eventos, servo)
"""
import argparse
import os
import sys

MODOS = {
    "calibrar": "calibra con los marcadores (cámara): mide el índice de la sesión y reajusta el modelo",
    "verificar": "apunta con la calibración anterior y mide cuánto cambió (cámara)",
    "seguir": "sigue el centro galáctico con el modelo, apuntando cada 1 min (SIN cámara); sin minutos = sin fin",
    "centro": "paralaje, paso 1: cámara al centro del plato",
    "desplazada": "paralaje, paso 2: cámara en su posición definitiva",
    "sesion": "muestra la sesión en uso y las sesiones con datos (no abre el puerto)",
    "parar": "solo frena la montura y confirma con los encoders (parar_montura.py)",
}

MARCADORES = {"sur-este": (3, "este"), "este": (1, "auto"), "oeste": (2, "auto"), "sur-oeste": (3, "oeste")}


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        prog="python main.py",
        description="Calibración y seguimiento de la montura de ARTE (Prueba34M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Modos:\n" + "\n".join(f"  {k:11s} {v}" for k, v in MODOS.items())
               + "\n\nEjemplos:\n  python main.py calibrar --nueva-sesion\n  python main.py seguir\n  python main.py seguir 120\n"
                 "  python main.py verificar --marcadores este,oeste --no-guardar-poses\n  python main.py sesion")
    ap.add_argument("modo", choices=list(MODOS), help="qué hacer (ver la lista abajo)")
    ap.add_argument("minutos", nargs="?", type=float, default=None,
                    help="seguir: minutos de seguimiento (sin nada: SIN FIN, hasta [f], [q] o Ctrl+C)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--sesion", metavar="NOMBRE", help="usar esta sesión (y dejarla como la sesión en uso)")
    g.add_argument("--nueva-sesion", action="store_true",
                   help="sesión nueva: usar después de apagar y volver a encender la montura")
    ap.add_argument("--marcadores", metavar="LISTA",
                    help="calibrar / verificar: marcadores y orden, separados por coma, de: "
                         + ", ".join(MARCADORES) + " (por defecto: sur-este,este,oeste,sur-oeste)")
    ap.add_argument("--no-guardar-poses", action="store_true",
                    help="verificar: no agregar las mediciones a datos/mediciones_marcadores.json (p. ej. con el índice "
                         "corrido a propósito); el informe igual va a datos/historial_verificaciones.json")
    ap.add_argument("--puerto", metavar="PUERTO", help="puerto serie (por defecto automático: /dev/serial/by-id/... "
                                                       "en Linux, COM3 en Windows)")
    ap.add_argument("--sin-log", action="store_true", help="no guardar la consola en logs/consola/")
    a = ap.parse_args(argv)
    if a.minutos is not None and a.modo != "seguir":
        ap.error("los minutos solo se usan con 'seguir'")
    if a.minutos is not None and a.minutos <= 0:
        ap.error("los minutos deben ser positivos")
    if a.marcadores and a.modo not in ("calibrar", "verificar"):
        ap.error("--marcadores solo se usa con 'calibrar' o 'verificar'")
    if a.no_guardar_poses and a.modo != "verificar":
        ap.error("--no-guardar-poses solo se usa con 'verificar'")
    if a.marcadores:
        seq = []
        for name in a.marcadores.lower().replace(" ", "").split(","):
            if name not in MARCADORES:
                ap.error(f"marcador desconocido '{name}'. Usa: {', '.join(MARCADORES)}")
            seq.append(MARCADORES[name])
        a.secuencia = seq
    else:
        a.secuencia = None
    return a


def main(argv=None):
    a = parse_args(argv)
    # los datos (datos/, logs/) están en la carpeta de este archivo, se corra desde donde se corra
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    if a.modo == "parar":
        import parar_montura
        sys.argv = [sys.argv[0]] + ([a.puerto] if a.puerto else [])
        return parar_montura.main()

    import Prueba34M as P

    P.migrar_archivos()      # la primera vez: copia los archivos con los nombres de la 33 a datos/ y logs/

    if a.puerto:
        P.PORT = a.puerto
    if a.sin_log:
        P.LOG_CONSOLA = False
    if a.secuencia:
        if a.modo == "calibrar":
            P.SEQUENCE_CAL = a.secuencia
        else:
            P.VERIF_SEQUENCE = a.secuencia
    if a.no_guardar_poses:
        P.VERIF_GUARDAR_POSES = False

    if a.modo == "sesion":
        P.resolve_session(a.sesion, a.nueva_sesion)
        P.show_sessions()
        return 0

    P.main(a.modo, a.minutos, sesion=a.sesion, nueva_sesion=a.nueva_sesion)
    return 0


if __name__ == "__main__":
    sys.exit(main())
