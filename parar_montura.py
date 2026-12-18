"""
parar_montura.py (14-12-2026): FRENA la montura Celestron Advanced VX por el puerto serie. No la mueve.

  python parar_montura.py                 (puerto automático: igual que PORT = "auto" en Prueba30M)
  python parar_montura.py /dev/ttyUSB0    (o COM3 en Windows)

Para cuando un programa terminó (o se cortó el USB) y la montura quedó moviéndose a la última velocidad P, o con el
tracking del control de mano encendido (p. ej. después de serial_tracking_advancedvx_V2.py).

Qué hace, y nada más:
  1. Abre el puerto (si otro programa lo tiene abierto, avisa; ciérralo primero).
  2. Manda velocidad 0 a los dos ejes (comando P), cancela un GOTO en curso ('M') y apaga el tracking ('T' 0).
  3. Lee los encoders dos veces, separadas 2 s, y dice si la montura se detuvo. Si no, repite (hasta 3 veces).
Si no hay respuesta o sigue moviéndose: CORTA LA ENERGÍA de la montura.
"""
import glob
import os
import sys
import time

import serial

PORT_WINDOWS = "COM3"
AXES = {"RA": 16, "Dec": 17}
CHECK_S = 2.0
MOVING_DEG = 0.004


def resolve_port(arg):
    if arg:
        return arg
    if os.name == "nt":
        return PORT_WINDOWS
    ids = sorted(glob.glob("/dev/serial/by-id/*"))
    pref = [p for p in ids if any(k in p for k in ("Prolific", "PL2303", "USB-Serial"))]
    if pref or ids:
        return (pref or ids)[0]
    tty = sorted(glob.glob("/dev/ttyUSB*"))
    return tty[0] if tty else "/dev/ttyUSB0"


def cmd(s, data, n=None):
    s.reset_input_buffer()
    s.write(data)
    time.sleep(0.1)
    return s.read(n) if n is not None else s.read_until(b"#")


def stop_all(s):
    ok = True
    for ax in AXES.values():
        ok = cmd(s, bytes([ord("P"), 3, ax, 6, 0, 0, 0, 0])).endswith(b"#") and ok
    cmd(s, b"M")                  # cancela un GOTO del control de mano
    cmd(s, b"T" + bytes([0]))     # tracking apagado
    return ok


def encoders(s):
    out = []
    for ax in AXES.values():
        r = cmd(s, bytes([ord("P"), 1, ax, 0x01, 0, 0, 0, 3]), 4)
        if len(r) != 4 or r[3:4] != b"#":
            return None
        out.append(((r[0] << 16) | (r[1] << 8) | r[2]) / float(1 << 24) * 360.0)
    return out


def main():
    port = resolve_port(sys.argv[1] if len(sys.argv) > 1 else None)
    kw = dict(timeout=0.5, write_timeout=0.5)
    if os.name == "posix":
        kw["exclusive"] = True
    try:
        s = serial.Serial(port, 9600, **kw)
    except (serial.SerialException, OSError) as e:
        print(f"✗ No se pudo abrir {port}: {e}\n  Si otro programa lo tiene abierto, ciérralo (Linux: sudo fuser -v "
              f"/dev/ttyUSB0). Si no se puede: CORTA LA ENERGÍA de la montura.")
        return 1
    try:
        if cmd(s, b"Kx") != b"x#":
            print(f"✗ La montura no responde en {port}. CORTA LA ENERGÍA de la montura.")
            return 1
        for k in range(3):
            ok = stop_all(s)
            print(f"Parada enviada en {port} (confirmada por la montura: {'sí' if ok else 'NO'}). Revisando encoders...")
            time.sleep(1.0)
            a = encoders(s)
            time.sleep(CHECK_S)
            b = encoders(s)
            if a is None or b is None:
                print("  ⚠ no se pudieron leer los encoders")
                continue
            d = max(abs((b[i] - a[i] + 180.0) % 360.0 - 180.0) for i in range(2))
            if d <= MOVING_DEG:
                print(f"✓ Montura DETENIDA (los encoders cambiaron {d:.4f}° en {CHECK_S:.0f} s). Tracking apagado.")
                return 0
            print(f"  ⚠ SIGUE MOVIÉNDOSE ({d:.4f}° en {CHECK_S:.0f} s): se intenta de nuevo")
        print("⛔ No se pudo confirmar que la montura esté detenida: CORTA LA ENERGÍA de la montura.")
        return 1
    except Exception as e:                    # puerto caído (en Linux también termios.error)
        print(f"⛔ Se perdió el puerto ({e}): CORTA LA ENERGÍA de la montura.")
        return 1
    finally:
        try:
            s.close()
        except Exception:
            pass


if __name__ == "__main__":
    sys.exit(main())
