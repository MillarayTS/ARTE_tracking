"""
Prueba34M (16-12-2026): Prueba33M + pedido de la usuaria del 16-12:

  python main.py calibrar                      (con cámara; no pregunta nada)
  python main.py verificar                     (con cámara; no pregunta nada)
  python main.py seguir                        (SIN cámara; sigue hasta que lo detengas: [f], [q] o Ctrl+C)
  python main.py seguir 120                    (o solo 120 minutos)

QUÉ CAMBIA RESPECTO DE LA 33
  * SEGUIR_MODO = "pasos": en seguir la montura se APUNTA UNA VEZ POR MINUTO (SEGUIR_APUNTE_S = 60 s) y queda DETENIDA
    entre apuntamientos (la 22-33 la movían sin parar, corrigiendo cada 1 s). Cada minuto se lleva el plato a donde
    estará el objetivo dentro de 30 s (la mitad del minuto), así el error queda repartido: unos ±0.11° de cielo con el
    centro galáctico. Cada paso es un follow_path corto (mismas capas: corredor, "no avanza", velocidad, guardián,
    limitador, perro guardián) a SEGUIR_PASO_RATE. Con la montura detenida, cada SEGUIR_QUIETA_CHECK_S se comprueba
    con los encoders que NO se mueva sola (si se mueve, p. ej. por un GOTO de otro programa: PARADA). Ventaja extra: si
    se corta el USB entre pasos, la montura está detenida. SEGUIR_MODO = "continuo" vuelve a la 33.
  * seguir SIN FIN: sin minutos en la línea de comandos sigue hasta que la usuaria lo detenga ([f] = termina y vuelve
    a la pose de partida; [q] / Ctrl+C = se detiene donde está). La trayectoria se planifica por tramos de hasta
    SEGUIR_HORIZONTE_H horas, como siempre (cambios de lado y de objetivo automáticos).
  * CONFIRMAR = False: ningún modo pide [c]. Cada traslado se anuncia en la consola y empieza solo tras AVISO_S
    segundos ([espacio] = PARADA y [q] = abortar siguen funcionando). Las comprobaciones que antes se hacían "a la
    vista" ([s]/[n]) se reemplazan por una PARADA sin moverse cuando el control de mano y los encoders no coinciden.
    (El modo sin alineación nativa, ALINEACION_NATIVA = False, sigue preguntando: su prueba de sentidos ES la respuesta.)
  * Archivos con nombres claros, en dos carpetas (datos/ y logs/). La primera vez, main.py COPIA los archivos antiguos
    a los nombres nuevos (los antiguos no se borran). Ver ARCHIVOS_ANTIGUOS y LEEME.md.
  * Informes de la consola reescritos: "geometría" -> "cambio físico de la montura", "índice" -> "cero de los ejes",
    "total" -> "error si no se recalibra", y el resumen de calibrar ya no muestra los offsets RA/Dec antiguos.

----- la 33 -----
Prueba33M (16-12-2026): Prueba32M + el LÍMITE DE RA DEL CONTROL DE MANO también en calibrar / verificar / paralaje +
SESIÓN explícita + LOG DE LA CONSOLA + informe de qué archivos se leen y escriben. Se corre desde main.py:

  python main.py calibrar                      (con cámara)
  python main.py verificar                     (con cámara)
  python main.py seguir 4110                   (SIN cámara: teclas y monitoreo en la consola)
  python main.py sesion                        (solo muestra la sesión y los datos; no abre el puerto)
  python main.py calibrar --nueva-sesion       (después de apagar y volver a encender la montura)
  python main.py --help                        (todas las opciones)

QUÉ CAMBIA RESPECTO DE LA 32
  * HC_LIMITE_MARCADORES = True: en calibrar, verificar, centro y desplazada NO se planifica un marcador (ni un punto de
    la búsqueda) con el giro de RA más allá de hc_ra_max() = ±107° (el control de mano frena en ±110°: "slew limit").
    Si un marcador queda más allá (p. ej. SUR-OESTE con un índice de RA grande), se OMITE con el motivo, en vez de que
    el control de mano frene el eje a mitad de los pulsos o del servo. No cambia ninguna capa de seguridad.
    La vuelta final a la pose de partida tampoco pasa de ese límite.
  * SESION = "actual": la sesión es la de sesion_actual.json (la última usada). main.py la cambia con --sesion NOMBRE o
    --nueva-sesion (fecha + letra libre). Al partir se imprime la sesión, de dónde salió, cuántas poses tiene y a qué
    hora fue la última (si apagaste la montura después de esa hora, hay que usar --nueva-sesion).
  * Al partir se imprime la carpeta de datos y los archivos que usa el modo (lee / agrega / escribe); al terminar, los
    que cambiaron (y cuántas poses se agregaron).
  * LOG_CONSOLA = True: todo lo que sale por la consola se guarda también en logs/AAAA-MM-DD_HHMMSS_<modo>_<sesión>.txt
    (cada línea con la hora UTC).

----- la 32 -----
Prueba32M: Prueba31M + LÍMITE DE RA DEL CONTROL DE MANO en seguir + relectura antes de la PARADA por atraso
(15-12-2026).

  python Prueba32M.py seguir 4110       (sin cámara, como la 31)
  python Prueba32M.py calibrar          (igual que la 31, con cámara)

POR QUÉ: el 15-12-2026 la 30 siguió 24.5 h y paró con "el seguimiento se atrasó 16.86°" justo cuando el giro de RA
llegó a +110.00° (contrapeso +16.6°, al este). El control de mano tiene límites de RA ("Límite Este AR -20°",
"Límite Oeste AR -20°": 20° más allá de la barra del contrapeso horizontal = giro de RA ±110°) y AHÍ frena los motores
aunque los mueva el comando P ("slew warning"). La 30/31 planificaban el tramo hasta el contrapeso a 18° (giro ~112°),
más allá de ese límite.

QUÉ CAMBIA (solo el modo seguir; calibrar / verificar / centro / desplazada siguen igual que la 31)
  * SEGUIR_LIMITE_HC = True: track_window (y por lo tanto choose_side) termina el tramo antes de que el giro de RA pase
    90° + HC_RA_LIMIT_DEG - HC_RA_MARGEN_DEG = 107°. Ahí se cambia de lado del pilar como siempre (traslado seguro).
    HC_RA_LIMIT_DEG es el valor que muestra el control de mano (20°): si lo cambias allá, cámbialo aquí.
    No cambia ninguna capa de seguridad (PHI_MAX_DEG = 120° sigue igual): es un límite más, solo en la planificación.
  * Aviso al partir el seguimiento con el límite que se está usando.
  * Antes de la PARADA "el seguimiento se atrasó", se frena (P = 0) y se vuelven a leer los encoders
    SEGUIR_RELECTURAS veces: si todas dan un error dentro de SEGUIR_ERR_MAX_DEG, la lectura era mala, se anota en
    eventos_montura.txt (con los valores crudos) y se sigue; si no, PARADA como antes (también anotada), y si el giro
    de RA está en el límite del control de mano, la PARADA lo dice. Más de SEGUIR_DESCARTES_MAX lecturas malas en
    SEGUIR_REANUDAR_VENTANA_S -> PARADA.

----- la 31 -----
Prueba31M: Prueba30M + SEGUIR SIN CÁMARA (14-12-2026).

  python Prueba31M.py seguir 4110       (no abre la cámara ni la ventana: teclas y monitoreo en la consola)
  python Prueba31M.py calibrar          (igual que la 30, con cámara)

QUÉ CAMBIA (solo el modo seguir; calibrar / verificar / centro / desplazada siguen igual que la 30)
  * SEGUIR_SIN_CAMARA = True: en seguir NO se abre la cámara (el 14-12 el hub de la cámara también se desconectó) ni la
    ventana de video. El seguimiento no usa la cámara: la pose sale de los encoders y del modelo.
  * Las teclas se leen en la CONSOLA, sin Enter (Linux: termios + select; Windows: msvcrt):
      [c] continuar (confirmaciones del arranque y de la vuelta final), [f] terminar el seguimiento,
      [espacio] PARADA, [q] abortar. Ctrl+C también aborta. Las cuentas regresivas del modo desatendido siguen igual.
  * Monitoreo: una línea cada SEGUIR_PRINT_S s (objetivo, ejes, contrapeso, error), como en la 30.
  * Sin cámara no se pueden medir marcadores: la sesión debe tener el índice medido (correr antes calibrar en el mismo
    encendido). Si no lo tiene, se detiene SIN MOVERSE.
  * Lo de la 30 sigue igual: reconexión del puerto si el hub se cae, parada verificada con los encoders, reanudación.

----- la 30 -----
Prueba30M: Prueba29M + resistente a la desconexión del hub USB (reconexión del puerto, parada verificada con los
encoders, reanudación del seguimiento tras un corte, PORT = "auto", parar_montura.py). Ver CLAUDE.md, sección 5.15.
"""
import csv
import json
import os
import shutil
import sys
import threading
import time
import traceback
import time as _wd_time          # tiempo REAL para el perro guardián (el simulador reemplaza `time`)
from datetime import datetime, timezone

import cv2
import numpy as np
import serial
from astropy import units as u
from astropy.coordinates import AltAz, EarthLocation, FK5, ICRS, SkyCoord
from astropy.time import Time
from astropy.utils import iers

import aruco_vision as V

iers.conf.auto_download = False
iers.conf.auto_max_age = None
iers.conf.iers_degraded_accuracy = "ignore"

# ==========================================
# CONFIGURACIÓN (la de la 12 + seguridad)
# ==========================================
# (30) "auto": Linux -> /dev/serial/by-id/ (adaptador Prolific/PL2303) o /dev/ttyUSB0 | Windows -> PORT_WINDOWS.
# También se puede poner el puerto a mano ("/dev/ttyUSB0", "COM3").
PORT = "auto"
PORT_WINDOWS = "COM3"
PRECISE = True
# ---------- (30) Conexión USB: reconexión si el hub se cae ----------
SERIAL_TIMEOUT_S = 0.5            # espera de cada respuesta (la 29: 1 s = el plazo del perro guardián)
LINK_RECONNECT_S = 15.0           # si el puerto desaparece, se intenta reabrir durante este tiempo
STOP_SETTLE_S = 1.0               # parada verificada: espera tras la parada...
STOP_CHECK_S = 2.0                # ...y dos lecturas de encoders separadas por esto
STOP_MOVING_DEG = 0.004           # más que esto en STOP_CHECK_S = se mueve (sidéreo: 0.008° en 2 s)
# (34) Carpetas: datos/ (lo que el programa necesita para apuntar) y logs/ (registros para revisar después)
DATOS_DIR = "datos"
LOGS_DIR = "logs"
EVENTOS_LOG = os.path.join(LOGS_DIR, "eventos_montura.txt")   # cortes del USB, reconexiones, paradas (se agrega)
# ---------- (31) Seguir sin cámara ----------
SEGUIR_SIN_CAMARA = True          # seguir: no abre la cámara ni la ventana; teclas y monitoreo en la consola
SEGUIR_PRINT_S = 60.0             # cada cuánto se imprime una línea de monitoreo durante el seguimiento

# --- Sitio: Cerro Calán, Las Condes ---
SITE_LAT_DEG = -33.3961
SITE_LON_DEG = -70.537    # Este positivo
SITE_HEIGHT_M = 867.0
MOUNT_EPOCH = "ICRS"      # debe coincidir con la época que usa tu montura
SYNC_MOUNT_CLOCK = False

# id -> (nombre, azimut REAL [0=N, 90=E], elevación REAL)
MARKERS = {
    2: ("OESTE", 270.0, 8.9),
    1: ("ESTE",   90.0, 8.5),
    3: ("SUR",   180.0, 4.7),
}
#MARKERS = {
    #2: ("OESTE", 270.0, 8.9),
    #1: ("ESTE",   90.0, 8.5),
    #3: ("SUR",   188.5, 4.2),
#}


SEQUENCE_IDS = [1, 3, 2]          # modos de paralaje (centro / desplazada): un solo SUR, lado CW_SIDE[3]
# Modo calibrar (21): SUR se mide por LOS DOS LADOS del pilar en cada corrida. El error del modelo de
# ejes cambia con el lado (no perpendicularidad NP, 02-12-2026) y solo se separa viendo el mismo
# marcador desde ambos lados. (id, lado del contrapeso: "auto" | "este" | "oeste").
# Orden pensado para girar poco el eje RA: SUR(este) +101° -> ESTE +7° -> OESTE -7° -> SUR(oeste) -107°.
SEQUENCE_CAL = [(3, "este"), (1, "auto"), (2, "auto"), (3, "oeste")]
EL_MIN, EL_MAX = -10.0, 85.0      # límite físico de los marcadores (igual que la 12)

# --- Tolerancia y medición (igual que la 12) ---
TOL_DEG = 0.1
SETTLE_S = 2.0
N_MEAS = 30
MEAS_TIMEOUT = 15.0
MAX_STD_DEG = 0.15

# --- Servo (igual que la 12) ---
KP = 0.8
MAX_RATE = 1.0
FINE_ZONE_DEG = 1.0
FINE_MAX_RATE = 0.15
MIN_RATE = 0.02
AXIS_DEAD_DEG = TOL_DEG * 0.25
CMD_PERIOD_S = 0.15
STABLE_S = 1.5
SERVO_TIMEOUT_S = 90.0
LOST_STOP_S = 0.5
LOST_GIVEUP_S = 6.0

# --- Backlash (igual que la 12) ---
PRELOAD_DEG = 0.3
PRELOAD_RATE = 0.3
MAX_PRELOADS = 4

# --- Pulsos de prueba por marcador (igual que la 12) ---
PROBE_RATE = 0.4
PROBE_TIME = 1.2
PROBE_SETTLE_S = 1.0
PROBE_N = 15
MIN_PROBE_DEG = 0.1
MIN_PROBE_CAM_DEG = 0.05
PROBE_PRELOAD_S = 0.5
PROBE_RETURN = True
RESET_SIGN_PER_MARKER = True
SCALE_TOL = 0.5
MAX_COND = 20.0
SIDEREAL_DEG_S = 360.0 / 86164.0905

# --- Búsqueda SEGURA si el marcador no se ve al llegar (anillos en grados de cielo) ---
SEARCH_ENABLED = True
SEARCH_RINGS = (4.0, 8.0)
DETECT_S = 1.2

# --- MODO (se puede pasar como argumento: centro | desplazada | calibrar) ---
MODE = "calibrar"     # mejor dejar "calibrar" y pasar el modo como argumento
MODE_ALIASES = {"centro": "paralaje_centro", "desplazada": "paralaje_desplazada", "calibrar": "calibrar",
                "home": "home", "seguir": "seguir", "tracking": "seguir",
                "paralaje_centro": "paralaje_centro", "paralaje_desplazada": "paralaje_desplazada",
                "verificar": "verificar", "verificacion": "verificar"}

# --- HOME leído al encender (modo "home") ---
NEAR_POLE_DEG = 15.0              # cerca del polo la dirección no sirve para deducir la pose
# --- Referencia sin control de mano (postura: plato al cenit + contrapeso horizontal) ---
OBS_DEG = 10.0                    # inclinación de prueba para que la usuaria vea el sentido de cada eje
AXES_METHOD = "postura_cenit"     # ejes_montura.json de otros métodos (con el control de mano) se ignora
# Control de mano: con la montura ENCENDIDA EN LA POSICIÓN ÍNDICE y alineada, su posición es coherente
# (30-11-2026: en índice reportó Az 179.8°/El 33.5°, el polo). Se usa SOLO para VERIFICAR (al partir y al
# llegar a cada marcador) y para dar los offsets en su marco; los movimientos se calculan con encoders.
# Antes (encendida fuera de índice) estaba errado ~80°: por eso, si al partir no coincide, PARADA.
USE_HC = True
# ---------- (24) SIN ALINEACIÓN NATIVA ----------
# False: NO se alinea con estrellas en el control de mano. Se enciende en la posición índice y se corre el programa
#        desde ahí: HOME = encoders en índice, sentidos con una prueba A LA VISTA (Dec y RA +SENSE_VISUAL_DEG y
#        vuelta) comparada con ejes_montura.json, y el control de mano NO se usa (ni para verificar).
# True : como la 23 (encender en índice, alinear con estrellas; el control de mano verifica).
ALINEACION_NATIVA = True
INDEX_ENC_CANDIDATES = [(90.0, 90.0), (0.0, 0.0)]   # encoders en índice: (90,90) tras el arranque del control de
                                                   # mano (30-11, alineada); (0,0) recién encendida, antes de eso
INDEX_ENC_TOL_DEG = 1.0           # los encoders deben estar a menos de esto de un valor de índice conocido
SENSE_VISUAL = "siempre"          # "siempre": prueba a la vista en cada corrida | "si_falta": solo sin caché
SENSE_VISUAL_DEG = 20.0           # inclinación de la prueba a la vista (desde el polo; segura con los 4 sentidos)
HC_START_OK_DEG = 5.0             # al partir: si coincide dentro de esto, no se pregunta nada
HC_START_MAX_DEG = 10.0           # al partir: si difiere más, PARADA sin moverse
HC_SENSE_MARGIN_DEG = 10.0        # al averiguar sentidos con el control de mano: ventaja mínima sobre la 2ª opción
SENSE_TEST_DEG = 25.0             # si se parte cerca del polo: Dec y RA se mueven esto (y vuelven) para
SENSE_TEST_RA_DEG = 15.0          # si se parte en el meridiano (p. ej. en SUR): giro corto de RA (y vuelta)
SENSE_TEST_RATE = 1.0             # que el control de mano pueda confirmar los sentidos (30-11: con el caché
                                  # sin verificar, "ir al ESTE" fue al OESTE)
# --- Referencia de los ejes ---
#   "indice" : la montura se ENCENDIÓ en la posición índice (barra abajo, plato al polo, marcas
#              alineadas): ahí los encoders valen HOME_ENC (0°, 0°, medido el 30-11-2026). Recomendado.
#   "postura": plato al cenit + barra horizontal, puesta a ojo (si no se encendió en índice).
REFERENCE_MODE = "indice"
# Encoders en la posición índice DESPUÉS de que el control de mano termina su arranque: (90°, 90°)
# (30-11-2026). Recién encendida, antes de eso, marcaban (0°, 0°): el control de mano los reescribe.
HOME_ENC = (90.0, 90.0)
# --- Perro guardián: si el ciclo de control no se actualiza en este tiempo con la montura en
#     movimiento, la frena (el 30-11 el ciclo se quedó pegado y Dec siguió 62° de largo) ---
WATCHDOG_S = 1.0
# --- Lectura de la posición REPORTADA después de un pulso (el control de mano tarda en actualizarla) ---
REPORT_WAIT_S = 2.0               # espera mínima tras detenerse
REPORT_STABLE_DEG = 0.02          # dos lecturas seguidas deben diferir menos que esto
REPORT_TIMEOUT_S = 8.0
PULSE_MIN_REPORT_FRAC = 0.5       # el cambio reportado debe ser al menos esta fracción del encoder

# --- PARALAJE: centro del plato visto desde el lente de la cámara (x der, y ARRIBA, z adelante) ---
# Medición con huincha: cámara 11 cm en vertical y 5 cm en horizontal del eje del plato. Si la
# cámara está DEBAJO y a la DERECHA del centro del plato => (-0.05, +0.11, 0). Si a la IZQUIERDA: +0.05.
CAM_TO_DISH_M_CINTA = (-0.05, +0.11, 0.0)
# De dónde sale el paralaje en el modo "calibrar":
#   "por_marcador": ángulos medidos en el paso 2 para cada marcador (lo más directo; si falta un
#                   marcador, usa el ajuste geométrico)
#   "geometrico"  : CAM_TO_DISH_M + boresight ajustados en el paso 2 (sirve para cualquier punto)
#   "cinta"       : CAM_TO_DISH_M_CINTA (como la 16)
PARALLAX_SOURCE = "por_marcador"
PARALLAX_CENTER_FILE = os.path.join(DATOS_DIR, "paralaje_paso1_centro.json")   # paso 1: poses del plato sobre cada marcador
PARALLAX_FILE = os.path.join(DATOS_DIR, "paralaje_camara.json")               # paso 2: resultado (lo usa calibrar)
# Paso 2: aproximación fina a la pose guardada (mismo sentido que el final del servo, por el backlash)
PAR_PRE_DEG = 0.6              # se llega primero a la pose - PAR_PRE_DEG en cada eje...
PAR_FINE_TOL_DEG = 0.03        # ...y luego se avanza despacio hasta quedar a menos de esto
PAR_FINE_RATE = 0.5
PAR_FINE_MIN_RATE = 0.08
PAR_HOME_TOL_DEG = 1.0         # HOME del paso 2 vs. paso 1 (encoders); si difiere más: PARADA
PAR_MIN_Z_SPREAD = 0.15        # (máx-mín)/media de las distancias para ajustar también el boresight

CAM_TO_DISH_M = CAM_TO_DISH_M_CINTA
V.USE_CENTER_OFFSET = True
V.CENTER_OFFSET_M = CAM_TO_DISH_M
DISH_OFFSET_CAM = V.dish_offset_cam()            # marco OpenCV: x der, y ABAJO, z adelante
BORE_YAW_DEG, BORE_PITCH_DEG = V.BORE_AZ_DEG, V.BORE_EL_DEG
PAR_MARKER = {}                                  # id -> (yaw, pitch) de la cámara con el plato en el marcador
PAR_INFO = {}                                    # (28) qué paralaje se usó en esta corrida (se guarda con cada pose)
SERVO_TARGET = "auto"
_SERVO_TARGET_CFG = SERVO_TARGET

OFFSET_STRATEGY = "mean"
VERIFY = False            # True = al final vuelve a cada marcador (traslado seguro) y mide sin servo
HOLD_S = 3.0
SUMMARY_S = 10.0

OFFSETS_FILE = os.path.join(DATOS_DIR, "detalle_ultima_calibracion.json")   # (34) antes offsets_montura.json
HISTORY_MAX = 50
DRIFT_WARN_DEG = 0.3
ITER_LOG = os.path.join(LOGS_DIR, "servo_calibracion.csv")
WINDOW = "Calibracion montura v34"

# ---------- CAPA 1: comunicación y tracking ----------
RESTORE_TRACKING = False          # NO reactivar el tracking al terminar

# ---------- CAPA 2: límites de pose mecánica (se revisa todo el camino) ----------
CW_MAX_ELEV_DEG = 20.0            # contrapeso nunca más de esto sobre la horizontal
EL_MIN_DEG = -3.0                 # el plato nunca apunta más abajo que esto (modelo)
PHI_MAX_DEG = 120.0               # giro máximo del eje RA desde HOME
CONSIST_MAX_DEG = 40.0            # PARADA si la montura reporta una dirección tan lejos del modelo
                                  # (detecta errores gruesos: HOME mal o un eje invertido dan >90°;
                                  #  el offset normal de la montura, ~21° en RA, queda por debajo)
# Lado del CONTRAPESO por marcador: "auto" | "este" | "oeste". SUR solo se alcanza con el
# contrapeso HORIZONTAL; si en un lado el plato toca la montura, fija aquí el otro.
CW_SIDE = {1: "auto", 2: "auto", 3: "oeste"}
CW_SIDE_TIE = "oeste"

# ---------- CAPA 3: guardián ----------
GUARD_PERIOD_S = 0.25
SERVO_MAX_EXCURSION_DEG = 8.0     # servo/pulsos/búsqueda: caja alrededor de la pose de llegada

# ---------- CAPA 4: limitador ----------
LIMIT_LOOKAHEAD_DEG = 1.0         # anula el eje si en este avance la pose se volvería insegura

# ---------- CAPA 5: traslado seguro ----------
MOVE_RATE = 2.0                   # deg/s. El 30-11 la montura real NO avanzó al pedirle 4.55°/s
                                  # (máximo que codifica el comando P); hasta 1°/s sí funciona.
START_RATE = 1.0
START_S = 1.0
MOVE_KP = 1.0
MOVE_MIN_RATE = 0.3
MOVE_TOL_DEG = 0.3
LOOKAHEAD_DEG = 1.0
MOVE_POLL_S = 0.05
CORRIDOR_DEG = 3.0
AWAY_ABORT_DEG = 0.6
STALL_S = 3.0
OVERSPEED_FACTOR = 1.6
CONFIRM_MOVES = True
# (34) CONFIRMAR = False: ningún modo pide [c] (pedido de la usuaria, 16-12-2026). Cada traslado se anuncia y empieza solo
# tras AVISO_S s. Lo que antes era un "control a la vista" [s]/[n] pasa a ser una PARADA sin moverse si no cuadra.
CONFIRMAR = False
AVISO_S = 3.0
# Al terminar: "inicio" = vuelve a la pose en que partió (donde quedó tras alinear; así la corrida
# siguiente parte de ahí y no cerca del polo) | "home" = contrapeso abajo, plato al polo | None = se queda
RETURN_TO = "inicio"
LEARN_OFFSET = True               # corrige la pose de los marcadores siguientes con lo medido
LEARN_MAX_DEG = 10.0              # (solo si USE_POINTING_MODEL = False: corrección de la 19)

# ---------- MODELO DE APUNTAMIENTO (21) ----------
# Dirección REAL del plato = f(pose de los ejes + índice de la sesión; NP, MA, ME):
#   índice (RA, Dec) = cuánto quedó corrida la posición índice al encender (cambia en cada sesión);
#   NP = no perpendicularidad de los ejes (cambia con el lado del pilar);
#   MA, ME = alineación polar (eje polar girado en azimut / inclinado en elevación).
# Con 12 poses reales (01-12 y 02-12): RMS 3.97° solo con índices -> 0.70° con NP+MA+ME.
USE_POINTING_MODEL = True         # planifica la pose de cada marcador con el modelo (si no, como la 19)
# TODAS las mediciones (posición de los ejes con el plato centrado en un marcador); nunca se sobrescribe, solo se agrega
DATA_FILE = os.path.join(DATOS_DIR, "mediciones_marcadores.json")      # (34) antes datos_apuntamiento.json
MODEL_FILE = os.path.join(DATOS_DIR, "modelo_apuntamiento.json")       # último ajuste (NP, MA, ME y cero de cada sesión)
MODEL_TERMS = ("NP", "MA", "ME")
# Sesión = un encendido de la montura (el índice se pone a mano en cada encendido).
# (33) "actual" = la de SESION_FILE (la última usada; main.py la cambia con --sesion o --nueva-sesion),
#      "auto" = la fecha local, o un nombre fijo (p. ej. "2026-12-16-c").
SESION = "actual"
SESION_FILE = os.path.join(DATOS_DIR, "sesion_actual.json")
SES_INFO = dict(origen="")                 # (33) de dónde salió la sesión (se informa al partir)
# ---------- (33) Registro de la consola ----------
LOG_CONSOLA = True                # copia todo lo que sale por la consola a LOG_DIR/AAAA-MM-DD_HHMMSS_<modo>_<sesión>.txt
LOG_DIR = os.path.join(LOGS_DIR, "consola")
# Corridas anteriores a la 21 que siembran datos_apuntamiento.json la primera vez (si existen)
SEED_FILES = [("2026-12-01", "offsets_montura_2026-12-01.json"),
              ("2026-12-02", "offsets_A_sur_este.json"),
              ("2026-12-02", "offsets_B_sur_oeste.json")]
# ⚠ offsets_montura_2026-12-02.json es una COPIA de la corrida B (mismo contenido), no la de las 13:48 UTC.
# Esa corrida (02-12a, SUR con el contrapeso al este, SUR en Az 186° en MARKERS) solo quedó en el historial
# de offsets_montura.json (13:54:18 UTC); sus poses se reconstruyeron de ahí (pose nominal con el Az/El de
# ese momento + pose_error_sky) y coinciden con la consola de esa corrida.
SEED_POSES = [
    ("2026-12-02", "02-12a (historial 13:54 UTC)", 1, "ESTE", (5.421817434239685, -88.7700572092991),
     90.0, 8.5, "2026-12-02T13:54:18+00:00"),
    ("2026-12-02", "02-12a (historial 13:54 UTC)", 3, "SUR", (100.82979872237324, 27.66053056171608),
     186.0, 4.7, "2026-12-02T13:54:18+00:00"),
    ("2026-12-02", "02-12a (historial 13:54 UTC)", 2, "OESTE", (-6.813359766935719, 82.64272679527248),
     270.0, 8.9, "2026-12-02T13:54:18+00:00"),
]
MODEL_MAX_CORR_DEG = 12.0         # la corrección del modelo (grados de cielo) se recorta a esto
MODEL_MIN_POSES_FIT = 8           # mínimo de poses convergidas para reajustar NP/MA/ME
MODEL_INDEX_DEC_MAX_DEG = 30.0    # sin términos ajustados, el índice solo se estima con marcadores de |Dec| menor
MODEL_WARN_CHANGE_DEG = 3.0       # aviso si NP/MA/ME cambian más que esto respecto del ajuste anterior

# ---------- (28) ¿CUÁNTO SE DESCALIBRÓ? python main.py verificar ----------
VERIF_SEQUENCE = None             # None = SEQUENCE_CAL (los 4); p. ej. [(1, "auto"), (2, "auto")] = solo ESTE y OESTE
VERIF_REF_CORRIDA = None          # None = la última corrida "calibrar" con >= VERIF_REF_MIN_POSES poses convergidas;
                                  # o el nombre exacto de una corrida de datos/mediciones_marcadores.json ("v24 2026-12-11T13:24:42+00:00")
VERIF_REF_MIN_POSES = 2
VERIF_OK_DEG = 0.3                # cambio de geometría (RMS) hasta esto: sin cambio apreciable
VERIF_RECAL_DEG = 1.0             # sobre esto: cambio grande (recalibrar y revisar)
VERIF_INDEX_SAME_DEG = 0.3        # en la MISMA sesión, un índice que se corre más que esto es sospechoso (embrague)
VERIF_GUARDAR_POSES = True        # agrega las poses convergidas de la verificación a datos/mediciones_marcadores.json
VERIF_FILE = os.path.join(DATOS_DIR, "historial_verificaciones.json")  # informes "¿cuánto se descalibró?" (antes verificaciones.json)

# ---------- SEGUIMIENTO DE UNA FUENTE (22/23): python .\\Prueba24M.py seguir [minutos] ----------
# Fuente en ICRS (J2000), grados. Centro galáctico como en serial_tracking_advancedvx_V2.py:
# SkyCoord.from_name('Galactic Center') = RA 266.41501°, Dec -29.00611° (SIMBAD vía astropy, 03-12-2026;
# l = 359.944°, b = -0.046°). Se deja fijo para no depender de internet en el cerro.
# (En la 22: 3 Sagittarii, RA 266.89010°, Dec -27.83079°.)
FUENTE = dict(nombre="centro galáctico", ra=266.41501, dec=-29.00611)
SEGUIR_MIN_DEFAULT = None           # (34) None = SIN FIN (hasta [f], [q] o Ctrl+C); o minutos si no se dan en la línea de comandos
SEGUIR_HORIZONTE_H = 24.0          # (34) sin fin: la trayectoria se planifica (y revisa) hasta esto hacia adelante, por tramos
# (34) Cómo se mueve la montura mientras sigue:
#   "pasos"    = APUNTA una vez cada SEGUIR_APUNTE_S y queda DETENIDA entre medio (pedido de la usuaria, 16-12-2026)
#   "continuo" = como la 22-33: velocidad corregida cada SEGUIR_PERIODO_S (1 s)
SEGUIR_MODO = "pasos"
SEGUIR_APUNTE_S = 60.0             # cada cuánto se apunta (s)
SEGUIR_ADELANTO_S = 30.0           # se apunta a donde estará el objetivo dentro de esto (la mitad del minuto: error repartido)
SEGUIR_PASO_RATE = 0.2             # °/s máximo de cada paso (el paso típico es ~0.25° en RA)
SEGUIR_PASO_MIN_RATE = 0.03        # °/s mínimo al final del paso (la AVX acepta hasta 0.004°/s, probado el 10-12)
SEGUIR_PASO_TOL_DEG = 0.01         # el paso termina con cada eje a menos de esto de la pose pedida (encoders)
SEGUIR_QUIETA_CHECK_S = 2.0        # entre pasos, cada cuánto se comprueba con los encoders que la montura NO se mueva
SEGUIR_QUIETA_DEG = 0.05           # más que esto respecto de donde terminó el paso = se movió sola -> relectura y PARADA
SEGUIR_PASO_RAPIDO_DEG = 0.5       # si el objetivo se mueve más que esto en SEGUIR_APUNTE_S (el plano galáctico a El 30°
SEGUIR_APUNTE_RAPIDO_S = 10.0      # se mueve ~2.5°/min unos minutos al día), se apunta cada esto (s); None = siempre cada minuto
SEGUIR_PASO_MAX_DEG = 5.0          # PARADA si un apuntamiento pediría mover un eje más que esto (= SEGUIR_SALTO_DEG)
SEGUIR_EL_MIN_DEG = 15.0          # no se sigue el objetivo bajo esta elevación (con la regla de 30° no se llega)
# (23) Regla de elevación del programa del equipo (limit_angle = 30): si la fuente está bajo SEGUIR_EL_LIMITE_DEG,
# se sigue el punto del plano galáctico a esa elevación con el Az más cercano al de la fuente; si el plano no
# llega a esa elevación, el cénit. False = como la 22 (solo la fuente).
SEGUIR_LIMITE_ACTIVO = True
SEGUIR_EL_LIMITE_DEG = 30.0
SEGUIR_CENIT_EL_DEG = 89.5        # "cénit" (El 90° exacta no tiene Az definido: se usa 89.5° hacia el Az de la fuente)
SEGUIR_SALTO_DEG = 5.0            # si el objetivo se mueve más que esto en SEGUIR_PASO_S, es un salto: termina el
                                  # tramo y el traslado al nuevo objetivo se confirma con [c]
# Índice de la sesión: "si_falta" = mide SEGUIR_MARCADORES_INDICE solo si esta sesión no tiene poses
#                      "siempre"  = los mide siempre antes de seguir | "nunca" = exige que ya exista
SEGUIR_MEDIR_INDICE = "si_falta"
SEGUIR_MARCADORES_INDICE = [(1, "auto"), (2, "auto")]      # ESTE y OESTE
SEGUIR_PERIODO_S = 1.0            # ciclo de control del seguimiento
SEGUIR_KP = 0.2                   # 1/s: corrección del error de pose
SEGUIR_MAX_RATE = 0.3             # °/s máximo por eje durante el seguimiento (la fuente se mueve a 0.004°/s)
SEGUIR_FF_S = 30.0                # [s] avance con que se calcula la velocidad de la fuente
SEGUIR_TOL_DEG = 0.05             # "enganchado": error menor que esto
SEGUIR_ACQ_S = 90.0               # PARADA si no se engancha en este tiempo después de llegar
SEGUIR_ERR_MAX_DEG = 0.5          # PARADA si, ya enganchado, el error supera esto (la montura no sigue)
SEGUIR_MARGEN_DEG = 2.0           # el tramo termina antes de quedar a esto de un límite (contrapeso, giro de RA)
SEGUIR_CAJA_DEG = 2.0             # guardián: caja alrededor de la trayectoria planificada (encoders)
SEGUIR_PASO_S = 60.0              # paso con que se revisa la trayectoria antes de seguir
SEGUIR_MIN_TRAMO_S = 120.0        # no se empieza un tramo más corto que esto
SEGUIR_ASTROPY_S = 1800.0         # cada cuánto se recalcula la fuente con astropy (entre medio: HA a ritmo sidéreo)
SEGUIR_CAMBIO_LADO = True
SEGUIR_DESATENDIDO = True         # (29) los traslados de seguir se aceptan solos (sin [c]) tras SEGUIR_AUTO_S s
SEGUIR_AUTO_S = AVISO_S           # (34) antes 30 s: aviso antes de cada traslado de seguir ([f] terminar / [espacio] PARADA / [q] abortar)
# (30) Tras un corte del USB (reconectado) o del perro guardián, con la montura DETENIDA (verificado), se reanuda
SEGUIR_REANUDAR = True
SEGUIR_REANUDAR_ESPERA_S = 20.0   # cuenta regresiva antes de reanudar ([f] terminar / [espacio] PARADA / [q] abortar)
SEGUIR_REANUDAR_MAX = 4           # más cortes que esto en SEGUIR_REANUDAR_VENTANA_S -> no se reanuda (algo anda mal)
SEGUIR_REANUDAR_VENTANA_S = 1800.0
LINK_MAX_SALTO_DEG = 10.0         # si tras el corte los encoders saltaron más que esto, no se reanuda
SEGUIR_LOG = os.path.join(LOGS_DIR, "seguimiento.csv")   # (34) antes seguimiento_v23.csv (columnas nuevas: paso_ra/paso_dec)
SEGUIR_LOG_S = 5.0
SEGUIR_HOOK = None                # (simulador) función(t, dirección ENU de la fuente, enganchado)
# ---------- (32) Límites de RA del CONTROL DE MANO ----------
# Menú del control de mano (15-12-2026): "Límite Este AR -20°" y "Límite Oeste AR -20°" = frena a 20° más allá de la
# barra del contrapeso horizontal, es decir, con el giro de RA en ±(90 + 20) = ±110° desde la posición índice (aunque
# los motores los mueva el comando P). Si cambias esos límites en el control de mano, cambia HC_RA_LIMIT_DEG.
SEGUIR_LIMITE_HC = True           # seguir planifica cada tramo para no llegar a ese límite (False = como la 31)
HC_RA_LIMIT_DEG = 20.0            # grados más allá de la barra horizontal (los dos lados), como en el control de mano
HC_RA_MARGEN_DEG = 3.0            # el tramo termina a esto antes del límite del control de mano (giro de RA ±107°)
# (33) lo mismo al planificar los MARCADORES (calibrar / verificar / centro / desplazada) y la búsqueda: no se va a un
# marcador con el giro de RA más allá de hc_ra_max() (deja ~3° para pulsos, backlash y servo antes de ±110°)
HC_LIMITE_MARCADORES = True
# ---------- (32) Relectura antes de la PARADA "el seguimiento se atrasó" ----------
SEGUIR_RELECTURAS = 3             # lecturas de encoders de confirmación (con la montura frenada)
SEGUIR_RELECTURA_S = 0.2          # [s] entre lecturas
SEGUIR_DESCARTES_MAX = 3          # más lecturas malas que esto en SEGUIR_REANUDAR_VENTANA_S -> PARADA

# ---------- Chequeo inicial de ejes (solo la primera vez) ----------
AXES_CACHE = os.path.join(DATOS_DIR, "sentidos_ejes.json")   # (34) antes ejes_montura.json
CHECK_DEG = 15.0
DIR_RATE = 0.5
DIR_TIME = 1.2

P_RATE_MAX_DEG_S = 3.0          # tope de velocidad del comando P (el formato admite hasta ≈ 4.55°/s,
                                # pero la Advanced VX dejó de moverse con eso)


def wrap180(x):
    return (x + 180.0) % 360.0 - 180.0


def wrap360(x):
    return x % 360.0


def utc_now():
    return datetime.fromtimestamp(time.time(), timezone.utc)


def t_now():
    return Time(utc_now())


# ==========================================
# ESTADO COMPARTIDO PARA EL OVERLAY
# ==========================================
CTX = dict(detector=None, K=None, D=None, mid=None, mount=None, use_cam=False, axes=None, kin=None)
STATE = dict(marker="", it=None, off_init=None, off_final=None, off_now=None, off_mean=None,
             err=None, mount=None, plate=None, enc=None)
_last_refresh = [0.0]
ENVELOPE = dict(lo=None, hi=None, why="")


class UnsafePosition(RuntimeError):
    pass


class CommLost(UnsafePosition):
    """(30) Se perdió el puerto serie (p. ej. el hub USB se desconectó). recovered = se reabrió y se mandó la parada."""

    def __init__(self, msg, recovered):
        super().__init__(msg)
        self.recovered = recovered


class WatchdogTrip(UnsafePosition):
    """(30) El perro guardián frenó la montura (el ciclo principal estuvo pegado: cámara, USB...)."""


try:                                       # errores de un puerto que desaparece (Linux: termios.error en tcflush)
    import termios as _termios
    _IO_ERRORS = (serial.SerialException, OSError, _termios.error)
except ImportError:
    _IO_ERRORS = (serial.SerialException, OSError)


def log_evento(txt):
    """(30) Agrega una línea con la hora UTC a EVENTOS_LOG (cortes del USB, reconexiones, paradas)."""
    try:
        with open(EVENTOS_LOG, "a", encoding="utf-8") as fp:
            fp.write(f"{utc_now().isoformat(timespec='seconds')}  {txt}\n")
    except OSError:
        pass


def resolve_port(cfg=None):
    """(30) Puerto a abrir. "auto": en Linux el adaptador por /dev/serial/by-id/ (no cambia de nombre al
    reconectarse), si no /dev/ttyUSB*; en Windows PORT_WINDOWS."""
    cfg = PORT if cfg is None else cfg
    if str(cfg).lower() != "auto":
        return cfg
    if os.name == "nt":
        return PORT_WINDOWS
    import glob
    ids = sorted(glob.glob("/dev/serial/by-id/*"))
    pref = [p for p in ids if any(k in p for k in ("Prolific", "PL2303", "USB-Serial"))]
    if pref or ids:
        return (pref or ids)[0]
    tty = sorted(glob.glob("/dev/ttyUSB*"))
    return tty[0] if tty else "/dev/ttyUSB0"


# ==========================================
# MONTURA
# ==========================================
class Mount:
    AXIS_RA, AXIS_DEC = 16, 17      # en modo ecuatorial: 16 = RA/azm, 17 = Dec/alt

    def __init__(self, port, baud=9600, precise=True):
        self.port_cfg, self.baud = port, baud
        self.port = resolve_port(port)
        self.s = self._open(self.port)
        self.gen = 0                        # (30) cambia en cada reconexión del puerto
        self.link_events = []               # (30) (hora, segundos sin conexión, reconectado)
        self.bits = 32 if precise else 16
        self.c_get = "e" if precise else "E"
        # +1/-1: sentido del comando P que AUMENTA la coordenada reportada (RA, Dec). Como en la 12:
        # se calibra en los pulsos de cada marcador. Lo usa slew_axes (servo, pulsos, backlash).
        self.sign = [1, 1]
        # +1/-1: cuánto cambia el ENCODER con un comando P "+" crudo. Lo usa slew_enc (traslados).
        self.p_enc = [1, 1]
        self.moving = False
        self._warned_rate = False
        self.lock = threading.RLock()       # el perro guardián usa el puerto desde otro hilo

    # ---- CAPA 1: comunicación ----
    def _open(self, port):
        """(30) Abre el puerto. En Linux, exclusivo (otro programa con pyserial no lo puede abrir a la vez)."""
        kw = dict(timeout=SERIAL_TIMEOUT_S, write_timeout=SERIAL_TIMEOUT_S)
        if os.name == "posix":
            kw["exclusive"] = True
        return serial.Serial(port, self.baud, **kw)

    def _reopen(self):
        """(30) Cierra el puerto caído y lo vuelve a abrir (el hub vuelve ~1 s después). True si la montura responde."""
        try:
            self.s.close()
        except _IO_ERRORS:
            pass
        deadline = time.time() + LINK_RECONNECT_S
        while time.time() < deadline:
            port = resolve_port(self.port_cfg)
            try:
                s = self._open(port)
                s.reset_input_buffer()
                s.write(b"Kx")
                time.sleep(0.1)
                if s.read_until(b"#") == b"x#":
                    self.s, self.port = s, port
                    self.gen += 1
                    return True
                s.close()
            except _IO_ERRORS:
                pass
            time.sleep(0.25)
        return False

    def _stop_raw(self):
        """(30) Velocidad 0 en los dos ejes por el puerto actual, sin pasar por la reconexión. True si confirmó."""
        ok = True
        for ax in (self.AXIS_RA, self.AXIS_DEC):
            try:
                self.s.reset_input_buffer()
                self.s.write(bytes([ord("P"), 3, ax, 6, 0, 0, 0, 0]))
                ok = self.s.read_until(b"#").endswith(b"#") and ok
            except _IO_ERRORS:
                ok = False
        return ok

    def _link_lost(self, err, gen):
        """(30) El puerto falló: lo reabre (si otro hilo no lo hizo ya), MANDA LA PARADA y lanza CommLost."""
        with self.lock:
            if self.gen == gen:
                t0 = time.time()
                print(f"\n⚠ {datetime.fromtimestamp(t0).strftime('%H:%M:%S')} SE PERDIÓ LA CONEXIÓN con la montura ({err}). "
                      f"Reabriendo el puerto (hasta {LINK_RECONNECT_S:.0f} s)...")
                log_evento(f"CONEXIÓN PERDIDA ({self.port}): {err}")
                ok = self._reopen()
                dt = time.time() - t0
                self.link_events.append((t0, dt, ok))
                if not ok:
                    msg = (f"SE PERDIÓ LA CONEXIÓN USB con la montura y NO volvió en {LINK_RECONNECT_S:.0f} s ({err}). "
                           "El control de mano puede SEGUIR MOVIENDO la montura a la última velocidad: CORTA LA ENERGÍA.")
                    log_evento("NO SE RECONECTÓ: " + msg)
                    raise CommLost(msg, False)
                print(f"  Reconectada en {dt:.1f} s ({self.port}): se manda la PARADA.")
            ok_stop = self._stop_raw()
            self.moving = False
            log_evento(f"reconectada ({self.port}); parada enviada, confirmada por la montura: {ok_stop}")
        raise CommLost(f"PARADA (conexión USB): se perdió el puerto serie ({err}); se reconectó y se mandó la parada"
                       + ("" if ok_stop else " (la montura no la confirmó)") + ".", True)

    def _send(self, command, nbytes=None, retries=2):
        """Envía un comando y devuelve la respuesta sin el '#'. Reintenta si llega vacía o incompleta."""
        r = b""
        with self.lock:
            gen = self.gen
            try:
                for _ in range(retries + 1):
                    self.s.reset_input_buffer()
                    self.s.write(command.encode("latin-1"))
                    time.sleep(0.1)
                    r = self.s.read(nbytes + 1) if nbytes is not None else self.s.read_until(b"#")
                    if r.endswith(b"#") or (nbytes is not None and len(r) >= nbytes + 1):
                        break
                    time.sleep(0.3)
            except _IO_ERRORS as e:
                self._link_lost(e, gen)
        return r[:-1] if r.endswith(b"#") else r

    def ping(self):
        try:
            return self._send("Kx") == b"x"
        except (serial.SerialException, CommLost):
            return False

    def verify_stopped(self, tries=3):
        """(30) Manda la parada y CONFIRMA con los encoders que los ejes no se mueven.
        True = detenida | False = sigue moviéndose | None = no se pudo leer (sin conexión)."""
        state = None
        for _ in range(tries):
            try:
                self.stop()
                time.sleep(STOP_SETTLE_S)
                a = [self.get_axis_position(ax) for ax in (self.AXIS_RA, self.AXIS_DEC)]
                time.sleep(STOP_CHECK_S)
                b = [self.get_axis_position(ax) for ax in (self.AXIS_RA, self.AXIS_DEC)]
            except CommLost as e:
                print(f"  ⚠ al verificar la parada: {e}")
                state = None
                continue
            if None in a or None in b:
                state = None
                continue
            d = max(abs(wrap180(b[i] - a[i])) for i in range(2))
            if d <= STOP_MOVING_DEG:
                return True
            print(f"  ⚠ la montura SIGUE MOVIÉNDOSE ({d:.4f}° en {STOP_CHECK_S:.0f} s): se manda la parada otra vez")
            state = False
        return state

    def _unhex(self, h):
        return int(h, 16) / float(1 << self.bits) * 360.0

    def get_radec(self):
        raw = self._send(self.c_get)
        try:
            a, e = raw.decode("ascii").split(",")
            ra, dec = self._unhex(a), self._unhex(e)
        except (ValueError, UnicodeDecodeError):
            raise RuntimeError(f"Respuesta inválida de la montura a '{self.c_get}': {raw!r}. "
                               "¿Error de motor en el control de mano, otro programa en el puerto o cable suelto?")
        return ra, (dec - 360.0 if dec > 180 else dec)

    def get_hadec(self):
        ra, dec = self.get_radec()
        return wrap180(V.local_sidereal_deg(SITE_LON_DEG, utc_now()) - ra), dec

    def get_axis_position(self, axis):
        """Posición del motor (MC_GET_POSITION por passthrough) en grados [0, 360). None si no responde."""
        msg = bytes([ord("P"), 1, axis, 0x01, 0, 0, 0, 3])
        for _ in range(2):
            with self.lock:
                gen = self.gen
                try:
                    self.s.reset_input_buffer()
                    self.s.write(msg)
                    r = self.s.read(4)
                except _IO_ERRORS as e:
                    self._link_lost(e, gen)
            if len(r) == 4 and r[3:4] == b"#":
                return ((r[0] << 16) | (r[1] << 8) | r[2]) / float(1 << 24) * 360.0
            time.sleep(0.05)              # (30) antes 0.2: dos respuestas perdidas no deben pasar de ~1 s
        return None

    # ---- comandos P (todos pasan por el limitador, salvo la parada) ----
    def _raw_cmd(self, axis, raw):
        a = abs(raw)
        if a > P_RATE_MAX_DEG_S:
            if not self._warned_rate:
                print(f"  ⚠ {a:.2f}°/s supera el máximo del comando P ({P_RATE_MAX_DEG_S:.2f}°/s): se usa el máximo.")
                self._warned_rate = True
            a = P_RATE_MAX_DEG_S
        rate = int(min(round(a * 3600.0 * 4.0), 65535))
        msg = bytes([ord("P"), 3, axis, 6 if raw >= 0 else 7, rate >> 8, rate & 0xFF, 0, 0])
        with self.lock:
            gen = self.gen
            try:
                self.s.reset_input_buffer()
                self.s.write(msg)
                return self.s.read_until(b"#").endswith(b"#")
            except _IO_ERRORS as e:
                self._link_lost(e, gen)

    def _send_raw(self, raw, limit=True):
        if limit:
            raw = limit_raw(self, raw)
        ok0 = self._raw_cmd(self.AXIS_RA, raw[0])
        time.sleep(0.05)
        ok1 = self._raw_cmd(self.AXIS_DEC, raw[1])
        self.moving = bool(raw[0] or raw[1])
        if not (ok0 and ok1):
            print(f"  la montura no confirmó el comando P (RA ok={ok0}, Dec ok={ok1})")
        return ok0 and ok1

    def slew_axes(self, v_ra, v_dec):
        """Como en la 12: velocidad en deg/s de la COORDENADA reportada (RA, Dec)."""
        return self._send_raw([v_ra * self.sign[0], v_dec * self.sign[1]])

    def slew_enc(self, v0, v1):
        """Velocidad en deg/s del ENCODER de cada eje (traslados seguros)."""
        return self._send_raw([v0 * self.p_enc[0], v1 * self.p_enc[1]])

    def stop(self):
        self._send_raw([0.0, 0.0], limit=False)

    def get_location(self):
        r = self._send("w", nbytes=8)
        if len(r) < 8:
            return None
        lat = r[0] + r[1] / 60 + r[2] / 3600
        lon = r[4] + r[5] / 60 + r[6] / 3600
        return (-lat if r[3] else lat), (-lon if r[7] else lon)

    def sync_clock_and_site(self, lat, lon):
        def dms(x):
            tot = int(round(abs(x) * 3600))
            return tot // 3600, (tot % 3600) // 60, tot % 60
        la, lo = dms(lat), dms(lon)
        self._send("W" + bytes([*la, int(lat < 0), *lo, int(lon < 0)]).decode("latin-1"), nbytes=0)
        n = utc_now()
        self._send("H" + bytes([n.hour, n.minute, n.second, n.month, n.day,
                                n.year % 100, 0, 0]).decode("latin-1"), nbytes=0)

    def get_tracking(self):
        r = self._send("t", nbytes=1)
        return r[0] if r else None

    def set_tracking(self, mode):
        self._send("T" + chr(mode), nbytes=0)

    def close(self):
        try:
            self.s.close()
        except _IO_ERRORS:
            pass


class AxisReader:
    """Posición de los encoders en grados, continua (sin saltos de 360°)."""

    def __init__(self, mount):
        self.m = mount
        self._acc = self._prev = None
        self._last, self._t = None, 0.0
        if self._raw() is None:
            raise RuntimeError("El control de mano no entrega la posición de los encoders (MC_GET_POSITION).")
        self.read()

    def _raw(self):
        out = []
        for ax in (Mount.AXIS_RA, Mount.AXIS_DEC):
            v = self.m.get_axis_position(ax)
            if v is None:
                return None
            out.append(v)
        return np.array(out)

    def read(self, max_age=0.0):
        if self._last is not None and time.time() - self._t <= max_age:
            return self._last.copy()
        raw = self._raw()
        if raw is None:
            raise RuntimeError("se perdió la lectura de encoders")
        if self._acc is None:
            self._acc = raw.astype(float)
        else:
            d = raw - self._prev
            self._acc = self._acc + np.array([wrap180(d[0]), wrap180(d[1])])
        self._prev = raw
        self._last, self._t = self._acc.copy(), time.time()
        STATE["enc"] = self._last.copy()
        return self._last.copy()


# ==========================================
# CIELO (astropy): Az/El <-> RA/Dec
# ==========================================
SITE = EarthLocation(lat=SITE_LAT_DEG * u.deg, lon=SITE_LON_DEG * u.deg,
                     height=SITE_HEIGHT_M * u.m)


def _sky_frame(t):
    return FK5(equinox=t) if MOUNT_EPOCH.upper() == "JNOW" else ICRS()


def azel_to_radec(az, el, t=None):
    t = t or t_now()
    c = SkyCoord(az=az * u.deg, alt=el * u.deg, frame=AltAz(obstime=t, location=SITE))
    c = c.transform_to(_sky_frame(t))
    return float(c.ra.deg), float(c.dec.deg)


def radec_to_azel(ra, dec, t=None):
    t = t or t_now()
    c = SkyCoord(ra=ra * u.deg, dec=dec * u.deg, frame=_sky_frame(t))
    a = c.transform_to(AltAz(obstime=t, location=SITE))
    return float(a.az.deg), float(a.alt.deg)


def mount_azel(mount):
    """Az/El del plato según el MODELO DE EJES (encoders), no del control de mano."""
    p = pose_info(model_pose())
    return p["az"], p["el"]


# ---- Marco del MODELO DE EJES (encoders + referencia). Reemplaza a la RA/Dec del control de mano ----
def model_pose():
    return CTX["kin"].mech(CTX["axes"].read(max_age=0.3))


def model_hadec(m=None):
    m = model_pose() if m is None else m
    return mech_to_hadec(m[0], m[1] if abs(m[1]) > 1e-6 else 1e-6)


def model_radec(m=None):
    ha, dec = model_hadec(m)
    return wrap360(V.local_sidereal_deg(SITE_LON_DEG, utc_now()) - ha), dec


def _dir_sep(ha, dec, m):
    """Ángulo [°] entre la dirección (HA, Dec) y la de la pose mecánica m."""
    v = hadec_to_enu(ha, dec) @ hadec_to_enu(*mech_to_hadec(m[0], m[1] if abs(m[1]) > 1e-6 else 1e-6))
    return float(np.degrees(np.arccos(np.clip(v, -1, 1))))


def model_offsets(m_dish, az_t, el_t):
    """Offset en el marco del modelo de ejes: RA/Dec(pose del plato) − RA/Dec(marcador), a la misma hora."""
    ha_m, dec_m = model_hadec(m_dish)
    ha_t, dec_t = azel_to_hadec(az_t, el_t)
    return wrap180(ha_t - ha_m), dec_m - dec_t          # RA = LST − HA


def calc_offsets(ra_read, dec_read, u_axes, az_t, el_t, t):
    """(ra_read, dec_read) + u = posición RA/Dec que centra el marcador => offset = eso - RA/Dec real."""
    ra_t, dec_t = azel_to_radec(az_t, el_t, t)
    return wrap180(ra_read + u_axes[0] - ra_t), dec_read + u_axes[1] - dec_t


# ==========================================
# CINEMÁTICA DE LA ECUATORIAL (para la CAPA 2 y la CAPA 5)
# ==========================================
# Pose mecánica (phi, dm) desde HOME: phi = giro del eje RA (+ = aumenta el ángulo horario),
# dm = giro del eje Dec desde el polo (su signo = lado). HOME = (0, 0).
# Az/El -> HA/Dec usa solo la latitud: marcadores y montura están fijos al suelo.
_LAT = np.radians(SITE_LAT_DEG)
POLE = -1.0 if SITE_LAT_DEG < 0 else 1.0


def azel_to_hadec(az, el):
    A, h = np.radians(az), np.radians(el)
    sd = np.sin(h) * np.sin(_LAT) + np.cos(h) * np.cos(_LAT) * np.cos(A)
    H = np.arctan2(-np.sin(A) * np.cos(h), np.sin(h) * np.cos(_LAT) - np.cos(h) * np.sin(_LAT) * np.cos(A))
    return float(np.degrees(H)), float(np.degrees(np.arcsin(np.clip(sd, -1, 1))))


def hadec_to_enu(ha, dec):
    H, d = np.radians(ha), np.radians(dec)
    return np.array([-np.cos(d) * np.sin(H),
                     np.sin(d) * np.cos(_LAT) - np.cos(d) * np.cos(H) * np.sin(_LAT),
                     np.sin(d) * np.sin(_LAT) + np.cos(d) * np.cos(H) * np.cos(_LAT)])


_P_VEC = hadec_to_enu(0.0, POLE * 90.0)


def mech_to_hadec(phi, dm):
    s = 1.0 if dm >= 0 else -1.0
    return phi + 90.0 * s, POLE * (90.0 - abs(dm))


def hadec_to_mech(ha, dec):
    rho = 90.0 - POLE * dec
    return [np.array([wrap180(ha - 90.0), rho]), np.array([wrap180(ha + 90.0), -rho])]


def pose_info(m):
    phi, dm = float(m[0]), float(m[1])
    if abs(dm) < 1e-3:
        dm = 1e-3
    s = 1.0 if dm > 0 else -1.0
    pt = hadec_to_enu(*mech_to_hadec(phi, dm))
    c = np.cross(_P_VEC, pt)
    cw = -POLE * s * c / np.linalg.norm(c)
    return dict(el=float(np.degrees(np.arcsin(np.clip(pt[2], -1, 1)))),
                az=float(np.degrees(np.arctan2(pt[0], pt[1])) % 360.0),
                cw_el=float(np.degrees(np.arcsin(np.clip(cw[2], -1, 1)))),
                cw_east=bool(cw[0] > 0))


def pose_problem(m):
    """None si la pose mecánica es segura; si no, el motivo."""
    if abs(m[0]) > PHI_MAX_DEG:
        return f"giro de RA {m[0]:+.1f}° > {PHI_MAX_DEG}°"
    if abs(m[1]) < 0.5:
        return None                        # plato al polo, como en HOME
    p = pose_info(m)
    if p["cw_el"] > CW_MAX_ELEV_DEG:
        return f"contrapeso {p['cw_el']:.1f}° sobre la horizontal (máx. {CW_MAX_ELEV_DEG}°)"
    if p["el"] < EL_MIN_DEG:
        return f"plato apuntaría a El={p['el']:.1f}° (mín. {EL_MIN_DEG}°)"
    return None


def check_path(points, what):
    """CAPA 2: revisa cada grado del camino (poses mecánicas). ValueError si algo es inseguro."""
    for a, b in zip(points[:-1], points[1:]):
        n = max(2, int(np.ceil(np.linalg.norm(b - a))) + 1)
        for s in np.linspace(0.0, 1.0, n):
            q = a + s * (b - a)
            why = pose_problem(q)
            if why:
                raise ValueError(f"{what}: camino inseguro en (RA-eje={q[0]:+.1f}°, Dec-eje={q[1]:+.1f}°): {why}")


class Kin:
    """encoder = home + s * pose mecánica."""

    def __init__(self, home_enc, s):
        self.home = np.asarray(home_enc, float)
        self.s = np.asarray(s, float)

    def enc(self, m):
        return self.home + self.s * np.asarray(m, float)

    def mech(self, e):
        return (np.asarray(e, float) - self.home) * self.s


# ==========================================
# CAPAS 3 y 4: GUARDIÁN Y LIMITADOR
# ==========================================
_limit_warned = set()


def emergency_stop(mount):
    try:
        mount._send("M")          # cancela un GOTO en curso (por si lo inició el control de mano)
    except Exception:
        pass
    try:
        mount.stop()
    except Exception:
        pass
    mount.moving = False


def report_stop_state(st):
    """(30) Informa el resultado de Mount.verify_stopped (nunca dice DETENIDA sin haberlo comprobado)."""
    if st is True:
        print("Montura DETENIDA (confirmado con los encoders: no se mueve).")
        return
    why = ("SIGUE MOVIÉNDOSE según los encoders" if st is False
           else "no se pudieron leer los encoders (sin conexión con la montura)")
    print("\n⛔⛔⛔ NO SE PUDO CONFIRMAR QUE LA MONTURA ESTÉ DETENIDA: " + why + ".\n"
          "   El control de mano puede seguir moviéndola a la última velocidad. CORTA LA ENERGÍA de la montura,\n"
          "   o prueba con:  python parar_montura.py")
    log_evento("NO SE CONFIRMÓ LA PARADA: " + why)


def set_envelope(lo, hi, why):
    ENVELOPE.update(lo=np.asarray(lo, float), hi=np.asarray(hi, float), why=why)


def clear_envelope():
    ENVELOPE.update(lo=None, hi=None, why="")


WD = dict(last=_wd_time.time(), trip=None, evt=None, thread=None)


def wd_feed():
    WD["last"] = _wd_time.time()


def _wd_loop(mount, evt):
    """Hilo del perro guardián: si la montura se mueve y el ciclo principal no da señales en
    WATCHDOG_S segundos (tiempo real), la frena. El ciclo principal se entera en wd_check()."""
    while not evt.wait(0.1):
        if mount.moving and WD["trip"] is None and _wd_time.time() - WD["last"] > WATCHDOG_S:
            dt = _wd_time.time() - WD["last"]
            try:
                mount.stop()          # (30) si el puerto se cayó, stop() lo reabre y manda la parada (CommLost)
            except Exception:
                pass
            WD["trip"] = dt


def wd_start(mount):
    wd_feed()
    WD["trip"] = None
    WD["evt"] = threading.Event()
    WD["thread"] = threading.Thread(target=_wd_loop, args=(mount, WD["evt"]), daemon=True)
    WD["thread"].start()


def wd_stop():
    if WD["evt"] is not None:
        WD["evt"].set()
        WD["thread"].join(timeout=1.0)
        WD["evt"] = WD["thread"] = None


def wd_check(mount):
    """Desde el ciclo principal: avisa que sigue vivo y, si el perro guardián frenó la montura, PARADA."""
    if WD["trip"] is not None:
        dt = WD["trip"]
        WD["trip"] = None
        emergency_stop(mount)
        log_evento(f"PARADA del perro guardián: {dt:.1f} s sin control")
        raise WatchdogTrip(f"PARADA (perro guardián): el programa estuvo {dt:.1f} s sin controlar la montura "
                           "en movimiento (¿cámara o USB pegados?); se mandó la parada.")
    wd_feed()


def guard(mount):
    """CAPA 3: con la montura en movimiento, lee encoders y la detiene si sale de la zona segura."""
    wd_check(mount)
    axes = CTX["axes"]
    if axes is None:
        return
    try:
        p = axes.read(max_age=GUARD_PERIOD_S)
    except UnsafePosition:
        raise                             # (30) CommLost: ya se reconectó y se mandó la parada
    except RuntimeError as e:
        emergency_stop(mount)
        raise UnsafePosition(f"PARADA DE SEGURIDAD: se perdió la comunicación con la montura ({e})")
    if ENVELOPE["lo"] is not None and (np.any(p < ENVELOPE["lo"]) or np.any(p > ENVELOPE["hi"])):
        emergency_stop(mount)
        raise UnsafePosition(f"PARADA DE SEGURIDAD: ejes fuera de la zona permitida ({ENVELOPE['why']})")
    kin = CTX["kin"]
    if kin is not None:
        why = pose_problem(kin.mech(p))
        if why:
            emergency_stop(mount)
            raise UnsafePosition(f"PARADA DE SEGURIDAD: pose insegura: {why}")


def limit_raw(mount, raw):
    """CAPA 4: anula la componente de un eje si avanzar LIMIT_LOOKAHEAD_DEG haría la pose insegura."""
    raw = [float(raw[0]), float(raw[1])]
    axes, kin = CTX["axes"], CTX["kin"]
    if kin is None or axes is None or not any(raw):
        return raw
    guard(mount)                          # posición fresca (y aborta si ya está fuera)
    pos = axes.read(max_age=GUARD_PERIOD_S)
    for i in (0, 1):
        if raw[i] == 0:
            continue
        test = pos.copy()
        test[i] += np.sign(raw[i] * mount.p_enc[i]) * LIMIT_LOOKAHEAD_DEG
        why = pose_problem(kin.mech(test))
        if why:
            if i not in _limit_warned:
                print(f"  ⛔ eje {('RA', 'Dec')[i]} bloqueado por el limitador: {why}")
                _limit_warned.add(i)
            raw[i] = 0.0
    return raw


def check_consistency(mount, kin, axes, what):
    """Al llegar: compara la dirección que reporta el control de mano con la de los encoders.
    Solo si USE_HC y el control de mano pasó la verificación al partir (CTX['hc_ok'])."""
    if not (USE_HC and ALINEACION_NATIVA and CTX.get("hc_ok")):
        return
    m = kin.mech(axes.read())
    if abs(m[1]) < 5.0:
        return
    ha, dec = stable_report(mount, None, f"{what}: leyendo control de mano")
    sep = _dir_sep(ha, dec, kin.mech(axes.read()))
    print(f"    control: el control de mano reporta a {sep:.1f}° de los encoders")
    if sep > CONSIST_MAX_DEG:
        emergency_stop(mount)
        raise UnsafePosition(f"PARADA ({what}): el control de mano y los encoders difieren {sep:.0f}°. "
                             "Algo se movió o se perdió la referencia (¿embrague suelto?).")
    if sep > HC_START_MAX_DEG:
        print(f"    ⚠ difieren más de {HC_START_MAX_DEG:.0f}°: ¿el control de mano no siguió los movimientos del programa?")


# ==========================================
# ERROR EN EL MARCO DE LA CÁMARA (igual que la 12)
# ==========================================
def camera_frame_error(tvec, dish=True, mid=None):
    """yaw>0: marcador a la derecha | pitch>0: marcador arriba.
    dish=True: error visto desde el PLATO. Si hay paralaje medido para este marcador
    (PAR_MARKER, paso 2), el error es (ángulos de cámara) - (ángulos medidos con el plato en el marcador)."""
    mid = CTX.get("mid") if mid is None else mid
    if dish and mid in PAR_MARKER:
        yc, pc = camera_frame_error(tvec, dish=False)
        return float(yc - PAR_MARKER[mid][0]), float(pc - PAR_MARKER[mid][1])
    t = tvec.flatten() - (DISH_OFFSET_CAM if dish else 0.0)
    yaw = np.degrees(np.arctan2(t[0], t[2]))
    pitch = np.degrees(np.arctan2(-t[1], np.hypot(t[0], t[2])))
    if dish:
        yaw -= BORE_YAW_DEG
        pitch -= BORE_PITCH_DEG
    return float(yaw), float(pitch)


def angles_to_point(yaw, pitch, z):
    """Punto (marco OpenCV) a profundidad z que se ve en los ángulos (yaw, pitch) de camera_frame_error."""
    x = z * np.tan(np.radians(yaw))
    return np.array([x, -np.hypot(x, z) * np.tan(np.radians(pitch)), z])


def aim_pixel(mid, z):
    """Píxel donde debe quedar el marcador para que el PLATO le apunte (mira naranja)."""
    K, D = CTX["K"], CTX["D"]
    if mid in PAR_MARKER:
        pt = angles_to_point(PAR_MARKER[mid][0], PAR_MARKER[mid][1], z).reshape(1, 3)
        px, _ = cv2.projectPoints(pt, np.zeros(3), np.zeros(3), K, D)
        return px.ravel()
    return V.dish_aim_pixel(K, D, z, DISH_OFFSET_CAM)


# ==========================================
# OVERLAY: HUD + FLECHA
# ==========================================
def refresh_mount(force=False):
    if CTX.get("kin") is None or CTX.get("axes") is None or (not force and time.time() - _last_refresh[0] < 1.0):
        return
    _last_refresh[0] = time.time()
    try:
        mm = model_pose()                 # modelo de ejes (encoders), no el control de mano
        ra, dec = model_radec(mm)
        p = pose_info(mm)
        STATE["mount"] = (p["az"], p["el"], ra, dec)
    except UnsafePosition:
        raise                             # (30) CommLost: no se puede ignorar un corte del USB
    except Exception:
        pass


def _fmt_off(o):
    return "---" if o is None else f"RA {o[0]:+.3f}  Dec {o[1]:+.3f} deg"


def draw_hud(frame):
    S = STATE
    lines = [
        (f"Marcador: {S['marker']}" + (f"   {S['it']}" if S["it"] else ""), (0, 255, 255)),
        ("Offset INICIAL: " + _fmt_off(S["off_init"]), (255, 255, 255)),
        ("Offset ACTUAL : " + _fmt_off(S["off_now"]), (0, 200, 255)),
        ("Offset FINAL  : " + _fmt_off(S["off_final"]), (0, 255, 0)),
    ]
    if S["off_mean"] is not None:
        lines.append(("Offset FINAL MEDIO: " + _fmt_off(S["off_mean"]), (0, 255, 0)))
    if S["err"] is not None:
        lines.append((f"Error plato: yaw={S['err'][0]:+.3f}  pitch={S['err'][1]:+.3f} deg", (255, 255, 0)))
    kin = CTX["kin"]
    if S["enc"] is not None and kin is not None:
        m = kin.mech(S["enc"])
        p = pose_info(m)
        lines.append((f"Ejes desde HOME: RA={m[0]:+.2f} Dec={m[1]:+.2f} | plato(modelo) Az={p['az']:.1f} "
                      f"El={p['el']:.1f} | contrapeso {p['cw_el']:+.0f} ({'E' if p['cw_east'] else 'O'})",
                      (200, 255, 200)))
    for label, key in (("Modelo ejes", "mount"), ("Plato(cam)", "plate")):
        v = S[key]
        if v is not None:
            az, el, ra, dec = v
            lines.append((f"{label}: Az={az:.3f}  El={el:.3f}", (255, 200, 100)))
            lines.append((f"   RA={V.fmt_ra(ra)}  Dec={V.fmt_dec(dec)} ({MOUNT_EPOCH})", (255, 200, 100)))
    y = 80
    for text, col in lines:
        V.put_text_bg(frame, text, (30, y), 0.55, col, 1)
        y += 28


def annotate(frame, mid):
    """Igual que la 12. Devuelve dict(yaw, pitch, yaw_d, pitch_d, aim_in, good) o None."""
    h, w = frame.shape[:2]
    K, D = CTX["K"], CTX["D"]
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = CTX["detector"].detectMarkers(gray)
    k = V.find_marker(ids, mid)
    if k is None:
        V.put_text_bg(frame, f"Marcador {mid} no visible", (30, h - 30), 0.7, (0, 0, 255), 2)
        return None
    cv2.aruco.drawDetectedMarkers(frame, corners, ids)
    res = V.estimate_pose(corners[k], K, D)
    if res is None:
        return None
    rvec, tvec, reproj, _ = res
    sp = V.side_px(corners[k])
    good = reproj < V.MAX_REPROJ_PX and sp > V.MIN_SIDE_PX

    t_raw = tvec.flatten()
    yaw_c, pitch_c = camera_frame_error(tvec, dish=False)
    yaw_d, pitch_d = camera_frame_error(tvec, dish=True, mid=mid)

    aim = aim_pixel(mid, float(t_raw[2]))
    m_px = 0.6 * sp + 10
    aim_in = bool(m_px <= aim[0] < w - m_px and m_px <= aim[1] < h - m_px)
    ax, ay = V.draw_dish_aim(frame, aim)
    mc = corners[k].reshape(4, 2).mean(axis=0)
    cv2.arrowedLine(frame, (ax, ay), (int(mc[0]), int(mc[1])),
                    (0, 255, 255), 3, cv2.LINE_AA, tipLength=0.15)

    use_cam = CTX.get("use_cam", False)
    yaw, pitch = (yaw_c, pitch_c) if use_cam else (yaw_d, pitch_d)
    ref = "camara" if use_cam else "plato"
    ok = abs(yaw) <= TOL_DEG and abs(pitch) <= TOL_DEG
    if ok:
        msg, col = f"ALINEADO ({ref})", (0, 255, 0)
    else:
        hz = "DERECHA" if yaw > 0 else "IZQUIERDA"
        vt = "ARRIBA" if pitch > 0 else "ABAJO"
        msg = f"[{ref}] marcador: {hz} {abs(yaw):.2f} deg | {vt} {abs(pitch):.2f} deg"
        col = (0, 200, 255)
    if not good:
        msg += "  (pose poco fiable)"
    V.put_text_bg(frame, msg, (30, h - 30), 0.7, col, 2)
    STATE["err"] = (float(yaw_d), float(pitch_d))
    return dict(yaw=float(yaw), pitch=float(pitch), yaw_d=float(yaw_d), pitch_d=float(pitch_d),
                yaw_c=float(yaw_c), pitch_c=float(pitch_c), z=float(t_raw[2]),
                aim_in=aim_in, good=good)


# ==========================================
# CÁMARA
# ==========================================
class ConsoleCap:
    """(31) Reemplaza a la cámara en seguir sin cámara: no abre nada. Cada read() espera 1/30 s (el ritmo de la
    cámara), así los ciclos que antes esperaban imágenes siguen al mismo ritmo."""
    FRAME = np.zeros((2, 2, 3), np.uint8)

    def read(self):
        time.sleep(1.0 / 30.0)
        return True, self.FRAME

    def release(self):
        pass


class ConsoleKeys:
    """(31) Teclas desde la consola, sin Enter y sin eco. Linux: termios (cbreak) + select; Windows: msvcrt."""

    def __init__(self):
        self.old = None
        if os.name == "nt":
            import msvcrt
            self.msvcrt = msvcrt
            return
        if not sys.stdin.isatty():
            raise RuntimeError("Seguir sin cámara lee las teclas en la consola: córrelo desde una terminal.")
        import termios
        import tty
        self.termios, self.fd = termios, sys.stdin.fileno()
        self.old = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)

    def get(self):
        """Código de la tecla apretada (minúscula) o -1 si no hay ninguna."""
        if os.name == "nt":
            if not self.msvcrt.kbhit():
                return -1
            ch = self.msvcrt.getwch()
        else:
            import select
            if not select.select([sys.stdin], [], [], 0)[0]:
                return -1
            ch = os.read(self.fd, 1).decode("latin-1")
        return ord(ch.lower()) if ch else -1

    def close(self):
        if self.old is not None:
            try:
                self.termios.tcsetattr(self.fd, self.termios.TCSADRAIN, self.old)
            except Exception:
                pass
            self.old = None


def open_console_keys():
    """(31) El simulador la reemplaza."""
    return ConsoleKeys()


def _donde():
    """(31) Dónde se aprietan las teclas."""
    return "en esta consola" if CTX.get("keys") is not None else "en la ventana de video"


def _show(frame, text):
    """Muestra el frame. Si la montura se mueve, pasa por el guardián. [q] aborta, [espacio] PARA."""
    m = CTX["mount"]
    if m is not None:
        wd_check(m)
    if m is not None and m.moving:
        guard(m)
    refresh_mount()
    if CTX.get("keys") is not None:          # (31) sin cámara: sin ventana, teclas de la consola
        key = CTX["keys"].get()
    else:
        V.draw_reticle(frame)
        V.put_text_bg(frame, text, (30, 40), 0.6, (0, 255, 255), 2)
        draw_hud(frame)
        cv2.imshow(WINDOW, frame)
        key = cv2.waitKey(1) & 0xFF
    if key == ord(" ") and m is not None:
        emergency_stop(m)
        raise UnsafePosition("PARADA MANUAL (espacio)")
    if key == ord("q"):
        raise KeyboardInterrupt
    return key


def pump(cap, seconds, text=""):
    t0 = time.time()
    while True:
        ret, frame = cap.read()
        if ret:
            if CTX["mid"] is not None and CTX.get("keys") is None:
                annotate(frame, CTX["mid"])
            _show(frame, text)
        if time.time() - t0 >= seconds:
            break


def wait_confirm(cap, text):
    """CAPA 5: espera [c] en la ventana para continuar ([q] aborta).
    (34) Con CONFIRMAR = False no pregunta: anuncia lo que va a hacer y sigue solo tras AVISO_S segundos (en ese
    tiempo [espacio] = PARADA y [q] = abortar funcionan como siempre)."""
    if not CONFIRMAR:
        print(f"  ▶ {text}  (automático en {AVISO_S:.0f} s; [espacio] PARADA / [q] abortar, {_donde()})")
        pump(cap, AVISO_S, text)
        return
    print(f"  {text}  -> [c] continuar / [q] abortar ({_donde()})")
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        if CTX["mid"] is not None and CTX.get("keys") is None:
            annotate(frame, CTX["mid"])
        if _show(frame, text + "   [c]=continuar  [q]=abortar") == ord("c"):
            return


def auto_confirm(cap, text, seconds=None):
    """(29) Seguimiento desatendido: en vez de esperar [c], acepta solo tras `seconds` s de cuenta regresiva.
    [f] = no continuar (devuelve False), [espacio] = PARADA, [q] = abortar (como en _show)."""
    seconds = SEGUIR_AUTO_S if seconds is None else seconds
    print(f"  {text}  -> DESATENDIDO: se acepta solo en {seconds:.0f} s  ([f] terminar / [espacio] PARADA / "
          f"[q] abortar, {_donde()})")
    t0 = time.time()
    while True:
        left = seconds - (time.time() - t0)
        if left <= 0:
            print(f"    aceptado automáticamente ({_hhmm(time.time(), True)})")
            return True
        ret, frame = cap.read()
        if not ret:
            if CTX["mount"] is not None:
                wd_check(CTX["mount"])
            continue
        if _show(frame, f"{text}   automatico en {left:.0f} s  [f]=terminar  [espacio]=PARADA") == ord("f"):
            print("    [f]: no se continúa")
            return False


def quick_detect(cap, mid, seconds=DETECT_S):
    t0, hits = time.time(), 0
    while time.time() - t0 < seconds:
        ret, frame = cap.read()
        if not ret:
            continue
        hits += annotate(frame, mid) is not None
        _show(frame, f"buscando marcador {mid}")
    return hits >= 3


def measure_error(cap, detector, K, D, marker_id, n=N_MEAS, label=""):
    """Igual que la 12."""
    CTX.update(detector=detector, K=K, D=D, mid=marker_id)
    keys = ("yaw", "pitch", "yaw_d", "pitch_d", "yaw_c", "pitch_c", "z")
    acc = {k: [] for k in keys}
    aims = []
    t0 = time.time()
    while len(acc["yaw"]) < n and time.time() - t0 < MEAS_TIMEOUT:
        ret, frame = cap.read()
        if not ret:
            continue
        r = annotate(frame, marker_id)
        if r is not None and r["good"]:
            for k in keys:
                acc[k].append(r[k])
            aims.append(r["aim_in"])
        _show(frame, f"{label} midiendo {len(acc['yaw'])}/{n}")
    if len(acc["yaw"]) < max(5, n // 2):
        return None
    out = {k: float(np.median(v)) for k, v in acc.items()}
    out.update(aim_in=bool(np.mean(aims) >= 0.5), sy=float(np.std(acc["yaw"])),
               sp=float(np.std(acc["pitch"])), n=len(acc["yaw"]))
    if max(out["sy"], out["sp"]) > MAX_STD_DEG:
        print(f"  dispersión alta (σyaw={out['sy']:.3f}°, σpitch={out['sp']:.3f}°): "
              "revisa vibración, luz o foco")
    return out


# ==========================================
# CAPA 5: TRASLADO SEGURO (reemplaza al GOTO de la 12)
# ==========================================
def _seg_len(pts, k):
    return float(sum(np.linalg.norm(pts[j + 1] - pts[j]) for j in range(k, len(pts) - 1)))


def _dist_to_polyline(p, pts):
    if len(pts) == 1:
        return float(np.linalg.norm(p - pts[0]))
    best = np.inf
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        L2 = float(ab @ ab)
        s = 0.0 if L2 < 1e-12 else float(np.clip((p - a) @ ab / L2, 0.0, 1.0))
        best = min(best, float(np.linalg.norm(p - (a + s * ab))))
    return best


def follow_path(mount, cap, axes, waypoints, text, tol=None, rate=None, min_rate=None, min_step=0.05, quiet=False):
    """Recorre puntos en coordenadas de ENCODER con comandos P a MOVE_RATE. PARADA si se sale del
    pasillo, se aleja, no avanza, va demasiado rápido o sale de la caja de la ruta.
    tol/rate/min_rate: solo para la aproximación fina del paso 2 (por defecto, los de la 16).
    (34) min_step: puntos más cercanos que esto se ignoran (los pasos de seguir usan menos); quiet: sin mensajes."""
    tol = MOVE_TOL_DEG if tol is None else tol
    rate = MOVE_RATE if rate is None else rate
    min_rate = MOVE_MIN_RATE if min_rate is None else min_rate
    pos = axes.read()
    pts = [pos.copy()]
    for w in waypoints:
        w = np.asarray(w, float)
        if np.linalg.norm(w - pts[-1]) > min_step:
            pts.append(w)
    if len(pts) == 1 or (len(pts) == 2 and np.max(np.abs(pts[-1] - pos)) <= tol):
        return
    total = _seg_len(pts, 0)
    allp = np.array(pts)
    set_envelope(allp.min(axis=0) - CORRIDOR_DEG, allp.max(axis=0) + CORRIDOR_DEG, text)
    timeout = 20.0 + 3.0 * total / max(min(rate, P_RATE_MAX_DEG_S) * 0.5, 0.1)
    if not quiet:
        print(f"    {text}: {len(pts) - 1} tramos, {total:.1f}° de recorrido")
    k = 1
    t0 = time.time()
    best_rem, t_prog = np.inf, t0
    prev, prev_t, prev_cmd = pos, t0, 0.0
    prev_v = np.zeros(2)
    v_meas = []
    try:
        while True:
            wd_check(mount)
            pos = axes.read()
            now = time.time()
            dev = _dist_to_polyline(pos, pts)
            if dev > CORRIDOR_DEG:
                emergency_stop(mount)
                raise UnsafePosition(f"PARADA: {text}: la montura se salió {dev:.1f}° del camino")
            while k < len(pts) - 1 and np.linalg.norm(pts[k] - pos) < LOOKAHEAD_DEG:
                k += 1
            d = pts[k] - pos
            dist = float(np.linalg.norm(d))
            rem = dist + _seg_len(pts, k)
            if k == len(pts) - 1 and np.max(np.abs(d)) <= tol:
                break
            if rem < best_rem - 0.05:
                best_rem, t_prog = rem, now
            elif rem > best_rem + AWAY_ABORT_DEG:
                emergency_stop(mount)
                raise UnsafePosition(f"PARADA: {text}: se ALEJA del destino ({rem:.1f}° > {best_rem:.1f}°)")
            elif now - t_prog > STALL_S:
                emergency_stop(mount)
                raise UnsafePosition(
                    f"PARADA: {text}: no avanza hace {STALL_S}s | pedido {np.round(prev_v, 2).tolist()}°/s "
                    f"(encoder) | alcanzó a moverse {np.round(pos - pts[0], 2).tolist()}° de {total:.1f}° "
                    f"(¿velocidad no aceptada por la montura, limitador, eje trabado o choque?)")
            if now - t0 > timeout:
                emergency_stop(mount)
                raise UnsafePosition(f"PARADA: {text}: tiempo agotado (faltan {rem:.1f}°)")
            dt = now - prev_t
            if dt > 0.05:
                vm = float(np.linalg.norm(pos - prev)) / dt
                v_meas.append(vm)
                lim = max(OVERSPEED_FACTOR * prev_cmd, prev_cmd + 1.0)
                if vm > lim and now - t0 > 0.5:
                    emergency_stop(mount)
                    raise UnsafePosition(f"PARADA: {text}: velocidad medida {vm:.2f}°/s > {lim:.2f}°/s")
            prev, prev_t = pos, now
            speed = min(START_RATE, rate) if now - t0 < START_S else rate
            speed = min(speed, max(min_rate, MOVE_KP * rem))
            v = np.clip(d / max(dist, 1e-6) * speed, -P_RATE_MAX_DEG_S, P_RATE_MAX_DEG_S)
            prev_v = v
            prev_cmd = max(prev_cmd * 0.5, float(np.linalg.norm(v)))
            mount.slew_enc(float(v[0]), float(v[1]))
            pump(cap, MOVE_POLL_S, f"{text}: faltan {rem:.1f}°")
    finally:
        mount.stop()
    pump(cap, SETTLE_S, f"{text}: detenido")
    clear_envelope()
    if v_meas and not quiet:
        print(f"    llegó en {time.time() - t0:.1f}s | velocidad máx. medida {max(v_meas):.2f}°/s")


def move_to_pose(mount, cap, axes, kin, target, text, via_pole=True):
    """Lleva la montura a la pose mecánica `target`. Con via_pole: Dec -> polo, RA -> destino,
    Dec -> destino. El RA se mueve en línea recta en [-PHI_MAX, PHI_MAX] (nunca cruza ±180°)."""
    target = np.asarray(target, float)
    cur = kin.mech(axes.read())
    same_side = np.sign(cur[1]) == np.sign(target[1]) or abs(cur[1]) < 0.5
    if via_pole and not (abs(target[0] - cur[0]) < 3.0 and same_side):
        mech_pts = [np.array([cur[0], 0.0]), np.array([target[0], 0.0]), target]
    else:
        mech_pts = [target]
    check_path([cur] + mech_pts, text)
    follow_path(mount, cap, axes, [kin.enc(m) for m in mech_pts], text)


def pose_err_to_sky(err, pose):
    """Error de pose (ejes) -> grados de CIELO locales, iguales en ambos lados del pilar:
    [0] a lo largo del giro de RA (escala sin|dm| cerca del polo), [1] alejándose del polo."""
    s = 1.0 if pose[1] >= 0 else -1.0
    return np.array([s * err[0] * max(np.sin(np.radians(abs(pose[1]))), 0.3), s * err[1]])


def sky_to_pose_err(e, pose):
    s = 1.0 if pose[1] >= 0 else -1.0
    return np.array([s * e[0] / max(np.sin(np.radians(abs(pose[1]))), 0.3), s * e[1]])


# ==========================================
# MODELO DE APUNTAMIENTO (21)
# ==========================================
# Pose MEDIDA m (encoders, desde HOME) -> pose VERDADERA m + índice[sesión] -> dirección del plato con
# NP (eje Dec inclinado NP respecto de la perpendicular al eje RA) y MA/ME (eje polar girado en azimut /
# inclinado en elevación). Es el mismo modelo de analisis_modelo_apuntamiento.py (02-12-2026).
def _rot(k, v, a):
    """Rodrigues: gira v en `a` radianes alrededor del eje k."""
    k = k / np.linalg.norm(k)
    return v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * np.dot(k, v) * (1 - np.cos(a))


def _eq_to_enu(v, ma=0.0, me=0.0):
    """Vector ecuatorial (x: HA=0,Dec=0 | y: -sin HA | z: sin Dec) -> ENU, con la alineación polar."""
    d = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
    h = np.degrees(np.arctan2(-v[1], v[0]))
    out = hadec_to_enu(h, d)
    if me:
        out = _rot(np.array([1.0, 0.0, 0.0]), out, np.radians(me))
    if ma:
        out = _rot(np.array([0.0, 0.0, 1.0]), out, np.radians(ma))
    return out


def dish_dir(pose, NP=0.0, MA=0.0, ME=0.0):
    """Dirección (ENU) del eje del plato para la pose VERDADERA (phi, dm). Con NP=MA=ME=0 coincide
    con pose_info / mech_to_hadec."""
    phi, dm = float(pose[0]), float(pose[1])
    p = np.array([0.0, 0.0, POLE])
    w = _rot(np.array([0.0, 1.0, 0.0]), np.array([1.0, 0.0, 0.0]), np.radians(NP))   # eje Dec
    b0 = p - np.dot(p, w) * w
    b0 /= np.linalg.norm(b0)
    b = _rot(w, b0, POLE * np.radians(dm))
    b = _rot(np.array([0.0, 0.0, 1.0]), b, -np.radians(phi))                     # HA += phi
    return _eq_to_enu(b, MA, ME)


def azel_vec(az, el):
    A, E = np.radians(az), np.radians(el)
    return np.array([np.cos(E) * np.sin(A), np.cos(E) * np.cos(A), np.sin(E)])


def dir_err_deg(b, d):
    """Error de la dirección b respecto de d [grados]: (horizontal hacia el este, vertical hacia arriba)."""
    east = np.cross([0.0, 0.0, 1.0], d)
    east /= np.linalg.norm(east)
    up = np.cross(d, east)
    return np.degrees(np.array([np.dot(b - d, east), np.dot(b - d, up)]))


def pose_sep_deg(a, b):
    """Ángulo [°] entre las direcciones (modelo nominal) de dos poses."""
    return float(np.degrees(np.arccos(np.clip(dish_dir(a) @ dish_dir(b), -1, 1))))


def marker_azel(mid, entry=None):
    """Az/El del marcador: los de MARKERS (fuente de verdad); si el id ya no está, los guardados."""
    if mid in MARKERS:
        return MARKERS[mid][1], MARKERS[mid][2]
    return entry["az_real"], entry["el_real"]


def _least_squares(f, x0, iters=60):
    """Gauss-Newton amortiguado con Jacobiano numérico (sin scipy)."""
    x = np.array(x0, float)
    lam = 1e-3
    r = f(x)
    for _ in range(iters):
        J = np.empty((r.size, x.size))
        for i in range(x.size):
            dx = np.zeros_like(x)
            dx[i] = 1e-5
            J[:, i] = (f(x + dx) - r) / 1e-5
        A = J.T @ J
        step = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -J.T @ r)
        r_new = f(x + step)
        if np.sum(r_new ** 2) < np.sum(r ** 2):
            x, r, lam = x + step, r_new, lam * 0.3
            if np.max(np.abs(step)) < 1e-7:
                break
        else:
            lam *= 10
    return x, r


def session_label():
    """Sesión de esta corrida. (33) main() la resuelve al partir (resolve_session -> SES_INFO['nombre']); sin resolver,
    "actual"/"auto" = la fecha."""
    if SES_INFO.get("nombre"):
        return SES_INFO["nombre"]
    return datetime.now().strftime("%Y-%m-%d") if SESION in (None, "", "auto", "actual") else str(SESION)


def fit_pointing(poses, terms=MODEL_TERMS, fixed=None):
    """Ajuste por mínimos cuadrados. poses = entradas de datos_apuntamiento.json (convergidas).
    Parámetros: índice (RA, Dec) por sesión + `terms` (si fixed=None). Con fixed={NP:..,..} los términos
    quedan fijos y solo se ajustan los índices. Devuelve dict(g, idx, resid, rms, max)."""
    ses = sorted({p["sesion"] for p in poses})
    k = 2 * len(ses)
    terms = () if fixed is not None else tuple(terms)
    fixed = dict(fixed or {})
    dirs = [azel_vec(*marker_azel(p["id"], p)) for p in poses]
    si = [ses.index(p["sesion"]) for p in poses]
    P = [np.array(p["pose"], float) for p in poses]

    def f(x):
        c = x[:k].reshape(-1, 2)
        g = dict(fixed, **dict(zip(terms, x[k:])))
        return np.concatenate([dir_err_deg(dish_dir(P[i] + c[si[i]], **g), dirs[i]) for i in range(len(P))])

    x, r = _least_squares(f, np.zeros(k + len(terms)))
    err = np.hypot(*r.reshape(-1, 2).T)
    g = dict(NP=0.0, MA=0.0, ME=0.0)
    g.update(fixed)
    g.update({t: float(v) for t, v in zip(terms, x[k:])})
    return dict(g={t: float(v) for t, v in g.items()},
                idx={s: [float(v) for v in x[2 * i:2 * i + 2]] for i, s in enumerate(ses)},
                resid=[float(e) for e in err], rms=float(np.sqrt(np.mean(err ** 2))) if len(err) else 0.0,
                max=float(err.max()) if len(err) else 0.0, n=len(poses), terms=list(terms))


class PointingModel:
    """Modelo en uso durante la corrida: términos globales fijos + índice de la sesión actual."""

    def __init__(self, g=None, idx=None, sesion=None, prior=None):
        self.g = dict(NP=0.0, MA=0.0, ME=0.0)
        self.g.update(g or {})
        self.sesion = sesion or session_label()
        self.idx = {s: np.array(v, float) for s, v in (idx or {}).items()}
        self.prior = np.zeros(2) if prior is None else np.array(prior, float)
        self.fitted = bool(g)                  # False: términos desconocidos (en cero)
        self.last_ok = True

    def index(self):
        return self.idx.get(self.sesion, self.prior)

    def direction(self, pose_meas):
        return dish_dir(np.asarray(pose_meas, float) + self.index(), **self.g)

    def plan(self, nominal, az, el, verbose=True):
        """Pose MEDIDA que apunta el plato a (az, el), en el mismo lado del pilar que `nominal`.
        Newton sobre el modelo; la corrección (en grados de cielo) se recorta a MODEL_MAX_CORR_DEG.
        Devuelve (pose, corrección_en_grados). self.last_ok = False si no encontró la pose (devuelve la nominal)."""
        nominal = np.asarray(nominal, float)
        self.last_ok = True
        d = azel_vec(az, el)
        m = nominal - self.index()
        for _ in range(30):
            r = dir_err_deg(self.direction(m), d)
            if np.max(np.abs(r)) < 1e-4:
                break
            J = np.empty((2, 2))
            for i in range(2):
                dm = np.zeros(2)
                dm[i] = 1e-4
                J[:, i] = (dir_err_deg(self.direction(m + dm), d) - r) / 1e-4
            try:
                step = np.linalg.solve(J, -r)
            except np.linalg.LinAlgError:
                self.last_ok = False
                return nominal, 0.0
            m = m + np.clip(step, -10.0, 10.0)
        if np.max(np.abs(dir_err_deg(self.direction(m), d))) > 0.01 or np.sign(m[1]) != np.sign(nominal[1]):
            if verbose:
                print("    ⚠ el modelo no encontró la pose (cerca del polo o cambio de lado): se usa la nominal")
            self.last_ok = False
            return nominal, 0.0
        corr = pose_sep_deg(m, nominal)
        if corr > MODEL_MAX_CORR_DEG:
            if verbose:
                print(f"    ⚠ corrección del modelo {corr:.1f}° > MODEL_MAX_CORR_DEG ({MODEL_MAX_CORR_DEG}°): se recorta")
            m = nominal + (m - nominal) * MODEL_MAX_CORR_DEG / corr
            corr = pose_sep_deg(m, nominal)
        return m, corr

    def refit_session(self, poses):
        """Reajusta SOLO el índice de la sesión actual (términos fijos) con sus poses convergidas."""
        mine = [p for p in poses if p["sesion"] == self.sesion and p.get("converged")]
        if not self.fitted:
            # Sin NP conocido, un marcador a Dec alta (SUR, Dec -61°) mete en el índice el error de NP de ese
            # lado del pilar (∝ tan Dec) y empeora a los demás. Solo marcadores cerca del ecuador celeste.
            mine = [p for p in mine if abs(mech_to_hadec(*p["pose"])[1]) < MODEL_INDEX_DEC_MAX_DEG]
        if not mine:
            return None
        fit = fit_pointing(mine, fixed=self.g)
        self.idx[self.sesion] = np.array(fit["idx"][self.sesion], float)
        return fit

    def describe(self):
        c = self.index()
        src = "medido en esta sesión" if self.sesion in self.idx else "a priori (promedio de sesiones anteriores)"
        return (f"modelo NP={self.g['NP']:+.2f}° MA={self.g['MA']:+.2f}° ME={self.g['ME']:+.2f}° | cero de los ejes "
                f"(índice) de la sesión {self.sesion}: RA {c[0]:+.2f}° Dec {c[1]:+.2f}° ({src})")


# ---- datos acumulados (datos_apuntamiento.json): solo se AGREGA, nunca se borra ----
def _data_entry(sesion, corrida, rec, fuente, par=None):
    pose = [float(v) for v in rec["pose_dish_on_marker"]]
    e = dict(sesion=sesion, corrida=corrida, id=int(rec["id"]), name=rec["name"],
             lado="este" if pose_info(np.array(pose))["cw_east"] else "oeste",
             pose=pose, az_real=rec.get("az_real"), el_real=rec.get("el_real"),
             converged=bool(rec.get("converged")), utc=rec.get("utc"), fuente=fuente)
    if par:
        e["paralaje"] = par                     # (28) paralaje con que se centró (para comparar calibraciones)
    return e


DATA_STATE = {"file": None}


def load_data():
    """Lee DATA_FILE. La primera vez lo siembra con las corridas anteriores (SEED_FILES)."""
    DATA_STATE["file"] = DATA_FILE
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as fp:
                return json.load(fp)
        except (OSError, ValueError) as e:
            alt = DATA_FILE.replace(".json", f"_{utc_now():%Y%m%dT%H%M%S}.json")
            print(f"⚠ No se pudo leer {DATA_FILE} ({e}). NO se toca; las poses nuevas van a {alt}.")
            DATA_STATE["file"] = alt
            return dict(poses=[])
    poses, seen = [], set()
    for ses, f in SEED_FILES:
        d = load_json(f)
        if not d:
            continue
        for rec in d.get("markers", {}).values():
            if not rec.get("pose_dish_on_marker") or "id" not in rec:
                continue
            key = (int(rec["id"]), rec.get("utc"))
            if key in seen:                            # el mismo registro en dos archivos (copias)
                print(f"  {os.path.basename(f)}: {rec['name']} ({rec.get('utc')}) repetido; no se duplica.")
                continue
            seen.add(key)
            poses.append(_data_entry(ses, os.path.basename(f), rec, f"sembrado de {os.path.basename(f)}"))
    for ses, run, mid, name, pose, az, el, utc in SEED_POSES:
        poses.append(_data_entry(ses, run, dict(id=mid, name=name, pose_dish_on_marker=list(pose), az_real=az,
                                                el_real=el, converged=True, utc=utc),
                                 "reconstruida del historial de offsets_montura.json"))
    data = dict(convention="pose = (giro eje RA, giro eje Dec) MEDIDOS con los encoders desde HOME (posición "
                           "índice) con el PLATO centrado en el marcador [°]. sesion = un encendido de la montura. "
                           "Az/El del marcador: se usan los de MARKERS del programa (az_real/el_real = los de ese "
                           "momento, solo referencia).",
                poses=poses)
    if poses:
        print(f"{DATA_FILE}: se crea con {len(poses)} poses de corridas anteriores "
              f"({', '.join(sorted({p['corrida'] for p in poses}))}).")
    _write_data(data)
    return data


def _write_data(data):
    path = DATA_STATE["file"] or DATA_FILE
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fp:
        json.dump(data, fp, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def append_data(data, entry):
    data.setdefault("poses", []).append(entry)
    _write_data(data)


def converged_poses(data):
    return [p for p in data.get("poses", []) if p.get("converged")]


def build_pointing_model(data):
    """Modelo para PLANIFICAR esta corrida: términos globales ajustados con todos los datos (o los de
    MODEL_FILE, o cero) e índice de la sesión (si ya hay poses de hoy) o a priori."""
    poses = converged_poses(data)
    ses = session_label()
    g, idx, how = None, {}, ""
    if len(poses) >= MODEL_MIN_POSES_FIT:
        fit = fit_pointing(poses)
        g, idx = fit["g"], fit["idx"]
        how = f"ajustado con {fit['n']} poses ({len(idx)} sesiones), RMS {fit['rms']:.2f}°"
    else:
        old = load_json(MODEL_FILE)
        if old and old.get("terms"):
            g, idx = old["terms"], old.get("index_by_session", {})
            how = f"de {MODEL_FILE}"
        if poses:                                       # pocas poses: al menos el índice de las sesiones
            idx = fit_pointing(poses, fixed=g or {})["idx"]
    if g is None:
        g, how = {}, "sin datos suficientes: términos en cero (como la 19)"
    others = [v for s, v in idx.items() if s != ses]
    prior = np.mean(others, axis=0) if others else np.zeros(2)
    pm = PointingModel(g, {s: v for s, v in idx.items() if s == ses}, ses, prior)
    print(f"Modelo de apuntamiento ({how}):\n  {pm.describe()}")
    return pm


def save_model(fit, fit_idx_only):
    out = dict(utc=utc_now().isoformat(timespec="seconds"),
               terms=fit["g"], index_by_session=fit["idx"],
               rms_deg=fit["rms"], max_deg=fit["max"], n_poses=fit["n"],
               rms_solo_indices_deg=fit_idx_only["rms"],
               convention="pose VERDADERA = pose medida (encoders desde HOME) + index_by_session[sesión]; "
                          "dirección del plato = dish_dir(pose verdadera, NP, MA, ME) de Prueba21M. Para "
                          "apuntar: pose_para_apuntar(az, el). El índice cambia en cada encendido: hay que "
                          "medir al menos un marcador en la sesión.",
               data_file=DATA_STATE["file"] or DATA_FILE)
    with open(MODEL_FILE, "w", encoding="utf-8") as fp:
        json.dump(out, fp, indent=2)
    return out


def report_model(data, records, sesion):
    """Al final de la corrida: ajuste completo, comparación con y sin modelo, y MODEL_FILE."""
    poses = converged_poses(data)
    if len(poses) < MODEL_MIN_POSES_FIT:
        print(f"\nModelo: solo {len(poses)} mediciones (mínimo {MODEL_MIN_POSES_FIT}); no se reajusta.")
        return None
    fit = fit_pointing(poses)
    f0 = fit_pointing(poses, terms=())
    old = load_json(MODEL_FILE)
    print(f"\n=== MODELO DE APUNTAMIENTO (ajustado con {fit['n']} mediciones de {len(fit['idx'])} sesiones) ===")
    print("  Qué es: con los encoders se sabe cuánto giró cada eje; el modelo dice hacia dónde apunta el plato con ese giro.")
    print("    Cero de los ejes (índice): cuánto quedó corrida la posición índice al encender (distinto en cada sesión).")
    print("    NP: los dos ejes no son exactamente perpendiculares (el error cambia de signo según el lado del pilar).")
    print("    MA / ME: el eje polar no apunta exactamente al polo (MA = girado en azimut, ME = en elevación).")
    print(f"  Términos: " + "  ".join(f"{t}={v:+.2f}°" for t, v in fit["g"].items()))
    print(f"  Qué tan bien explica las mediciones (diferencia entre lo medido y lo que predice):")
    print(f"    solo con el cero de cada sesión : RMS {f0['rms']:.2f}°  máx {f0['max']:.2f}°")
    print(f"    con el modelo completo          : RMS {fit['rms']:.2f}°  máx {fit['max']:.2f}°")
    print("  Cero de los ejes por sesión (RA, Dec): "
          + "  ".join(f"{s_}=({v[0]:+.2f}, {v[1]:+.2f})" for s_, v in list(fit["idx"].items())[-4:])
          + ("  (últimas 4)" if len(fit["idx"]) > 4 else ""))
    if old and old.get("terms"):
        ch = max(abs(fit["g"][t] - old["terms"].get(t, 0.0)) for t in fit["g"])
        if ch > MODEL_WARN_CHANGE_DEG:
            print(f"  ⚠ Los términos cambiaron {ch:.1f}° respecto del ajuste anterior ({old.get('utc')}): ¿se movió "
                  "el trípode o la montura? Revisa antes de usar el modelo para apuntar.")
    print(f"  Esta corrida (sesión {sesion}), error de apuntamiento en cada marcador (grados de cielo):")
    print(f"    {'marcador':12s} {'sin modelo':>11s} {'con modelo':>11s} {'después':>9s}")
    for r in records.values():
        e = next((err for p, err in zip(poses, fit["resid"])
                  if p["sesion"] == sesion and p["utc"] == r["utc"] and p["id"] == r["id"]), None)
        print(f"    {r.get('label', r['name']):12s} {r['nominal_err_deg']:10.2f}° {r['pred_err_deg']:10.2f}° "
              + (f"{e:8.2f}°" if e is not None else "  (no se centró)"))
    print("    sin modelo = solo encoders | con modelo = lo que predijo ANTES de medir ese marcador (es el error con que")
    print("    se apuntaría a una fuente) | después = lo que queda con el modelo reajustado incluyendo esta medición")
    save_model(fit, f0)
    print(f"  Guardado en {MODEL_FILE}. Las mediciones están en {DATA_STATE['file'] or DATA_FILE}.")
    return fit


# ---------- (28) ¿CUÁNTO SE DESCALIBRÓ DESDE LA ÚLTIMA CALIBRACIÓN? ----------
def _pkey(p):
    """Mismo marcador y mismo lado del pilar (SUR-ESTE y SUR-OESTE son distintos)."""
    return int(p["id"]), p.get("lado")


def _pkey_label(k):
    mid, lado = k
    name = MARKERS[mid][0] if mid in MARKERS else str(mid)
    return f"{name}-{lado.upper()}" if mid == 3 and lado else name


def _parse_utc(u):
    try:
        t = datetime.fromisoformat(str(u))
        return t if t.tzinfo else t.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _fmt_dt(seconds):
    h = seconds / 3600.0
    return f"{h * 60:.0f} min" if h < 1 else (f"{h:.1f} h" if h < 48 else f"{h / 24:.1f} días")


def find_reference_run(data, exclude_run=None):
    """Corrida de referencia: VERIF_REF_CORRIDA, o la última corrida 'calibrar' con al menos VERIF_REF_MIN_POSES
    poses convergidas (sin contar exclude_run). Devuelve (corrida, poses convergidas) o (None, [])."""
    runs = {}
    for p in converged_poses(data):
        if p.get("corrida") == exclude_run:
            continue
        if VERIF_REF_CORRIDA is None and "calibrar" not in str(p.get("fuente", "")):
            continue
        runs.setdefault(p["corrida"], []).append(p)
    if VERIF_REF_CORRIDA is not None:
        return (VERIF_REF_CORRIDA, runs[VERIF_REF_CORRIDA]) if VERIF_REF_CORRIDA in runs else (None, [])
    ok = [(max(str(p.get("utc") or "") for p in ps), r, ps) for r, ps in runs.items() if len(ps) >= VERIF_REF_MIN_POSES]
    if not ok:
        return None, []
    _, r, ps = max(ok)
    return r, ps


def _latest_by_key(poses):
    out = {}
    for p in sorted(poses, key=lambda q: str(q.get("utc") or "")):
        out[_pkey(p)] = p
    return out


def _der_arriba(b, d):
    """Dirección b respecto de d [°]: (a la DERECHA mirando desde atrás del plato = +Az, hacia ARRIBA)."""
    e = dir_err_deg(b, d)                 # dir_err_deg da (hacia la izquierda, arriba): cross(cénit, d)
    return np.array([-e[0], e[1]])


def compare_runs(ref_poses, new_poses, g):
    """Compara la pose del plato centrado en cada marcador (mismo lado del pilar) entre dos corridas.
    Índice de cada corrida ajustado con los MISMOS marcadores (términos g fijos). Devuelve un dict o None."""
    rd, nd = _latest_by_key(ref_poses), _latest_by_key(new_poses)
    keys = [k for k in nd if k in rd]
    if not keys:
        return None
    g0 = dict(NP=0.0, MA=0.0, ME=0.0)
    g0.update({k: float(v) for k, v in (g or {}).items() if k in g0})
    g = g0
    ref_c = [dict(rd[k], sesion="antes") for k in keys]
    new_c = [dict(nd[k], sesion="ahora") for k in keys]
    c_ref = np.array(fit_pointing(ref_c, fixed=g)["idx"]["antes"], float)
    c_new = np.array(fit_pointing(new_c, fixed=g)["idx"]["ahora"], float)
    rows = []
    for k in keys:
        pr, pn = np.array(rd[k]["pose"], float), np.array(nd[k]["pose"], float)
        d_now = dish_dir(pn + c_new, **g)                    # hacia el marcador (centrado ahora)
        total = _der_arriba(dish_dir(pr + c_new, **g), d_now)          # volver a la pose de la calibración anterior
        geom = _der_arriba(dish_dir(pr + c_ref, **g), d_now)           # ... con el índice ya corregido
        dpose = pn - pr
        dpose[0] = wrap180(dpose[0])
        rows.append(dict(key=k, label=_pkey_label(k), dpose=dpose, total=total, geom=geom,
                         ref=rd[k], new=nd[k]))
    tot = np.array([np.hypot(*r["total"]) for r in rows])
    geo = np.array([np.hypot(*r["geom"]) for r in rows])
    return dict(rows=rows, c_ref=c_ref, c_new=c_new, d_index=c_new - c_ref, n=len(rows), g=g,
                total_rms=float(np.sqrt(np.mean(tot ** 2))), total_max=float(tot.max()),
                geom_rms=float(np.sqrt(np.mean(geo ** 2))) if len(rows) >= 2 else None,
                geom_max=float(geo.max()) if len(rows) >= 2 else None)


def _par_changed(ref_poses, keys):
    """Avisos si el paralaje de la referencia no es el de ahora (la comparación incluiría ese cambio)."""
    msgs = []
    now = par_tag() or {}
    tagged = [p for p in ref_poses if p.get("paralaje") and _pkey(p) in keys]
    if tagged:
        for p in tagged:
            a = (p["paralaje"].get("markers") or {}).get(str(p["id"]))
            b = (now.get("markers") or {}).get(str(p["id"]))
            if (a is None) != (b is None) or (a and b and max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 0.02) or \
                    np.max(np.abs(np.subtract(p["paralaje"].get("cam_to_dish_m", [0, 0, 0]),
                                              now.get("cam_to_dish_m", [0, 0, 0])))) > 0.002:
                msgs.append(f"{_pkey_label(_pkey(p))}: el paralaje de la calibración de referencia no es el de ahora")
    else:
        t_par = _parse_utc(now.get("utc"))
        t_ref = min((_parse_utc(p.get("utc")) for p in ref_poses if _parse_utc(p.get("utc"))), default=None)
        if t_par and t_ref and t_par > t_ref:
            msgs.append(f"el paralaje actual ({now.get('utc')}) se midió DESPUÉS de la calibración de referencia")
    return msgs


def report_descalibracion(data, new_run, g, modo, records=None, ref=None):
    """(28) Informe: cuánto cambió la montura respecto de la calibración de referencia. Lo agrega a VERIF_FILE."""
    ref_run, ref_poses = ref if ref is not None else find_reference_run(data, exclude_run=new_run)
    new_poses = [p for p in converged_poses(data) if p.get("corrida") == new_run]
    print("\n=== ¿CUÁNTO SE DESCALIBRÓ DESDE LA CALIBRACIÓN ANTERIOR? ===")
    print("  Se comparan las posiciones de los ejes con el plato centrado en los mismos marcadores, antes y ahora.")
    print("  La diferencia se separa en dos partes:")
    print("    CERO DE LOS EJES (índice): todos los marcadores corridos lo mismo en un eje. Pasa al apagar y encender, o")
    print("      si resbala un embrague. Se corrige solo midiendo un marcador (calibrar o el índice que mide seguir).")
    print("    CAMBIO FÍSICO: lo que queda después de corregir el cero (trípode movido, nivel, cámara, holguras).")
    print("      Medir un marcador NO lo corrige: si es grande hay que revisar la montura y calibrar.")
    if ref_run is None:
        print("  No hay una calibración anterior con la que comparar.")
        return None
    if not new_poses:
        print("  Ningún marcador convergió en esta corrida: no hay nada que comparar.")
        return None
    cmp_ = compare_runs(ref_poses, new_poses, g)
    t_ref = max((_parse_utc(p.get("utc")) for p in ref_poses if _parse_utc(p.get("utc"))), default=None)
    t_new = max((_parse_utc(p.get("utc")) for p in new_poses if _parse_utc(p.get("utc"))), default=None)
    ses_ref = sorted({p["sesion"] for p in ref_poses})
    ses_new = sorted({p["sesion"] for p in new_poses})
    same = ses_ref == ses_new
    print(f"  Referencia: corrida {ref_run} | sesión {', '.join(ses_ref)}"
          + (f" | hace {_fmt_dt((t_new - t_ref).total_seconds())}" if t_ref and t_new else ""))
    print(f"  Ahora     : corrida {new_run} | sesión {', '.join(ses_new)} "
          f"({'MISMA sesión: no se apagó' if same else 'OTRA sesión (otro nombre): se supone que se apagó y encendió'})")
    if cmp_ is None:
        print("  ⚠ No hay marcadores en común (mismo marcador y mismo lado del pilar) con la referencia.")
        return None
    for m in _par_changed(ref_poses, {r["key"] for r in cmp_["rows"]}):
        print(f"  ⚠ {m}: la comparación INCLUYE el cambio de paralaje (no es solo la montura).")
    by_key = {}
    for r in (records or {}).values():
        by_key[(int(r["id"]), r.get("lado"))] = r
    print("  Por marcador. Grados de cielo; (derecha, arriba) = hacia dónde quedaría corrido el plato, mirando desde")
    print("  atrás del plato:")
    print(f"  {'marcador':11s} {'giro de ejes (RA, Dec)':>22s} | {'SIN RECALIBRAR':>34s} | "
          f"{'CAMBIO FÍSICO':>30s}" + (" | al llegar (cámara)" if modo == "verificar" else ""))
    for r in cmp_["rows"]:
        t, gm = r["total"], r["geom"]
        line = (f"  {r['label']:11s} ({r['dpose'][0]:+7.3f}°, {r['dpose'][1]:+7.3f}°) | "
                f"{np.hypot(*t):6.2f}°  ({t[0]:+6.2f}°, {t[1]:+6.2f}°)       | "
                + (f"{np.hypot(*gm):6.2f}°  ({gm[0]:+6.2f}°, {gm[1]:+6.2f}°)" if cmp_["n"] >= 2 else f"{'—':>30s}"))
        if modo == "verificar":
            rec = by_key.get(r["key"])
            el = rec.get("err_llegada") if rec else None
            line += (f" | {np.hypot(*el):5.2f}°" if el else " | (hubo que buscarlo)")
        print(line)
    di = cmp_["d_index"]
    print("    giro de ejes = cuánto distinto tuvieron que girar los ejes (encoders) para centrar el marcador")
    print("    SIN RECALIBRAR = dónde quedaría el plato si se apunta con la calibración anterior, sin medir nada")
    print("    CAMBIO FÍSICO = lo mismo, pero con el cero de los ejes ya corregido")
    print(f"  CERO DE LOS EJES (ahora − antes): RA {di[0]:+.3f}°  Dec {di[1]:+.3f}°  "
          f"(antes ({cmp_['c_ref'][0]:+.2f}, {cmp_['c_ref'][1]:+.2f})°, ahora ({cmp_['c_new'][0]:+.2f}, {cmp_['c_new'][1]:+.2f})°)")
    print(f"  SIN RECALIBRAR : RMS {cmp_['total_rms']:.2f}°  máx {cmp_['total_max']:.2f}°")
    verdict = []
    if cmp_["geom_rms"] is None:
        print("  CAMBIO FÍSICO  : no se puede separar del cero de los ejes con un solo marcador en común.")
        verdict.append("SIN SEPARAR (un solo marcador en común)")
    else:
        print(f"  CAMBIO FÍSICO  : RMS {cmp_['geom_rms']:.2f}°  máx {cmp_['geom_max']:.2f}°  ({cmp_['n']} marcadores en común)")
        if cmp_["geom_rms"] <= VERIF_OK_DEG:
            verdict.append(f"SIN CAMBIO FÍSICO apreciable (≤ {VERIF_OK_DEG}°: es lo que varía al centrar el mismo marcador "
                           "dos veces)")
        elif cmp_["geom_rms"] <= VERIF_RECAL_DEG:
            verdict.append(f"CAMBIO FÍSICO LEVE ({cmp_['geom_rms']:.2f}°): el modelo sirve, pero conviene calibrar")
        else:
            verdict.append(f"CAMBIO FÍSICO GRANDE ({cmp_['geom_rms']:.2f}° > {VERIF_RECAL_DEG}°): revisa el trípode "
                           "(nivel, patas), los embragues y la fijación de la cámara, y CALIBRA antes de seguir una fuente")
    if same:
        if np.max(np.abs(di)) > VERIF_INDEX_SAME_DEG:
            verdict.append(f"CERO DE LOS EJES CORRIDO {np.max(np.abs(di)):.2f}° SIN APAGAR: ¿resbaló un embrague o se movió "
                           "un eje a mano? Calibra (o al menos mide un marcador) antes de apuntar")
        else:
            verdict.append("cero de los ejes sin cambio (misma sesión)")
    else:
        verdict.append("cero de los ejes distinto por el nuevo encendido (normal): calibrar lo mide en esta sesión")
    if modo == "verificar":
        print("  al llegar = error del plato medido con la cámara al llegar adonde dice el modelo con la calibración\n"
              "    anterior, antes de centrar: es el error con que se apuntaría a una fuente. SIN RECALIBRAR y CAMBIO\n"
              "    FÍSICO miden solo cuánto CAMBIÓ la montura desde esa calibración.")
    for v in verdict:
        print(f"  ➜ {v}")
    out = dict(utc=utc_now().isoformat(timespec="seconds"), modo=modo, corrida=new_run, sesion=ses_new,
               referencia=dict(corrida=ref_run, sesion=ses_ref, utc=None if t_ref is None else t_ref.isoformat()),
               misma_sesion=same, terminos=cmp_["g"],
               indice_antes=cmp_["c_ref"].tolist(), indice_ahora=cmp_["c_new"].tolist(),
               cambio_indice=di.tolist(), total_rms_deg=cmp_["total_rms"], total_max_deg=cmp_["total_max"],
               geometria_rms_deg=cmp_["geom_rms"], geometria_max_deg=cmp_["geom_max"], veredicto=verdict,
               marcadores=[dict(marcador=r["label"], dpose=r["dpose"].tolist(), total_der_arriba=r["total"].tolist(),
                                geometria_der_arriba=r["geom"].tolist(), pose_antes=r["ref"]["pose"],
                                pose_ahora=r["new"]["pose"],
                                err_llegada=(by_key.get(r["key"]) or {}).get("err_llegada"))
                           for r in cmp_["rows"]])
    hist = []
    if os.path.exists(VERIF_FILE):
        try:
            with open(VERIF_FILE, encoding="utf-8") as fp:
                hist = json.load(fp)
        except (OSError, ValueError) as e:
            alt = VERIF_FILE.replace(".json", f"_{utc_now():%Y%m%dT%H%M%S}.json")
            print(f"  ⚠ No se pudo leer {VERIF_FILE} ({e}): no se toca; este informe va a {alt}.")
            globals()["VERIF_FILE"] = alt
    hist = hist if isinstance(hist, list) else []
    hist.append(out)
    try:
        with open(VERIF_FILE, "w", encoding="utf-8") as fp:
            json.dump(hist, fp, indent=1, ensure_ascii=False)
        print(f"  Informe agregado a {VERIF_FILE}.")
    except OSError as e:
        print(f"  ⚠ No se pudo escribir {VERIF_FILE}: {e}")
    return out


def pose_para_apuntar(az, el, side="auto", model_file=None, sesion=None):
    """Pose MEDIDA (encoders) para apuntar el plato a (az, el) con el modelo guardado. Para usar con
    move_to_pose (capas de seguridad), NUNCA con un GOTO del control de mano. Necesita el índice de
    la sesión actual (calibrar al menos un marcador después de encender)."""
    d = load_json(model_file or MODEL_FILE)
    if not d:
        raise ValueError(f"No hay {model_file or MODEL_FILE}: corre primero la calibración.")
    ses = sesion or session_label()
    if ses not in d["index_by_session"]:
        raise ValueError(f"La sesión {ses} no tiene índice medido: calibra al menos un marcador en esta sesión.")
    pm = PointingModel(d["terms"], d["index_by_session"], ses)
    ha, dec = azel_to_hadec(az, el)
    opts = []
    for m in hadec_to_mech(ha, dec):
        t, _ = pm.plan(m, az, el)
        p = pose_info(t)
        if pose_problem(t) is None and (side == "auto" or side == ("este" if p["cw_east"] else "oeste")):
            opts.append((p["cw_el"], t))
    if not opts:
        raise ValueError(f"No hay pose segura para Az={az} El={el} (lado {side}).")
    return min(opts, key=lambda o: o[0])[1]


def plan_marker(mid, cur_mech, learned, verbose=True, side_req=None, pm=None):
    """Pose mecánica para apuntar el plato al marcador: la de contrapeso más bajo (o el lado elegido).
    `learned` = corrección en grados de cielo locales (ver pose_err_to_sky), si no hay modelo.
    `pm` (21) = PointingModel: la pose sale del modelo de apuntamiento (índice de la sesión + NP/MA/ME).
    `side_req` (21) = "este" | "oeste" fuerza el lado del contrapeso (SUR por los dos lados)."""
    name, az, el = MARKERS[mid]
    ha, dec = azel_to_hadec(az, el)
    pref = side_req if side_req in ("este", "oeste") else CW_SIDE.get(mid, "auto")
    opts, hc_out = [], False
    for m in hadec_to_mech(ha, dec):
        side = "este" if pose_info(m)["cw_east"] else "oeste"
        corr = None
        if pm is not None:
            t, corr = pm.plan(m, az, el)
        else:
            t = m + sky_to_pose_err(learned, m)
        p = pose_info(t)
        why = pose_problem(t) or hc_problem(t)
        if why and not pose_problem(t) and (pref == "auto" or pref == side):
            hc_out = True                  # (33) la única razón es el límite de RA del control de mano
        if verbose:
            print(f"    opción RA-eje={t[0]:+.1f}° Dec-eje={t[1]:+.1f}° | contrapeso {p['cw_el']:+.1f}° ({side})"
                  + (f" | modelo corrige {corr:.1f}°" if corr is not None else "")
                  + (f" | DESCARTADA: {why}" if why else ""))
        if why is None and (pref == "auto" or pref == side):
            opts.append((t, p, side))
    if not opts:
        if hc_out:
            raise ValueError(f"{name}: la pose queda más allá del límite de RA del control de mano (giro de RA "
                             f"±{90.0 + HC_RA_LIMIT_DEG:.0f}°; se planifica hasta ±{hc_ra_max():.0f}°): ahí el control de "
                             "mano frenaría el eje RA ('slew limit'). Suele pasar con SUR-OESTE cuando el índice de RA de "
                             "la sesión es grande: realinea las marcas de RA o amplía los límites de RA del control de "
                             "mano (y HC_RA_LIMIT_DEG).")
        raise ValueError(f"{name}: no hay pose segura (CW_SIDE={pref!r}).")
    lowest = min(o[1]["cw_el"] for o in opts)
    close = [o for o in opts if o[1]["cw_el"] <= lowest + 5.0]
    if len(close) > 1:
        tie = [o for o in close if o[2] == CW_SIDE_TIE]
        close = tie or sorted(close, key=lambda o: abs(o[0][0] - cur_mech[0]))
    t, p, side = close[0]
    if verbose:
        print(f"  {name}: pose elegida RA-eje={t[0]:+.2f}° Dec-eje={t[1]:+.2f}° "
              f"(contrapeso {p['cw_el']:+.0f}° hacia el {side})")
    return t


def search_marker(mount, cap, axes, kin, mid, center):
    """Búsqueda SEGURA alrededor de la pose (reemplaza a la de la 12, que hacía un GOTO por punto)."""
    if not SEARCH_ENABLED:
        return False
    print("  Marcador no visible: buscando alrededor...")
    rho = max(np.sin(np.radians(abs(center[1]))), 0.3)
    for r in SEARCH_RINGS:
        for ang in range(0, 360, 45):
            q = center + np.array([r * np.cos(np.radians(ang)) / rho, r * np.sin(np.radians(ang))])
            if pose_problem(q) or hc_problem(q):          # (33) tampoco más allá del límite del control de mano
                continue
            try:
                move_to_pose(mount, cap, axes, kin, q, "búsqueda", via_pole=False)
            except ValueError:
                continue
            if quick_detect(cap, mid):
                print(f"  Encontrado a ({q[0] - center[0]:+.1f}°, {q[1] - center[1]:+.1f}°) de la pose calculada")
                return True
    return False


# ==========================================
# CHEQUEO INICIAL DE EJES (cerca de HOME; solo si no hay AXES_CACHE)
# ==========================================
def load_axes_cache():
    if not os.path.exists(AXES_CACHE):
        return None
    try:
        with open(AXES_CACHE) as fp:
            c = json.load(fp)
        if c.get("metodo") != AXES_METHOD:
            print(f"  {AXES_CACHE} es de otro método (con el control de mano): se ignora y se mide de nuevo.")
            return None
        return list(map(int, c["p_enc"])), list(map(float, c["s"]))
    except (OSError, ValueError, KeyError):
        return None


def stable_report(mount, cap, text):
    """HA/Dec reportados cuando dejan de cambiar (el control de mano tarda en actualizarlos)."""
    cap = cap if cap is not None else CTX.get("cap")
    pump(cap, REPORT_WAIT_S, text)
    t0 = time.time()
    prev = mount.get_hadec()
    while True:
        pump(cap, 0.5, text)
        cur = mount.get_hadec()
        if abs(wrap180(cur[0] - prev[0])) < REPORT_STABLE_DEG and abs(cur[1] - prev[1]) < REPORT_STABLE_DEG:
            return cur
        if time.time() - t0 > REPORT_TIMEOUT_S:
            print(f"    ⚠ la posición reportada no se estabiliza (HA {prev[0]:.3f}->{cur[0]:.3f}, "
                  f"Dec {prev[1]:.3f}->{cur[1]:.3f})")
            return cur
        prev = cur


def check_p_directions(mount, cap, axes, home):
    """Pulsos de ±0.6° donde esté la montura: cuánto cambia el ENCODER con un comando P '+' crudo
    (no se lee el control de mano). Devuelve, por eje, el cambio del encoder."""
    set_envelope(home - 3.0, home + 3.0, "chequeo de sentidos")
    out = []
    for i, nm in enumerate(("RA", "Dec")):
        p0 = axes.read()
        raw = [0.0, 0.0]
        raw[i] = DIR_RATE
        mount._send_raw(raw)
        pump(cap, DIR_TIME, f"chequeo {nm}+")
        mount.stop()
        pump(cap, 0.8, f"chequeo {nm}+")
        p1 = axes.read()
        d = float(p1[i] - p0[i])
        print(f"    pulso {nm}+: encoder {p0[i]:.3f} -> {p1[i]:.3f} ({d:+.3f}°)")
        if abs(d) < 0.1:
            raise RuntimeError(f"El eje {nm} no se movió ({d:+.3f}°): ¿embrague suelto o motor sin energía?")
        out.append(d)
        raw[i] = -DIR_RATE
        mount._send_raw(raw)
        pump(cap, DIR_TIME, f"chequeo {nm} (vuelta)")
        mount.stop()
        pump(cap, 0.8, f"chequeo {nm}")
        mount.p_enc[i] = 1 if d > 0 else -1
    clear_envelope()
    return out


def check_sky_mapping(mount, cap, axes, home):
    """Dec +15° de encoder y luego RA +15°: con lo que reporta la montura se sabe hacia qué lado
    gira cada encoder. Vuelve a HOME. Todo con el contrapeso abajo, cerca del polo."""
    p1 = home + np.array([0.0, CHECK_DEG])
    follow_path(mount, cap, axes, [p1], "chequeo Dec")
    ha1, dec1 = mount.get_hadec()
    if abs(dec1 - POLE * (90.0 - CHECK_DEG)) > 12.0 or abs(abs(ha1) - 90.0) > 45.0:
        raise RuntimeError(f"Tras mover Dec {CHECK_DEG}° desde HOME la montura reporta HA={ha1:.1f}° "
                           f"Dec={dec1:.1f}° (esperado HA≈±90°, Dec≈{POLE * (90 - CHECK_DEG):.0f}°). "
                           "¿La montura partió en HOME (contrapeso abajo, plato al polo)?")
    s_dec = 1.0 if ha1 > 0 else -1.0
    p2 = p1 + np.array([CHECK_DEG, 0.0])
    follow_path(mount, cap, axes, [p2], "chequeo RA")
    ha2, _ = mount.get_hadec()
    dha = wrap180(ha2 - ha1)
    if abs(abs(dha) - CHECK_DEG) > 8.0:
        raise RuntimeError(f"Giro de RA {CHECK_DEG}° pero el ángulo horario cambió {dha:+.1f}°.")
    s_ra = 1.0 if dha > 0 else -1.0
    follow_path(mount, cap, axes, [p1, home], "chequeo: vuelta a HOME")
    print(f"    encoder RA+ -> ángulo horario {'+' if s_ra > 0 else '-'} | "
          f"encoder Dec+ -> plato al {'oeste' if s_dec > 0 else 'este'}")
    return [s_ra, s_dec]


# ==========================================
# PULSOS DE PRUEBA + JACOBIANO (la 12 + lectura de encoders para la pose)
# ==========================================
def _pulse(mount, cap, axis, rate, seconds, text):
    v = [0.0, 0.0]
    v[axis] = rate
    mount.slew_axes(*v)
    pump(cap, seconds, text)
    mount.stop()
    pump(cap, PROBE_SETTLE_S, text + " (estabilizando)")


def _read_axes(mount):
    """Coordenadas del servo = POSE DE LOS EJES (encoders), no la RA/Dec del control de mano."""
    m = CTX["kin"].mech(CTX["axes"].read())
    return float(m[0]), float(m[1]), time.time()


def _axis_delta(r0, r1, i):
    return r1[i] - r0[i]


def _cam_delta(m_a, m_b):
    return np.array([m_b["yaw_d"] - m_a["yaw_d"], m_b["pitch_d"] - m_a["pitch_d"]])


def estimate_jacobian(mount, cap, detector, K, D, mid):
    """Igual que la 12. Además registra k_enc = d(encoder)/d(coordenada) para guardar la pose."""
    name = MARKERS[mid][0]
    axes = CTX["axes"]
    if RESET_SIGN_PER_MARKER:
        mount.sign = [1, 1]
    print(f"  Pulsos de prueba en {name} ({PROBE_RATE}°/s x {PROBE_TIME}s, "
          f"precarga {PROBE_PRELOAD_S}s, retorno={'sí' if PROBE_RETURN else 'no'})...")
    dec_now = model_hadec()[1]                       # coordenadas = pose de los ejes (encoders)
    expected = (max(abs(np.cos(np.radians(dec_now))), 0.05), 1.0)
    cols, info, k_enc = [], {}, []

    for i, ax in enumerate(("RA", "Dec")):
        _pulse(mount, cap, i, +PROBE_RATE, PROBE_PRELOAD_S, f"{name}: precarga {ax}+")
        m0 = measure_error(cap, detector, K, D, mid, n=PROBE_N, label=name)
        r0, e0 = _read_axes(mount), axes.read()
        if m0 is None:
            raise RuntimeError(f"Se perdió el marcador antes del pulso {ax} en {name}.")

        _pulse(mount, cap, i, +PROBE_RATE, PROBE_TIME, f"{name}: pulso {ax}+")
        m1 = measure_error(cap, detector, K, D, mid, n=PROBE_N, label=name)
        r1, e1 = _read_axes(mount), axes.read()
        if m1 is None:
            raise RuntimeError(f"Se perdió el marcador durante el pulso {ax}+ en {name} (baja PROBE_TIME).")
        d_plus = _axis_delta(r0, r1, i)
        if abs(d_plus) < MIN_PROBE_DEG:
            raise RuntimeError(f"{name}: la montura casi no se movió en {ax} ({d_plus:+.3f}°): "
                               "¿comandos P rechazados, eje bloqueado o limitador?")
        dcam1 = _cam_delta(m0, m1)
        cam_mov = float(np.hypot(*dcam1))
        if cam_mov < MIN_PROBE_CAM_DEG:
            raise RuntimeError(f"{name}: la montura reporta {d_plus:+.3f}° en {ax} pero la cámara solo vio "
                               f"{cam_mov:.3f}°: ¿embrague suelto o eje patinando?")
        col = dcam1 / d_plus
        cmd_increases = d_plus > 0
        k_enc.append(float(np.sign((e1[i] - e0[i]) / d_plus)) or 1.0)

        d_minus = backlash = None
        if PROBE_RETURN:
            _pulse(mount, cap, i, -PROBE_RATE, PROBE_TIME + PROBE_PRELOAD_S, f"{name}: pulso {ax}-")
            m2 = measure_error(cap, detector, K, D, mid, n=PROBE_N, label=name)
            r2 = _read_axes(mount)
            d_minus = _axis_delta(r1, r2, i)
            if abs(d_minus) < MIN_PROBE_DEG or np.sign(d_minus) == np.sign(d_plus):
                raise RuntimeError(f"{name}: sentido inverso de {ax} incoherente "
                                   f"(+ dio {d_plus:+.3f}°, − dio {d_minus:+.3f}°).")
            if m2 is None:
                print(f"    ⚠ {ax}-: marcador no visible tras el retorno (no se verifica con cámara)")
            else:
                dcam2 = _cam_delta(m1, m2)
                if np.dot(dcam2, dcam1) >= 0:
                    raise RuntimeError(f"{name}: en el pulso {ax}- la cámara no vio el marcador devolverse.")
                d_seen = float(np.dot(dcam2, col) / np.dot(col, col))
                backlash = max(abs(d_minus) - abs(d_seen), 0.0)

        if not cmd_increases:
            mount.sign[i] *= -1

        scale = float(np.linalg.norm(col) / expected[i])
        if abs(scale - 1.0) > SCALE_TOL:
            print(f"    ⚠ escala {ax} rara: |col|={np.linalg.norm(col):.3f} (esperado ≈ {expected[i]:.3f}). "
                  "Revisa la detección, la distancia al marcador o el eje.")
        print(f"    {ax}: +{d_plus:+.3f}°" +
              (f" / −{d_minus:+.3f}°" if d_minus is not None else "") +
              f" | cámara {cam_mov:.3f}° | sign[{ax}]={mount.sign[i]:+d} | escala={scale:.2f}" +
              (f" | backlash≈{backlash:.3f}°" if backlash is not None else ""))
        cols.append(col)
        info[ax] = dict(d_plus=float(d_plus),
                        d_minus=None if d_minus is None else float(d_minus),
                        cam_deg=cam_mov, scale=scale, sign=int(mount.sign[i]),
                        backlash_deg=None if backlash is None else float(backlash))

    J = np.column_stack(cols)
    cond = np.linalg.cond(J)
    print(f"  J = {J.round(3).tolist()} | cond={cond:.1f} | det={np.linalg.det(J):+.3f}")
    if not np.isfinite(cond) or cond > MAX_COND:
        raise RuntimeError("Jacobiano mal condicionado: sube PROBE_TIME o revisa la detección.")
    info["cond"] = float(cond)
    info["k_enc"] = k_enc
    return J, info


# ==========================================
# SERVO VISUAL (igual que la 12)
# ==========================================
def preload_axis(mount, cap, axis, dist):
    v = [0.0, 0.0]
    v[axis] = -PRELOAD_RATE
    mount.slew_axes(*v)
    pump(cap, dist / PRELOAD_RATE, "backlash: retroceso")
    mount.stop()
    pump(cap, 0.5, "backlash: retroceso (estabilizando)")


def finalize(mount, cap, detector, K, D, mid, J):
    name, az_t, el_t = MARKERS[mid]
    m = measure_error(cap, detector, K, D, mid, n=N_MEAS, label=name)
    if m is None:
        return None
    mp = model_pose()                                   # pose de los ejes (encoders)
    ra, dec = model_radec(mp)
    u_ax = -np.linalg.solve(J, np.array([m["yaw_d"], m["pitch_d"]]))   # en grados de pose
    m_dish = mp + u_ax
    off = model_offsets(m_dish, az_t, el_t)
    pd = pose_info(m_dish)
    STATE["plate"] = (pd["az"], pd["el"], *model_radec(m_dish))
    STATE["off_now"] = off
    STATE["err"] = (m["yaw_d"], m["pitch_d"])
    refresh_mount(force=True)
    # Offset también en el MARCO DEL CONTROL DE MANO (montura quieta): lo que hay que pedirle al control
    # de mano para apuntar al marcador. Solo si el control de mano pasó la verificación al partir.
    off_hc = hc_sep = None
    if USE_HC and ALINEACION_NATIVA and CTX.get("hc_ok"):
        try:
            ha_hc, dec_hc = stable_report(mount, cap, f"{name}: leyendo control de mano")
            mp = model_pose()
            ha_d, dec_d = model_hadec(m_dish)
            ha_m, dec_m = model_hadec(mp)
            hc_sep = _dir_sep(ha_hc, dec_hc, mp)
            ra_hc = wrap360(V.local_sidereal_deg(SITE_LON_DEG, utc_now()) - (ha_hc + wrap180(ha_d - ha_m)))
            off_hc = calc_offsets(ra_hc, dec_hc + (dec_d - dec_m), [0.0, 0.0], az_t, el_t, t_now())
        except UnsafePosition:
            raise                         # (30) CommLost
        except RuntimeError as e:
            print(f"  ⚠ no se pudo leer el control de mano para el offset ({e})")
    return dict(m=m, ra=ra, dec=dec, u=u_ax, off=off, off_hc=off_hc, hc_sep=hc_sep,
                in_tol=abs(m["yaw"]) <= TOL_DEG and abs(m["pitch"]) <= TOL_DEG)


def servo_to_marker(mount, cap, detector, K, D, mid, J):
    name = MARKERS[mid][0]
    CTX.update(detector=detector, K=K, D=D, mid=mid)
    t0 = time.time()
    t_in = t_lost = None
    last_send, last_v = 0.0, (0.0, 0.0)
    preloads = [0, 0]
    log_t = 0.0
    try:
        while time.time() - t0 < SERVO_TIMEOUT_S:
            ret, frame = cap.read()
            if not ret:
                continue
            r = annotate(frame, mid)
            _show(frame, f"{name}: servo visual")

            if r is None or not r["good"]:
                t_lost = t_lost or time.time()
                if time.time() - t_lost > LOST_STOP_S and any(last_v):
                    mount.stop()
                    last_v = (0.0, 0.0)
                if time.time() - t_lost > LOST_GIVEUP_S:
                    raise RuntimeError(f"Se perdió el marcador {mid} ({name}) durante el servo.")
                continue
            t_lost = None

            e = np.array([r["yaw"], r["pitch"]])
            u_ax = -np.linalg.solve(J, e)
            in_tol = abs(e[0]) <= TOL_DEG and abs(e[1]) <= TOL_DEG
            if time.time() - log_t > 1.0:
                log_t = time.time()
                _log_servo(mid, time.time() - t0, e, u_ax, last_v)

            if in_tol:
                if any(last_v):
                    mount.stop()
                    last_v = (0.0, 0.0)
                t_in = t_in or time.time()
                if time.time() - t_in >= STABLE_S:
                    fin = finalize(mount, cap, detector, K, D, mid, J)
                    if fin is not None and fin["in_tol"]:
                        fin["converged"] = True
                        return fin
                    t_in = None
                continue
            t_in = None

            fine = float(np.max(np.abs(u_ax))) < FINE_ZONE_DEG
            did_preload = False
            if fine:
                for i in (0, 1):
                    if u_ax[i] < -TOL_DEG and preloads[i] < MAX_PRELOADS:
                        preloads[i] += 1
                        print(f"  backlash: eje {('RA', 'Dec')[i]} debe retroceder {u_ax[i]:+.3f}° "
                              f"-> retrocede {abs(u_ax[i]) + PRELOAD_DEG:.2f}° y vuelve en positivo")
                        mount.stop()
                        preload_axis(mount, cap, i, abs(u_ax[i]) + PRELOAD_DEG)
                        last_v = (0.0, 0.0)
                        did_preload = True
                        break
            if did_preload:
                continue

            vmax = FINE_MAX_RATE if fine else MAX_RATE
            v = np.zeros(2)
            for i in (0, 1):
                a = abs(u_ax[i])
                if a <= AXIS_DEAD_DEG:
                    continue
                if fine and u_ax[i] < 0 and preloads[i] < MAX_PRELOADS:
                    continue
                v[i] = np.sign(u_ax[i]) * min(max(KP * a, MIN_RATE), vmax)

            if time.time() - last_send >= CMD_PERIOD_S:
                mount.slew_axes(float(v[0]), float(v[1]))
                last_send, last_v = time.time(), (float(v[0]), float(v[1]))
        print("  Servo: tiempo agotado; se usa la última medición")
    finally:
        mount.stop()
    pump(cap, SETTLE_S, f"{name}: deteniendo")
    fin = finalize(mount, cap, detector, K, D, mid, J)
    if fin is None:
        raise RuntimeError(f"No se pudo medir {name} tras el servo.")
    fin["converged"] = fin["in_tol"]
    return fin


def _log_servo(mid, t, e, u_ax, v):
    new = not os.path.exists(ITER_LOG)
    with open(ITER_LOG, "a", newline="") as fp:
        wr = csv.writer(fp)
        if new:
            wr.writerow(["utc", "id", "t_s", "err_yaw", "err_pitch", "u_ra", "u_dec", "v_ra", "v_dec"])
        wr.writerow([utc_now().isoformat(timespec="seconds"), mid, f"{t:.1f}",
                     f"{e[0]:.4f}", f"{e[1]:.4f}", f"{u_ax[0]:.4f}", f"{u_ax[1]:.4f}",
                     f"{v[0]:.3f}", f"{v[1]:.3f}"])


# ==========================================
# CALIBRACIÓN
# ==========================================
def predict_offset(records):
    if not records:
        return 0.0, 0.0
    vals = list(records.values())
    if OFFSET_STRATEGY == "last":
        return vals[-1]["off_ra"], vals[-1]["off_dec"]
    return (float(np.mean([r["off_ra"] for r in vals])),
            float(np.mean([r["off_dec"] for r in vals])))


def approach_marker(mount, cap, detector, K, D, mid, learned, side_req=None, pm=None):
    """Reemplaza a slew_and_measure de la 12: traslado SEGURO a la pose calculada (+ corrección
    aprendida o del modelo de apuntamiento), control de coherencia, búsqueda segura si no se ve, y medición.
    Devuelve (medición, pose nominal, pose a la que se trasladó)."""
    axes, kin = CTX["axes"], CTX["kin"]
    name = MARKERS[mid][0]
    cur = kin.mech(axes.read())
    corrected = pm is not None or np.any(learned)
    model = plan_marker(mid, cur, np.zeros(2), verbose=not corrected, side_req=side_req)
    if pm is not None:
        print(f"  Modelo: {pm.describe()}")
        target = plan_marker(mid, cur, None, side_req=side_req, pm=pm)
    else:
        target = plan_marker(mid, cur, learned, side_req=side_req) if np.any(learned) else model
    check_path([cur, np.array([cur[0], 0.0]), np.array([target[0], 0.0]), target], name)
    if CONFIRM_MOVES:
        wait_confirm(cap, f"Traslado a {name} (Dec->polo, RA, Dec) a {MOVE_RATE:.0f}°/s")
    STATE["it"] = "traslado"
    move_to_pose(mount, cap, axes, kin, target, f"-> {name}")
    check_consistency(mount, kin, axes, name)
    STATE["it"] = None
    here = axes.read()
    # CAPA 3 durante búsqueda, pulsos y servo: caja alrededor de la pose de llegada
    rho = max(np.sin(np.radians(abs(target[1]))), 0.3)
    box = np.array([SEARCH_RINGS[-1] / rho, SEARCH_RINGS[-1]]) + SERVO_MAX_EXCURSION_DEG
    set_envelope(here - box, here + box, f"zona de {name}")
    CTX["buscado"] = not quick_detect(cap, mid)      # (28) True: el error al llegar no se midió en la pose planificada
    if CTX["buscado"] and not search_marker(mount, cap, axes, kin, mid, target):
        raise RuntimeError(f"No se pudo ver el marcador {mid} ({name})")
    set_envelope(here - box, here + box, f"zona de {name}")
    m = measure_error(cap, detector, K, D, mid, label=name)
    if m is None:
        raise RuntimeError(f"El marcador {mid} ({name}) se ve, pero la pose no pasa el filtro de calidad "
                           f"(V.MAX_REPROJ_PX={V.MAX_REPROJ_PX}, V.MIN_SIDE_PX={V.MIN_SIDE_PX}).")
    return m, model, target


def marker_label(mid, side_req=None):
    """'SUR-ESTE' / 'SUR-OESTE' cuando se fuerza el lado del contrapeso (21); si no, el nombre."""
    name = MARKERS[mid][0]
    return f"{name}-{side_req.upper()}" if side_req in ("este", "oeste") else name


def record_key(mid, side_req=None):
    """Clave del registro: el id (como la 19) o '3E' / '3O' para SUR por cada lado."""
    return f"{mid}{'E' if side_req == 'este' else 'O'}" if side_req in ("este", "oeste") else mid


def align_to_marker(mount, cap, detector, K, D, mid, prior, learned, side_req=None, pm=None):
    """Traslado seguro + (búsqueda) + pulsos de prueba + servo visual continuo (como la 12)."""
    name, az_t, el_t = MARKERS[mid]
    label = marker_label(mid, side_req)
    print(f"\n=== {label} (ID {mid}) | real Az={az_t:.2f} El={el_t:.2f} | "
          f"offset previo=(RA {prior[0]:+.3f}, Dec {prior[1]:+.3f})° ===")
    STATE.update(marker=f"{label} (ID {mid})", it=None, off_init=tuple(prior),
                 off_now=None, off_final=None, err=None, plate=None)
    CTX["mid"] = mid
    CTX["use_cam"] = (SERVO_TARGET == "camara")

    m, model, target = approach_marker(mount, cap, detector, K, D, mid, learned, side_req, pm)
    # (28) error del PLATO en la pose planificada, antes de pulsos y servo (None si hubo que buscar el marcador)
    err_llegada = None if CTX.get("buscado") else [float(m["yaw_d"]), float(m["pitch_d"])]

    if SERVO_TARGET == "auto":
        CTX["use_cam"] = not m["aim_in"]
    print(f"  Servo centra en: {'CÁMARA (paralaje corregido al final con J)' if CTX['use_cam'] else 'PLATO'}"
          f" | error plato inicial yaw={m['yaw_d']:+.2f}° pitch={m['pitch_d']:+.2f}°")

    STATE["it"] = "pulsos"
    J, probe = estimate_jacobian(mount, cap, detector, K, D, mid)
    STATE["it"] = "servo"
    fin = servo_to_marker(mount, cap, detector, K, D, mid, J)
    clear_envelope()

    off_ra, off_dec = fin["off"]
    STATE["off_final"] = (off_ra, off_dec)
    az_read, el_read = mount_azel(mount)
    kin = CTX["kin"]
    dish_mech = kin.mech(CTX["axes"].read() + np.array(probe["k_enc"]) * fin["u"])
    print(f"  {'Convergió' if fin['converged'] else 'NO convergió (mejor estimación)'} | "
          f"residual yaw={fin['m']['yaw']:+.3f}° pitch={fin['m']['pitch']:+.3f}°")
    print(f"  Offset FINAL {label}: RA={off_ra:+.3f}°  Dec={off_dec:+.3f}°  (marco del modelo de ejes)")
    if fin.get("off_hc") is not None:
        print(f"  Offset FINAL {label} en el marco del CONTROL DE MANO: RA={fin['off_hc'][0]:+.3f}°  "
              f"Dec={fin['off_hc'][1]:+.3f}° | control de mano vs encoders: {fin['hc_sep']:.2f}°")
    print(f"  Pose del PLATO sobre el marcador: RA-eje={dish_mech[0]:+.3f}° Dec-eje={dish_mech[1]:+.3f}° "
          f"(nominal {model[0]:+.2f}°, {model[1]:+.2f}°"
          + (f"; planificada {target[0]:+.2f}°, {target[1]:+.2f}°)" if pm is not None else ")"))
    nominal_err = pose_sep_deg(dish_mech, model)
    pred_err = pose_sep_deg(dish_mech, target)
    print(f"  Error de apuntamiento: modelo NOMINAL {nominal_err:.2f}°"
          + (f" | PREDICCIÓN del modelo de apuntamiento {pred_err:.2f}°" if pm is not None else ""))
    pump(cap, HOLD_S, f"{label}: {'ALINEADO' if fin['converged'] else 'mejor estimacion'} - offset guardado")

    return dict(id=mid, name=name, label=label, key=str(record_key(mid, side_req)),
                side_req=side_req, lado="este" if pose_info(dish_mech)["cw_east"] else "oeste",
                az_real=az_t, el_real=el_t,
                jacobian=J.tolist(), sign=list(mount.sign), probe=probe,
                off_ra=float(off_ra), off_dec=float(off_dec),
                off_ra_hc=None if fin.get("off_hc") is None else float(fin["off_hc"][0]),
                off_dec_hc=None if fin.get("off_hc") is None else float(fin["off_hc"][1]),
                hc_vs_encoders_deg=fin.get("hc_sep"),
                resid_yaw=fin["m"]["yaw"], resid_pitch=fin["m"]["pitch"],
                mount_ra=float(fin["ra"]), mount_dec=float(fin["dec"]),
                mount_az=az_read, mount_el=el_read, converged=bool(fin["converged"]),
                servo_target="camara" if CTX["use_cam"] else "plato",
                pose_dish_on_marker=[float(x) for x in dish_mech],
                pose_model=[float(x) for x in model],
                pose_error=[float(x) for x in dish_mech - model],
                pose_error_sky=[float(x) for x in pose_err_to_sky(dish_mech - model, model)],
                pose_plan=[float(x) for x in target],
                nominal_err_deg=nominal_err, pred_err_deg=pred_err, err_llegada=err_llegada,
                pointing_model=None if pm is None else dict(terms=dict(pm.g), sesion=pm.sesion,
                                                            index=[float(v) for v in pm.index()]),
                utc=utc_now().isoformat(timespec="seconds"))


def verify(mount, cap, detector, K, D, learned, sequence=None, pm=None):
    print("\n=== VERIFICACIÓN (traslado seguro a la pose corregida, sin servo) ===")
    for mid, side_req in (sequence or [(m, None) for m in SEQUENCE_IDS]):
        name = marker_label(mid, side_req)
        STATE.update(marker=f"{name} (verificación)", it=None)
        try:
            m, _, _ = approach_marker(mount, cap, detector, K, D, mid, learned, side_req, pm)
        except UnsafePosition:
            raise
        except (ValueError, RuntimeError) as e:
            clear_envelope()
            print(f"  {name}: {e}")
            continue
        clear_envelope()
        print(f"  {name}: residual plato yaw={m['yaw_d']:+.3f}°  pitch={m['pitch_d']:+.3f}°")
        pump(cap, HOLD_S, f"Verificacion {name}")


HISTORY_PREV = []


def _compact(records):
    return {str(mid): dict(name=r["name"], az_real=r.get("az_real"), el_real=r.get("el_real"),
                           off_ra=r["off_ra"], off_dec=r["off_dec"], converged=r["converged"],
                           pose_error_sky=r.get("pose_error_sky"))
            for mid, r in records.items()}


def load_history(path=None):
    path = path or OFFSETS_FILE
    if not os.path.exists(path):
        return []
    try:
        with open(path) as fp:
            old = json.load(fp)
    except (OSError, ValueError):
        print(f"No se pudo leer {path}; se empieza un historial nuevo.")
        return []
    hist = [h for h in old.get("history", []) if "ra" in (h.get("mean_offset") or {})]
    if old.get("history") and not hist:
        print("El historial existente está en az/el (formato viejo): se ignora.")
    return hist


def save_results(records, final=False, learned=None):
    arr_ra = [r["off_ra"] for r in records.values()]
    arr_dec = [r["off_dec"] for r in records.values()]
    mean = dict(ra=float(np.mean(arr_ra)), dec=float(np.mean(arr_dec)))
    std = dict(ra=float(np.std(arr_ra)), dec=float(np.std(arr_dec)))
    prev_mean = HISTORY_PREV[-1]["mean_offset"] if HISTORY_PREV else None
    delta = (dict(ra=mean["ra"] - prev_mean["ra"], dec=mean["dec"] - prev_mean["dec"])
             if prev_mean else None)
    history = list(HISTORY_PREV)
    if final:
        history.append(dict(
            utc=utc_now().isoformat(timespec="seconds"),
            mean_offset=mean, std_offset=std,
            all_converged=all(r["converged"] for r in records.values()),
            markers=_compact(records)))
        history = history[-HISTORY_MAX:]
    hist_mean = (dict(ra=float(np.mean([h["mean_offset"]["ra"] for h in history])),
                      dec=float(np.mean([h["mean_offset"]["dec"] for h in history])),
                      n_runs=len(history)) if history else None)
    hc_vals = [(r["off_ra_hc"], r["off_dec_hc"]) for r in records.values() if r.get("off_ra_hc") is not None]
    mean_hc = std_hc = None
    if hc_vals:
        a = np.array(hc_vals)
        mean_hc = dict(ra=float(np.mean(a[:, 0])), dec=float(np.mean(a[:, 1])), n=len(hc_vals))
        std_hc = dict(ra=float(np.std(a[:, 0])), dec=float(np.std(a[:, 1])))
    out = dict(
        complete=final,
        markers={str(k): v for k, v in records.items()},
        mean_offset=mean,
        std_offset=std,
        mean_offset_hc=mean_hc,
        std_offset_hc=std_hc,
        convention_hc="Marco del CONTROL DE MANO (como la 12): RA/Dec a pedirle = RA/Dec real (astropy, epoch) + "
                      "offset_hc. Válido solo con la montura encendida en la posición índice y alineada.",
        previous_mean_offset=prev_mean,
        delta_vs_previous=delta,
        history_mean_offset=hist_mean,
        history=history,
        mean_pose_error_sky_deg=None if learned is None else [float(x) for x in learned],
        convention="Marco del MODELO DE EJES (encoders; NO el control de mano): RA/Dec(pose del plato) = "
                   "RA/Dec real del marcador (latitud + hora sidérea local) + offset (grados) | "
                   "pose_* = (giro eje RA, giro eje Dec) desde HOME (contrapeso abajo, plato al polo) en grados",
        precise=PRECISE,
        epoch=MOUNT_EPOCH,
        site=dict(lat=SITE_LAT_DEG, lon=SITE_LON_DEG, height=SITE_HEIGHT_M),
        dish_offset_cam_m=[float(v) for v in DISH_OFFSET_CAM],
        parallax=dict(desc=CTX.get("par_desc"), source=PARALLAX_SOURCE,
                      per_marker={str(k): list(v) for k, v in PAR_MARKER.items()},
                      boresight_deg=[BORE_YAW_DEG, BORE_PITCH_DEG]),
    )
    with open(OFFSETS_FILE, "w") as fp:
        json.dump(out, fp, indent=2)
    return out


def corrected_target(az_real, el_real, path=None, t=None, frame="modelo"):
    """(RA, Dec) para apuntar al punto real (az_real, el_real).
    frame="modelo": marco del MODELO DE EJES (encoders): moverse con la cinemática de la 19
                    (hadec_to_mech + move_to_pose).
    frame="hc"    : marco del CONTROL DE MANO (como la 12): RA/Dec real (astropy) + offset_hc.
                    ⚠ Un GOTO del control de mano elige su propio camino (así chocó el plato el 26-11)."""
    with open(path or OFFSETS_FILE) as fp:
        data = json.load(fp)
    if frame == "hc":
        mo = data.get("mean_offset_hc")
        if not mo:
            raise ValueError("No hay offset en el marco del control de mano en este archivo.")
        ra, dec = azel_to_radec(az_real, el_real, t)
        return wrap360(ra + mo["ra"]), dec + mo["dec"]
    mo = data["mean_offset"]
    ha, dec = azel_to_hadec(az_real, el_real)
    ra = V.local_sidereal_deg(SITE_LON_DEG, t or utc_now()) - ha
    return wrap360(ra + mo["ra"]), dec + mo["dec"]


# ==========================================
# MEDICIÓN DEL PARALAJE (paso 1: cámara al centro | paso 2: cámara desplazada)
# ==========================================
def load_json(path):
    if not os.path.exists(path):
        return None
    try:
        with open(path) as fp:
            return json.load(fp)
    except (OSError, ValueError):
        print(f"⚠ No se pudo leer {path}")
        return None


def setup_parallax(mode):
    """Fija el paralaje (y el archivo de offsets) según el modo. Devuelve una descripción."""
    global CAM_TO_DISH_M, DISH_OFFSET_CAM, BORE_YAW_DEG, BORE_PITCH_DEG, SERVO_TARGET, OFFSETS_FILE
    PAR_MARKER.clear()
    BORE_YAW_DEG, BORE_PITCH_DEG = V.BORE_AZ_DEG, V.BORE_EL_DEG
    SERVO_TARGET = _SERVO_TARGET_CFG
    base = OFFSETS_FILE.replace("_centro.json", ".json")
    OFFSETS_FILE = base
    CAM_TO_DISH_M = CAM_TO_DISH_M_CINTA
    desc = f"huincha CAM_TO_DISH_M_CINTA={CAM_TO_DISH_M_CINTA}"
    par = None
    if mode == "paralaje_centro":
        CAM_TO_DISH_M = (0.0, 0.0, 0.0)
        BORE_YAW_DEG = BORE_PITCH_DEG = 0.0
        SERVO_TARGET = "camara"
        OFFSETS_FILE = base.replace(".json", "_centro.json")   # no mezcla el historial normal
        desc = "cámara en el CENTRO del plato: sin paralaje (cámara = plato)"
    elif mode == "paralaje_desplazada":
        desc = "se MIDE en esta corrida (la cámara se usa sin corrección)"
    elif PARALLAX_SOURCE != "cinta":
        par = load_json(PARALLAX_FILE)
        if par is None:
            desc += f"  ⚠ no hay {PARALLAX_FILE}: corre antes los pasos 'centro' y 'desplazada'"
        else:
            CAM_TO_DISH_M = tuple(float(v) for v in par["cam_to_dish_m"])
            BORE_YAW_DEG, BORE_PITCH_DEG = (float(v) for v in par["boresight_deg"])
            desc = (f"GEOMÉTRICO medido el {par['utc']}: CAM_TO_DISH_M={np.round(CAM_TO_DISH_M, 4).tolist()} m, "
                    f"boresight=({BORE_YAW_DEG:+.2f}°, {BORE_PITCH_DEG:+.2f}°)")
            if PARALLAX_SOURCE == "por_marcador":
                for k, r in par["markers"].items():
                    PAR_MARKER[int(k)] = (float(r["yaw_deg"]), float(r["pitch_deg"]))
                names = ", ".join(f"{MARKERS[m][0]} ({y:+.2f}°, {p:+.2f}°)"
                                  for m, (y, p) in PAR_MARKER.items() if m in MARKERS)
                desc = f"POR MARCADOR medido el {par['utc']}: {names} | otros: " + desc
    V.CENTER_OFFSET_M = CAM_TO_DISH_M
    DISH_OFFSET_CAM = V.dish_offset_cam()
    PAR_INFO.clear()
    PAR_INFO.update(modo=mode, fuente=PARALLAX_SOURCE if mode not in ("paralaje_centro", "paralaje_desplazada") else mode,
                    utc=(par or {}).get("utc") if mode not in ("paralaje_centro", "paralaje_desplazada")
                    and PARALLAX_SOURCE != "cinta" else None,
                    cam_to_dish_m=[float(v) for v in CAM_TO_DISH_M],
                    markers={str(k): [float(v) for v in yp] for k, yp in PAR_MARKER.items()})
    return desc


def par_tag():
    """(28) Paralaje usado en esta corrida, para guardarlo con cada pose (comparar calibraciones)."""
    return dict(PAR_INFO) if PAR_INFO else None


def save_center_file(records, home, s, p_enc):
    """Paso 1: guarda la pose de los ejes en que el plato (= cámara al centro) apunta a cada marcador."""
    out = dict(
        utc=utc_now().isoformat(timespec="seconds"),
        home_enc=[float(v) for v in home], s=[float(v) for v in s], p_enc=[int(v) for v in p_enc],
        markers={str(mid): dict(name=r["name"], pose=r["pose_dish_on_marker"],
                                k_enc=[float(v) for v in r["probe"]["k_enc"]],
                                jacobian=r["jacobian"], converged=r["converged"],
                                resid_deg=[r["resid_yaw"], r["resid_pitch"]],
                                mount_radec=[r["mount_ra"], r["mount_dec"]])
                 for mid, r in records.items()},
        convention="pose = (giro eje RA, giro eje Dec) desde HOME [grados] con el PLATO apuntando al marcador "
                   "(cámara en el centro del plato). home_enc = encoders en HOME. Válido solo mientras la "
                   "montura siga encendida desde este paso.")
    with open(PARALLAX_CENTER_FILE, "w") as fp:
        json.dump(out, fp, indent=2)
    print(f"\nPoses del plato guardadas en {PARALLAX_CENTER_FILE}: "
          + ", ".join(f"{r['name']}{'' if r['converged'] else ' (NO convergió)'}" for r in records.values()))


def fine_approach(mount, cap, axes, enc_t, dirv, text):
    """Llega a enc_t avanzando en el sentido dirv (el mismo con que terminó el servo del paso 1),
    para que el backlash quede tomado igual. Si se pasa, retrocede y repite una vez."""
    for attempt in (1, 2):
        follow_path(mount, cap, axes, [enc_t], f"{text}: aproximación fina",
                    tol=PAR_FINE_TOL_DEG, rate=PAR_FINE_RATE, min_rate=PAR_FINE_MIN_RATE)
        over = (axes.read() - enc_t) * dirv           # > 0: se pasó del objetivo
        if np.all(over <= PAR_FINE_TOL_DEG):
            return
        print(f"    se pasó {np.round(over, 3).tolist()}°: retrocede y repite la aproximación")
        if attempt == 1:
            follow_path(mount, cap, axes, [enc_t - dirv * PAR_PRE_DEG], f"{text}: retroceso")
    print("    ⚠ la aproximación fina no quedó del lado correcto: el backlash puede sesgar este marcador")


def measure_parallax(mount, cap, detector, K, D, axes, center):
    """Paso 2: con la cámara DESPLAZADA, vuelve a cada pose del plato y mide dónde se ve el marcador."""
    kin = CTX["kin"]
    rows = {}
    for mid in SEQUENCE_IDS:
        name = MARKERS[mid][0]
        c = center["markers"].get(str(mid))
        if c is None or not c["converged"]:
            print(f"\n⚠ {name}: no hay una pose convergida en {PARALLAX_CENTER_FILE}; se omite.")
            continue
        pose = np.array(c["pose"], float)
        dirv = np.array(c["k_enc"], float)
        enc_t = kin.enc(pose)
        pre = kin.mech(enc_t - dirv * PAR_PRE_DEG)
        print(f"\n=== {name} (ID {mid}): plato a la pose del paso 1 RA-eje={pose[0]:+.3f}° Dec-eje={pose[1]:+.3f}° ===")
        STATE.update(marker=f"{name} (paralaje)", it=None, err=None, plate=None)
        CTX["mid"], CTX["use_cam"] = mid, True
        cur = kin.mech(axes.read())
        why_hc = hc_problem(pose) or hc_problem(pre)
        if why_hc:                                  # (33) límite de RA del control de mano
            print(f"⚠ Se OMITE {name}: {why_hc}")
            continue
        try:
            check_path([cur, np.array([cur[0], 0.0]), np.array([pre[0], 0.0]), pre, pose], name)
        except ValueError as e:
            print(f"⚠ Se OMITE {name}: {e}")
            continue
        if CONFIRM_MOVES:
            wait_confirm(cap, f"Traslado a la pose de {name} (Dec->polo, RA, Dec) a {MOVE_RATE:.0f}°/s")
        STATE["it"] = "traslado"
        move_to_pose(mount, cap, axes, kin, pre, f"-> {name} (cerca de la pose)")
        check_consistency(mount, kin, axes, name)
        fine_approach(mount, cap, axes, enc_t, dirv, name)
        STATE["it"] = "midiendo"
        m = measure_error(cap, detector, K, D, mid, label=name)
        if m is None:
            print(f"⚠ {name}: el marcador no se ve (o no pasa el filtro) con la cámara desplazada; se omite. "
                  "¿Queda fuera de la imagen?")
            continue
        d_enc = enc_t - axes.read()                    # lo que falta para la pose exacta (pequeño)
        corr = np.array(c["jacobian"]) @ (dirv * d_enc)   # J está en grados de coordenada; dirv = k_enc
        yaw, pitch = m["yaw_c"] + corr[0], m["pitch_c"] + corr[1]
        p = angles_to_point(yaw, pitch, m["z"])
        rows[mid] = dict(name=name, yaw_deg=float(yaw), pitch_deg=float(pitch), z_m=float(m["z"]),
                         x_m=float(p[0]), y_up_m=float(-p[1]),
                         falta_enc_deg=[float(v) for v in d_enc], corr_deg=[float(v) for v in corr],
                         sigma_deg=[m["sy"], m["sp"]], n=m["n"])
        print(f"  Con el plato en {name}, la cámara ve el marcador en yaw={yaw:+.3f}° pitch={pitch:+.3f}° "
              f"(σ {m['sy']:.3f}/{m['sp']:.3f}°) a z={m['z']:.3f} m")
        print(f"  => centro del plato visto desde la cámara: x={p[0]:+.4f} m (der)  y={-p[1]:+.4f} m (arriba)"
              f" | corrección por la pose {np.round(corr, 3).tolist()}°")
        if np.max(np.abs(corr)) > 0.1:
            print("  ⚠ la pose quedó lejos de la del paso 1: la corrección con J es grande")
        pump(cap, HOLD_S, f"{name}: paralaje medido")
    return rows


def fit_parallax(rows):
    """Ajuste geométrico: marcador en el eje del plato => x = ox + z·tan(by), y = oy + z·tan(bp)."""
    z = np.array([r["z_m"] for r in rows.values()])
    x = np.array([r["x_m"] for r in rows.values()])
    y = np.array([r["y_up_m"] for r in rows.values()])
    n = len(z)
    spread = float((z.max() - z.min()) / z.mean()) if n else 0.0
    if n >= 3 and spread >= PAR_MIN_Z_SPREAD:
        A = np.column_stack([np.ones(n), z])
        (ox, tx), (oy, ty) = np.linalg.lstsq(A, x, rcond=None)[0], np.linalg.lstsq(A, y, rcond=None)[0]
        bore = [float(np.degrees(np.arctan(tx))), float(np.degrees(np.arctan(ty)))]
        kind = "con_boresight"
    else:
        ox, oy, tx, ty = float(np.mean(x)), float(np.mean(y)), 0.0, 0.0
        bore = [0.0, 0.0]
        kind = "sin_boresight"
    resid = np.hypot(x - (ox + z * tx), y - (oy + z * ty))
    return dict(cam_to_dish_m=[float(ox), float(oy), 0.0], boresight_deg=bore, fit=kind,
                z_spread=spread, resid_m=[float(v) for v in resid], n=n)


def report_parallax(rows, center):
    fit = fit_parallax(rows)
    out = dict(utc=utc_now().isoformat(timespec="seconds"), center_utc=center.get("utc"),
               markers={str(k): v for k, v in rows.items()}, cinta_m=list(CAM_TO_DISH_M_CINTA), **fit,
               convention="yaw/pitch = dónde ve la cámara (desplazada) el marcador cuando el PLATO le apunta "
                          "(yaw>0 derecha, pitch>0 arriba). cam_to_dish_m = centro del plato visto desde la "
                          "cámara (x der, y arriba, z adelante), como CAM_TO_DISH_M. Válido mientras la cámara "
                          "no se mueva sobre el plato.")
    with open(PARALLAX_FILE, "w") as fp:
        json.dump(out, fp, indent=2)
    o, b = fit["cam_to_dish_m"], fit["boresight_deg"]
    print("\n=== PARALAJE MEDIDO ===")
    for r in rows.values():
        print(f"  {r['name']:6s} z={r['z_m']:.3f} m | yaw={r['yaw_deg']:+.3f}° pitch={r['pitch_deg']:+.3f}° "
              f"(total {np.hypot(r['yaw_deg'], r['pitch_deg']):.2f}°) | x={r['x_m']:+.4f} y={r['y_up_m']:+.4f} m")
    print(f"  Ajuste ({fit['fit']}, {fit['n']} marcadores, dispersión de distancias {100 * fit['z_spread']:.0f}%):")
    print(f"    CAM_TO_DISH_M = ({o[0]:+.4f}, {o[1]:+.4f}, 0.0) m   [huincha: {CAM_TO_DISH_M_CINTA}]")
    print(f"    diferencia con la huincha: x {100 * (o[0] - CAM_TO_DISH_M_CINTA[0]):+.1f} cm, "
          f"y {100 * (o[1] - CAM_TO_DISH_M_CINTA[1]):+.1f} cm")
    if fit["fit"] == "con_boresight":
        print(f"    boresight (cámara vs eje del plato): yaw={b[0]:+.2f}°  pitch={b[1]:+.2f}°")
    else:
        print("    boresight no separable (distancias parecidas o < 3 marcadores): se supone la cámara "
              "paralela al plato. En estos marcadores da igual: 'por_marcador' usa los ángulos medidos.")
    print(f"    residuo del ajuste por marcador: {np.round(np.array(fit['resid_m']) * 100, 2).tolist()} cm")
    if max(fit["resid_m"] or [0]) > 0.02:
        print("    ⚠ residuo > 2 cm: la cámara del paso 1 no estaba bien centrada/alineada, o la pose no se "
              "repitió (¿se apagó o se movió la montura entre los pasos?).")
    if np.hypot(o[0], o[1]) > 0.4:
        print("    ⚠ desplazamiento > 40 cm: poco plausible, revisa la medición.")
    print(f"  Guardado en {PARALLAX_FILE}. La calibración (modo 'calibrar') lo usa con "
          f"PARALLAX_SOURCE='{PARALLAX_SOURCE}'.")
    return out


# ==========================================
# REFERENCIA DE LOS EJES: POSTURA "PLATO AL CENIT + CONTRAPESO HORIZONTAL" (19)
# ==========================================
# El control de mano NO se usa: su posición está mal incluso con la montura quieta (el 30-11 decía
# Az 170°/El 7° con el plato al cenit) y deja de seguir a los motores con los comandos P.
def ask_key(cap, text, keys):
    """Espera una de `keys` en la ventana de video ([q] aborta, [espacio] PARA). Devuelve la tecla."""
    opts = " / ".join(f"[{k}]" for k in keys)
    print(f"  {text}  -> {opts} ({_donde()}; [q] abortar)")
    codes = {ord(k): k for k in keys}
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        k = _show(frame, f"{text}  {opts}")
        if k in codes:
            print(f"    respuesta: [{codes[k]}]")
            return codes[k]


def _cw_side(m):
    return "este" if pose_info(m)["cw_east"] else "oeste"


def _sgn(x):
    return 1.0 if x >= 0 else -1.0


def reference_pose(side):
    """Pose mecánica con el plato al CENIT y el contrapeso horizontal hacia `side` ('este'/'oeste')."""
    for m in hadec_to_mech(0.0, SITE_LAT_DEG):
        if _cw_side(m) == side:
            return np.asarray(m, float)
    raise ValueError(side)


def _dir_enu(m):
    return hadec_to_enu(*mech_to_hadec(m[0], m[1] if abs(m[1]) > 1e-6 else 1e-6))


def observe_axis_sense(mount, cap, axes, m0, i):
    """Mueve el eje i +OBS_DEG de encoder desde la referencia, pregunta hacia dónde se inclinó el plato
    y vuelve. Devuelve s_i (+1/-1: encoder -> pose)."""
    nm = ("RA", "Dec")[i]
    step = np.zeros(2)
    step[i] = OBS_DEG
    cands = {sg: m0 + sg * step for sg in (1.0, -1.0)}
    for sg, m in cands.items():
        why = pose_problem(m)
        if why:
            raise RuntimeError(f"La prueba de sentido de {nm} no es segura desde la referencia ({why}). No se movió.")
    k = 0 if i == 0 else 1                            # RA inclina E/O; Dec inclina N/S (desde el cenit)
    keys, names = (("e", "o"), ("ESTE", "OESTE")) if i == 0 else (("n", "s"), ("NORTE", "SUR"))
    pred = {sg: (keys[0] if _dir_enu(m)[k] > 0 else keys[1]) for sg, m in cands.items()}
    if pred[1.0] == pred[-1.0]:
        raise RuntimeError(f"La prueba de {nm} no distingue el sentido (¿postura de referencia mal elegida?).")
    if CONFIRM_MOVES:
        wait_confirm(cap, f"Prueba de sentido del eje {nm}: el plato se inclinará ~{OBS_DEG:.0f}° y volverá. "
                          f"OBSERVA hacia dónde se inclina ({names[0]} u {names[1]})")
    start = axes.read()
    target = start.copy()
    target[i] += OBS_DEG
    follow_path(mount, cap, axes, [target], f"prueba de sentido {nm}")
    ans = ask_key(cap, f"¿Hacia dónde se inclinó el plato? [{keys[0]}]={names[0]} [{keys[1]}]={names[1]}", keys)
    follow_path(mount, cap, axes, [start], f"prueba de sentido {nm}: vuelta")
    s_i = 1.0 if pred[1.0] == ans else -1.0
    print(f"    eje {nm}: encoder + -> pose {'+' if s_i > 0 else '-'}")
    return s_i


class AmbiguousSenses(RuntimeError):
    """El control de mano no distingue los sentidos desde esta posición (polo o meridiano)."""


def senses_from_hc(hc, home, enc, moved=False):
    """Sentidos de los ejes (encoder -> pose): la combinación que coincide con el control de mano."""
    combos = [(a, b) for a in (1.0, -1.0) for b in (1.0, -1.0)]
    seps = sorted((_dir_sep(*hc, Kin(home, c).mech(enc)), c) for c in combos)
    print("    sentidos vs control de mano: " + " | ".join(f"s={list(c)}: {d:.1f}°" for d, c in seps))
    if seps[0][0] > HC_START_MAX_DEG:
        raise RuntimeError(f"Los encoders y el control de mano no coinciden con ninguna combinación de sentidos "
                           f"(mejor {seps[0][0]:.0f}°): ¿la montura no se encendió en la posición índice, o se movió "
                           "con los embragues sueltos?" + ("" if moved else " No se movió nada."))
    if seps[1][0] - seps[0][0] < HC_SENSE_MARGIN_DEG:
        raise AmbiguousSenses("Desde esta posición el control de mano no distingue los sentidos de los ejes.")
    return [float(v) for v in seps[0][1]]


def sense_test(mount, cap, axes, home, steps, what):
    """Mueve los ejes por `steps` (deltas de ENCODER acumulados), compara con el control de mano y VUELVE al
    punto de partida, pase lo que pase. Antes comprueba que cada punto sea seguro para LAS CUATRO
    combinaciones de sentidos (todavía no se sabe cuál es la verdadera)."""
    start = axes.read()
    pts, q = [], start.copy()
    for d in steps:
        q = q + np.asarray(d, float)
        pts.append(q.copy())
    for a in (1.0, -1.0):
        for b in (1.0, -1.0):
            k = Kin(home, (a, b))
            for q in pts:
                why = pose_problem(k.mech(q))
                if why:
                    raise AmbiguousSenses(f"la prueba de sentidos ({what}) no es segura: {why}")
    if CONFIRM_MOVES:
        wait_confirm(cap, f"Prueba de sentidos ({what}); después vuelve al punto de partida")
    follow_path(mount, cap, axes, pts, f"prueba de sentidos ({what})", rate=SENSE_TEST_RATE)
    try:
        hc = stable_report(mount, cap, "prueba de sentidos: leyendo el control de mano")
        return senses_from_hc(hc, home, axes.read(), moved=True)
    finally:
        back = pts[:-1][::-1] + [start]
        follow_path(mount, cap, axes, back, "prueba de sentidos: vuelta al punto de partida", rate=SENSE_TEST_RATE)


def determine_senses(mount, cap, axes, home, hc):
    """Sentidos confirmados con el control de mano. Si desde aquí no se distinguen (polo o meridiano), hace
    una prueba corta y segura: desde el polo, Dec y RA +SENSE_TEST_DEG; si no, RA ±SENSE_TEST_RA_DEG."""
    cur = axes.read()
    if abs(wrap180(cur[1] - home[1])) >= NEAR_POLE_DEG:
        try:
            return senses_from_hc(hc, home, cur)
        except AmbiguousSenses:
            print("  El control de mano no distingue los sentidos desde aquí (meridiano): prueba corta de RA.")
            for sg in (1.0, -1.0):
                try:
                    return sense_test(mount, cap, axes, home, [(sg * SENSE_TEST_RA_DEG, 0.0)],
                                      f"RA {sg * SENSE_TEST_RA_DEG:+.0f}°")
                except AmbiguousSenses as e:
                    print(f"    {e}")
    else:
        try:
            return sense_test(mount, cap, axes, home, [(0.0, SENSE_TEST_DEG), (SENSE_TEST_DEG, 0.0)],
                              f"desde el polo: Dec +{SENSE_TEST_DEG:.0f}°, RA +{SENSE_TEST_DEG:.0f}°")
        except AmbiguousSenses as e:
            print(f"    {e}")
    raise RuntimeError("No se pudieron confirmar los sentidos de los ejes desde esta posición. Mueve la montura con "
                       "las flechas a otra posición (lejos del polo, contrapeso abajo) y vuelve a correr.")


def index_home(cur):
    """(24) HOME en el marco de AxisReader a partir de los encoders leídos en la posición índice: si están a menos
    de INDEX_ENC_TOL_DEG de un valor de índice conocido (INDEX_ENC_CANDIDATES), devuelve (home, candidato)."""
    for h in INDEX_ENC_CANDIDATES:
        d = np.array([wrap180(v) for v in cur - np.array(h, float)])
        if np.max(np.abs(d)) <= INDEX_ENC_TOL_DEG:
            return cur - d, h
    return None, None


def visual_sense_test(mount, cap, axes, home):
    """(24) Sentidos de los ejes (encoder -> pose) SIN el control de mano, desde la posición índice:
      1) Dec +SENSE_VISUAL_DEG de encoder: el plato se inclina desde el polo hacia el ESTE o el OESTE;
      2) RA +SENSE_VISUAL_DEG de encoder: la BARRA DEL CONTRAPESO se mueve hacia el ESTE o el OESTE;
      3) vuelve al punto de partida (también si se aborta con [q]; no si hubo PARADA).
    Antes de mover comprueba que los dos puntos sean seguros para LAS CUATRO combinaciones de sentidos."""
    start = axes.read()
    p1 = start + np.array([0.0, SENSE_VISUAL_DEG])
    p2 = p1 + np.array([SENSE_VISUAL_DEG, 0.0])
    for a in (1.0, -1.0):
        for b in (1.0, -1.0):
            k = Kin(home, (a, b))
            for q in (p1, p2):
                why = pose_problem(k.mech(q))
                if why:
                    raise RuntimeError(f"La prueba de sentidos a la vista no es segura desde aquí ({why}). "
                                       "¿La montura está en la posición índice? No se movió nada.")
    pred_dec = {b: ("e" if _dir_enu(Kin(home, (1.0, b)).mech(p1))[0] > 0 else "o") for b in (1.0, -1.0)}
    if pred_dec[1.0] == pred_dec[-1.0]:
        raise RuntimeError("La prueba de Dec no distingue el sentido desde aquí. No se movió nada.")
    if CONFIRM_MOVES:
        wait_confirm(cap, f"PRUEBA DE SENTIDOS A LA VISTA: Dec +{SENSE_VISUAL_DEG:.0f}°, después RA "
                          f"+{SENSE_VISUAL_DEG:.0f}°, y vuelve. MIRA LA MONTURA: se preguntará hacia dónde se inclinó "
                          "el plato y hacia dónde se movió la barra del contrapeso")
    volver, at = True, [start]
    try:
        follow_path(mount, cap, axes, [p1], f"prueba de sentidos: Dec +{SENSE_VISUAL_DEG:.0f}°", rate=SENSE_TEST_RATE)
        at.append(p1)
        a1 = ask_key(cap, "Desde el polo, ¿hacia dónde se inclinó el PLATO? [e]=ESTE [o]=OESTE", ("e", "o"))
        s_dec = 1.0 if pred_dec[1.0] == a1 else -1.0
        pred_ra = {a: ("e" if pose_info(Kin(home, (a, s_dec)).mech(p2))["cw_east"] else "o") for a in (1.0, -1.0)}
        if pred_ra[1.0] == pred_ra[-1.0]:
            raise RuntimeError("La prueba de RA no distingue el sentido desde aquí.")
        follow_path(mount, cap, axes, [p2], f"prueba de sentidos: RA +{SENSE_VISUAL_DEG:.0f}°", rate=SENSE_TEST_RATE)
        at.append(p2)
        a2 = ask_key(cap, "¿Hacia dónde se movió la BARRA DEL CONTRAPESO? [e]=ESTE [o]=OESTE", ("e", "o"))
        s_ra = 1.0 if pred_ra[1.0] == a2 else -1.0
    except UnsafePosition:
        volver = False
        raise
    finally:
        if volver and len(at) > 1:
            follow_path(mount, cap, axes, at[-2::-1], "prueba de sentidos: vuelta a la posición índice",
                        rate=SENSE_TEST_RATE)
    print(f"    a la vista: Dec encoder + -> pose {'+' if s_dec > 0 else '-'} | RA encoder + -> pose "
          f"{'+' if s_ra > 0 else '-'}")
    return [s_ra, s_dec]


def reference_sin_alineacion(mount, cap, axes):
    """(24) Referencia de los ejes SIN la alineación con estrellas del control de mano (ALINEACION_NATIVA = False):
      * la montura se encendió en la POSICIÓN ÍNDICE y está ahí (recién encendida, o de vuelta al terminar una
        corrida anterior de la misma sesión): HOME = encoders actuales, ajustados al valor de índice conocido;
      * sentido del comando P: de ejes_montura.json (o pulsos de ±0.6° si no existe);
      * sentidos encoder -> pose: PRUEBA A LA VISTA (visual_sense_test) y comparación con ejes_montura.json;
      * control a la vista de la pose calculada.
    El control de mano NO se usa (ni para verificar). Devuelve (home, s, pose de partida)."""
    wait_confirm(cap, "SIN ALINEACIÓN NATIVA: ¿la montura se ENCENDIÓ en la POSICIÓN ÍNDICE (barra abajo, plato al polo, "
                      "marcas alineadas), NO se ha apagado y está AHORA en la posición índice?")
    cur = axes.read()
    home, cand = index_home(cur)
    print(f"Encoders ahora: RA={cur[0]:.3f}° Dec={cur[1]:.3f}°")
    if home is not None:
        print(f"  = posición índice con los encoders en {cand} (a {np.max(np.abs(cur - home)):.3f}°)")
    else:
        print(f"  ⚠ No es un valor de índice conocido {INDEX_ENC_CANDIDATES} (tolerancia {INDEX_ENC_TOL_DEG}°).")
        pi = pose_info(np.array([0.0, 0.0]))
        k = ask_key(cap, f"¿La montura está EXACTAMENTE en la posición índice (plato al polo: Az≈{pi['az']:.0f}° "
                         f"El≈{pi['el']:.0f}°, barra del contrapeso abajo)? [s]=sí [n]=no", ("s", "n"))
        if k != "s":
            raise RuntimeError("La montura no está en la posición índice. Llévala con las flechas del control de mano "
                               "(los encoders siguen contando) o apágala y enciéndela en índice. No se movió nada.")
        home = cur.copy()
        print(f"  Se toma HOME = encoders actuales ({cur[0]:.3f}°, {cur[1]:.3f}°). Si se repite, agrega ese valor a "
              "INDEX_ENC_CANDIDATES.")
    cache = load_axes_cache()
    if cache:
        mount.p_enc = list(cache[0])
        print(f"Sentido del comando P desde {AXES_CACHE}: {mount.p_enc}")
    else:
        print(f"Sin {AXES_CACHE}: se mide el sentido del comando P con pulsos de ±{DIR_RATE * DIR_TIME:.1f}°...")
        if CONFIRM_MOVES:
            wait_confirm(cap, f"Pulsos de ±{DIR_RATE * DIR_TIME:.1f}° en cada eje")
        check_p_directions(mount, cap, axes, axes.read())
    if cache and SENSE_VISUAL == "si_falta":
        s = list(cache[1])
        print(f"  ⚠ Sentidos encoder -> pose de {AXES_CACHE} SIN prueba a la vista (SENSE_VISUAL = 'si_falta'): {s}")
    else:
        s = visual_sense_test(mount, cap, axes, home)
        if cache and [float(v) for v in cache[1]] != [float(v) for v in s]:
            raise RuntimeError(f"Tus respuestas indican sentidos {s}, pero {AXES_CACHE} dice {list(cache[1])} "
                               "(verificado con el control de mano). La montura volvió a la posición índice. Repite "
                               "mirando bien la montura; si estás segura de tus respuestas, borra "
                               f"{AXES_CACHE} y vuelve a correr.")
        if cache:
            print(f"  Coinciden con {AXES_CACHE}: sentidos confirmados a la vista: s={s}")
        else:
            with open(AXES_CACHE, "w") as fp:
                json.dump(dict(p_enc=mount.p_enc, s=s, metodo=AXES_METHOD, verificado_con="a la vista (24)",
                               utc=utc_now().isoformat(timespec="seconds")), fp, indent=2)
            print(f"  Sentidos guardados en {AXES_CACHE}: P->encoder={mount.p_enc} encoder->pose={s}")
    m0 = Kin(home, s).mech(axes.read())
    p = pose_info(m0)
    k = ask_key(cap, f"CONTROL A LA VISTA: ¿el plato apunta a Az≈{p['az']:.0f}° El≈{p['el']:.0f}° y la barra del "
                     f"contrapeso está {p['cw_el']:+.0f}° (abajo)? [s]=sí coincide [n]=no", ("s", "n"))
    if k != "s":
        raise RuntimeError("La posición calculada con los encoders no coincide con la real. No se movió nada más.")
    print(f"Referencia SIN alineación nativa: HOME (encoders) = ({home[0]:.3f}°, {home[1]:.3f}°), s={s}, "
          f"P->encoder={mount.p_enc}")
    return home, s, m0


def establish_reference(mount, cap, axes, center):
    """Devuelve (home en el marco de AxisReader, s) SIN el control de mano:
    - paso 2 de paralaje: la misma referencia del paso 1 (encoders continuos si no se apagó);
    - si no: la montura está en la POSTURA DE REFERENCIA (plato al cenit, contrapeso horizontal) y la
      usuaria dice hacia qué lado apunta la barra. La primera vez se miden los sentidos de los ejes
      con pulsos chicos (encoder) y dos inclinaciones de ~10° que la usuaria observa."""
    CTX["kin"] = None
    CTX["park_indice"] = False
    STATE["marker"] = "INICIO"
    if center is not None:
        wait_confirm(cap, "Paso 2: ¿la montura sigue ENCENDIDA desde el paso 1 (sin apagar ni soltar embragues)?")
        mount.p_enc, s = list(map(int, center["p_enc"])), list(map(float, center["s"]))
        home = np.array(center["home_enc"], float)
        cur = axes.read()
        home = cur - np.array([wrap180(v) for v in cur - home])   # misma vuelta que AxisReader
        m0 = Kin(home, s).mech(cur)
        print(f"Referencia del paso 1 ({center.get('utc')}): P->encoder={mount.p_enc} encoder->pose={s}")
    elif REFERENCE_MODE == "indice" and not ALINEACION_NATIVA:
        home, s, m0 = reference_sin_alineacion(mount, cap, axes)
        CTX["park_indice"] = True
    elif REFERENCE_MODE == "indice":
        wait_confirm(cap, "¿La montura se ENCENDIÓ en la POSICIÓN ÍNDICE (barra abajo, plato al polo, marcas "
                          "alineadas), se alineó con estrellas y NO se ha apagado desde entonces?")
        cur = axes.read()
        h = np.array(HOME_ENC, float)
        home = cur - np.array([wrap180(v) for v in cur - h])    # misma vuelta que AxisReader
        cache = load_axes_cache()
        hc = None
        if USE_HC:
            try:
                hc = stable_report(mount, cap, "leyendo el control de mano")
            except UnsafePosition:
                raise                     # (30) CommLost
            except RuntimeError as e:
                print(f"  ⚠ no se pudo leer el control de mano ({e})")
        if hc is None:
            # Sin control de mano: solo caché + control a la vista (los sentidos NO se pueden verificar)
            if not cache:
                raise RuntimeError(f"Sin control de mano y sin {AXES_CACHE}: no se conocen los sentidos de los ejes. "
                                   "No se movió nada.")
            mount.p_enc, s = cache
            print(f"  ⚠ Sentidos de {AXES_CACHE} SIN verificar (no hay lectura del control de mano): {s}")
        else:
            # Los sentidos SIEMPRE se confirman con el control de mano (el caché es solo una pista).
            if cache:
                mount.p_enc = cache[0]
            else:
                print(f"Sin {AXES_CACHE}: se mide el sentido del comando P con pulsos de ±0.6°...")
                if CONFIRM_MOVES:
                    wait_confirm(cap, f"Pulsos de ±{DIR_RATE * DIR_TIME:.1f}° en cada eje")
                check_p_directions(mount, cap, axes, axes.read())
                cur = axes.read()
            # Con el control de mano; si no los distingue desde aquí (polo o meridiano), prueba corta y segura
            s = determine_senses(mount, cap, axes, home, hc)
            if cache and [float(v) for v in cache[1]] != [float(v) for v in s]:
                print(f"  ⚠ {AXES_CACHE} tenía sentidos {cache[1]}, pero el control de mano indica {s}: SE CORRIGE "
                      "(con el caché anterior, 'ir al ESTE' iba al OESTE).")
            with open(AXES_CACHE, "w") as fp:
                json.dump(dict(p_enc=mount.p_enc, s=s, metodo=AXES_METHOD, verificado_con="control de mano",
                               utc=utc_now().isoformat(timespec="seconds")), fp, indent=2)
            print(f"Sentidos confirmados con el control de mano: P->encoder={mount.p_enc} encoder->pose={s}")
        m0 = Kin(home, s).mech(axes.read())
        p = pose_info(m0)
        print(f"Referencia: encoders en la posición índice = {HOME_ENC}")
        print(f"  Según los encoders: plato Az={p['az']:.1f}° El={p['el']:.1f}° | barra del contrapeso "
              f"{p['cw_el']:+.0f}° respecto de la horizontal, hacia el {'ESTE' if p['cw_east'] else 'OESTE'}")
        sep = None
        if hc is not None and abs(m0[1]) >= 5.0:
            hc = stable_report(mount, cap, "leyendo el control de mano")
            sep = _dir_sep(*hc, Kin(home, s).mech(axes.read()))
            hv = hadec_to_enu(*hc)
            print(f"  Según el control de mano: Az={np.degrees(np.arctan2(hv[0], hv[1])) % 360:.1f}° "
                  f"El={np.degrees(np.arcsin(np.clip(hv[2], -1, 1))):.1f}° -> difieren {sep:.1f}°")
            if sep > HC_START_MAX_DEG:
                raise RuntimeError(f"Los encoders y el control de mano no coinciden ({sep:.0f}°). ¿La montura no se "
                                   "encendió en la posición índice, o se movió con los embragues sueltos? "
                                   "No se movió nada.")
            CTX["hc_ok"] = True
        elif hc is not None:
            CTX["hc_ok"] = True          # en el polo, recién verificado con la prueba de sentidos
        if not CONFIRMAR and (hc is None or (sep is not None and sep > HC_START_OK_DEG)):
            # (34) sin preguntas: lo que antes se confirmaba a la vista ahora detiene la corrida sin moverse
            raise RuntimeError(
                ("No se pudo leer el control de mano, así que la posición calculada con los encoders no se puede "
                 "confirmar sin preguntar" if hc is None else
                 f"Los encoders y el control de mano difieren {sep:.1f}° (normal: ~0.2°; sin preguntar se acepta hasta "
                 f"{HC_START_OK_DEG:.0f}°)")
                + ". ¿Se encendió en la posición índice? ¿Se movió con los embragues sueltos? No se movió nada. "
                  "(Para confirmarlo a la vista, pon CONFIRMAR = True en Prueba34M.py.)")
        if hc is None or (sep is not None and sep > HC_START_OK_DEG):
            ok = ask_key(cap, f"CONTROL A LA VISTA: ¿el plato apunta a Az≈{p['az']:.0f}° El≈{p['el']:.0f}° y la barra "
                              f"del contrapeso está {p['cw_el']:+.0f}° (hacia el {'ESTE' if p['cw_east'] else 'OESTE'})? "
                              "[s]=sí coincide [n]=no", ("s", "n"))
            if ok != "s":
                raise RuntimeError("La posición calculada con los encoders no coincide con la real: la montura no se "
                                   "encendió en la posición índice (o se movió con los embragues sueltos). Apágala, "
                                   "ponla en la posición índice y enciéndela de nuevo. No se movió nada.")
        else:
            print("  Encoders y control de mano coinciden: referencia confirmada.")
    else:
        wait_confirm(cap, "POSTURA DE REFERENCIA: ¿plato apuntando al CENIT y barra del contrapeso HORIZONTAL? "
                          "(verifícalo con un nivel)")
        ans = ask_key(cap, "¿Hacia dónde apunta la barra del CONTRAPESO? [e]=ESTE [o]=OESTE", ("e", "o"))
        m0 = reference_pose("este" if ans == "e" else "oeste")
        cache = load_axes_cache()
        if cache:
            mount.p_enc, s = cache
            print(f"Sentidos de ejes desde {AXES_CACHE}: P->encoder={mount.p_enc} encoder->pose={s}")
        else:
            print("Primera vez: se miden los sentidos de los ejes (desde la postura de referencia).")
            if CONFIRM_MOVES:
                wait_confirm(cap, f"Pulsos de ±{DIR_RATE * DIR_TIME:.1f}° en cada eje")
            check_p_directions(mount, cap, axes, axes.read())
            s = [observe_axis_sense(mount, cap, axes, m0, 0), observe_axis_sense(mount, cap, axes, m0, 1)]
            with open(AXES_CACHE, "w") as fp:
                json.dump(dict(p_enc=mount.p_enc, s=s, metodo=AXES_METHOD,
                               utc=utc_now().isoformat(timespec="seconds")), fp, indent=2)
            print(f"Sentidos guardados en {AXES_CACHE}: P->encoder={mount.p_enc} encoder->pose={s}")
        home = axes.read() - np.array(s) * m0                 # pose = s·(enc − home)
    why = pose_problem(m0)
    if why:
        raise RuntimeError(f"La posición de partida está fuera de la zona segura ({why}). No se movió nada.")
    p0 = pose_info(m0)
    CTX["start_pose"] = np.asarray(m0, float)
    print(f"Pose de partida: RA-eje={m0[0]:+.2f}° Dec-eje={m0[1]:+.2f}° | plato Az={p0['az']:.1f}° El={p0['el']:.1f}° "
          f"| contrapeso {p0['cw_el']:+.0f}° ({'E' if p0['cw_east'] else 'O'})")
    if abs(m0[0]) > 90.0 + HC_RA_LIMIT_DEG - 1.0:          # (33)
        print(f"  ⚠ La montura parte con el giro de RA en {m0[0]:+.2f}°, en el LÍMITE DE RA DEL CONTROL DE MANO "
              f"(±{90.0 + HC_RA_LIMIT_DEG:.0f}°). Si el control de mano muestra 'slew limit', acepta el aviso allá; "
              "al terminar, la montura vuelve a ±" f"{hc_ra_max():.0f}°, no a la pose de partida.")
    return home, s


# ==========================================
# SEGUIMIENTO DE UNA FUENTE CON EL MODELO DE APUNTAMIENTO (22)
# ==========================================
_SRC_BASE = {}


def _hhmm(t, sec=False):
    """Hora LOCAL del PC para el instante t (segundos Unix)."""
    return datetime.fromtimestamp(t).strftime("%H:%M:%S" if sec else "%H:%M")


def hadec_to_azel(ha, dec):
    v = hadec_to_enu(ha, dec)
    return float(np.degrees(np.arctan2(v[0], v[1])) % 360.0), float(np.degrees(np.arcsin(np.clip(v[2], -1, 1))))


def source_hadec(src, t, refresh=True):
    """HA/Dec aparentes de la fuente (topocéntricas, sin refracción) en el instante t (segundos Unix).
    astropy cada SEGUIR_ASTROPY_S; entre medio el HA crece a ritmo sidéreo y la Dec no cambia."""
    b = _SRC_BASE.get(src["nombre"])
    if b is None or (refresh and abs(t - b[0]) > SEGUIR_ASTROPY_S):
        az, el = radec_to_azel(src["ra"], src["dec"], Time(datetime.fromtimestamp(t, timezone.utc)))
        ha, dec = azel_to_hadec(az, el)
        b = (t, ha, dec)
        _SRC_BASE[src["nombre"]] = b
    return wrap180(b[1] + SIDEREAL_DEG_S * (t - b[0])), b[2]


# ---- (23) Regla de elevación del programa del equipo (serial_tracking_advancedvx_V2.py, limit_angle = 30) ----
#   si El(centro galáctico) >= SEGUIR_EL_LIMITE_DEG  -> se apunta al centro galáctico
#   si no                                            -> lowerelevationthanmilky(): punto del PLANO GALÁCTICO (b = 0) a
#        El = SEGUIR_EL_LIMITE_DEG con el azimut más cercano al del centro galáctico (choose_azimuths); si el plano no
#        llega a esa elevación, el CÉNIT (El SEGUIR_CENIT_EL_DEG, hacia el Az del centro galáctico).
#   Diferencias con el programa del equipo: NO usa el GOTO del control de mano (pose de los ejes con el modelo de
#   apuntamiento + comandos P, por las capas de seguridad) y el punto del plano se calcula exacto (no con una
#   grilla de 1° en l y ±0.5° en El) y en cada ciclo (no cada 60-300 s).
_PLANO = {}
MODO_TXT = dict(fuente="la fuente", plano="plano galáctico", cenit="cénit")


def _plano_srcs():
    """Dos puntos del plano galáctico (l = 0° y l = 90°, b = 0) en ICRS: base del plano en el cielo."""
    if not _PLANO:
        for l in (0.0, 90.0):
            c = SkyCoord(l=l * u.deg, b=0.0 * u.deg, frame="galactic").icrs
            _PLANO[l] = dict(nombre=f"_plano_galactico_l{l:.0f}", ra=float(c.ra.deg), dec=float(c.dec.deg))
    return _PLANO[0.0], _PLANO[90.0]


def _hadec_vec(ha, dec):
    H, d = np.radians(ha), np.radians(dec)
    return np.array([np.cos(d) * np.cos(H), np.cos(d) * np.sin(H), np.sin(d)])


def _vec_hadec(q):
    return float(np.degrees(np.arctan2(q[1], q[0]))), float(np.degrees(np.arcsin(np.clip(q[2], -1, 1))))


def plano_a_elevacion(t, el_deg, refresh=True):
    """Puntos del plano galáctico (b = 0) que están a la elevación el_deg en el instante t: lista de (ha, dec, az)
    (0, 1 o 2 puntos). Es find_azimuth_at_altitude() del programa del equipo, pero exacto: el plano es un círculo
    máximo q(l) = cos(l)·a + sin(l)·b y sin(El) = cos(lat)·q_x + sin(lat)·q_z, así que El(l) = el_deg se resuelve
    en forma cerrada. Usa source_hadec (astropy cada SEGUIR_ASTROPY_S, igual que la fuente)."""
    s0, s90 = _plano_srcs()
    a = _hadec_vec(*source_hadec(s0, t, refresh))
    b = _hadec_vec(*source_hadec(s90, t, refresh))
    b = b - (a @ b) * a
    b /= np.linalg.norm(b)
    w = np.array([np.cos(_LAT), 0.0, np.sin(_LAT)])
    A, B = float(w @ a), float(w @ b)
    R, C = float(np.hypot(A, B)), float(np.sin(np.radians(el_deg)))
    if R < 1e-9 or abs(C) > R:
        return []
    d0, g = np.arctan2(B, A), np.arccos(np.clip(C / R, -1.0, 1.0))
    out = []
    for l in ((d0 + g, d0 - g) if g > 1e-6 else (d0,)):
        ha, dec = _vec_hadec(np.cos(l) * a + np.sin(l) * b)
        out.append((ha, dec, hadec_to_azel(ha, dec)[0]))
    return out


def objetivo_hadec(src, t, refresh=True):
    """HA/Dec del OBJETIVO en t con la regla de elevación (23). Devuelve (ha, dec, modo), modo = "fuente" |
    "plano" | "cenit". Con SEGUIR_LIMITE_ACTIVO = False es siempre la fuente (como la 22)."""
    ha, dec = source_hadec(src, t, refresh)
    if not SEGUIR_LIMITE_ACTIVO:
        return ha, dec, "fuente"
    az, el = hadec_to_azel(ha, dec)
    if el >= SEGUIR_EL_LIMITE_DEG:
        return ha, dec, "fuente"
    pts = plano_a_elevacion(t, SEGUIR_EL_LIMITE_DEG, refresh)
    if pts:                                    # choose_azimuths: el más cercano en Az al centro galáctico
        h, d, _ = min(pts, key=lambda p: abs(wrap180(p[2] - az)))
        return h, d, "plano"
    h, d = azel_to_hadec(az, SEGUIR_CENIT_EL_DEG)
    return h, d, "cenit"


def modo_txt(src, modo):
    if modo == "fuente":
        return src["nombre"]
    if modo == "plano":
        return f"plano galáctico a El {SEGUIR_EL_LIMITE_DEG:.0f}°"
    return f"cénit (El {SEGUIR_CENIT_EL_DEG:.1f}°)"


def source_pose(src, t, side, pm, refresh=True):
    """Pose MEDIDA (encoders) que apunta el plato al OBJETIVO en t (regla de elevación de la 23) con el modelo,
    del lado del pilar `side` (+1: Dec-eje > 0, -1: Dec-eje < 0). Devuelve (pose, az, el, ok, modo)."""
    ha, dec, modo = objetivo_hadec(src, t, refresh)
    az, el = hadec_to_azel(ha, dec)
    nom = next(m for m in hadec_to_mech(ha, dec) if np.sign(m[1]) == side)
    pose, _ = pm.plan(nom, az, el, verbose=False)
    return np.asarray(pose, float), az, el, pm.last_ok, modo


def hc_ra_max():
    """(32) Giro de RA máximo (|RA-eje|, encoders desde el índice) con que se planifica el seguimiento: el límite de RA
    del control de mano (barra horizontal = 90°, + HC_RA_LIMIT_DEG) menos HC_RA_MARGEN_DEG."""
    return 90.0 + HC_RA_LIMIT_DEG - HC_RA_MARGEN_DEG


def hc_problem(m):
    """(33) Motivo si la pose (planificada) de un marcador pasa el límite de RA del control de mano; si no, None.
    Solo con HC_LIMITE_MARCADORES. No es una capa de seguridad: se usa al planificar (marcadores, búsqueda, vuelta)."""
    if HC_LIMITE_MARCADORES and abs(float(m[0])) > hc_ra_max():
        return (f"giro de RA {float(m[0]):+.1f}° pasa el límite del control de mano (±{90.0 + HC_RA_LIMIT_DEG:.0f}°, "
                f"se planifica hasta ±{hc_ra_max():.0f}°)")
    return None


def track_window(src, pm, side, t0, t_end):
    """Hasta cuándo se puede seguir el objetivo desde este lado del pilar, revisando la trayectoria cada
    SEGUIR_PASO_S: objetivo sobre SEGUIR_EL_MIN_DEG, pose segura con SEGUIR_MARGEN_DEG de margen, camino revisado
    con check_path y (23) sin SALTOS del objetivo (cambio a/desde el cénit, o el punto del plano a El 30° que pasa
    al otro cruce): un salto termina el tramo y el siguiente empieza con un traslado confirmado con [c].
    Devuelve (t_fin o None si no se puede ahora, motivo o None, pose en t0, instante del salto o None)."""
    prev, prev_d, prev_modo, t_ok, pose0, t_salto = None, None, None, None, None, None
    n = int(np.ceil((t_end - t0) / SEGUIR_PASO_S))
    for k in range(n + 1):
        t = min(t0 + k * SEGUIR_PASO_S, t_end)
        pose, az, el, ok, modo = source_pose(src, t, side, pm, refresh=False)
        d = azel_vec(az, el)
        if k == 0:
            pose0 = pose
        why = None
        if el < SEGUIR_EL_MIN_DEG:
            why = f"el objetivo baja de El {SEGUIR_EL_MIN_DEG:.0f}° (El={el:.1f}°)"
        elif not ok:
            why = "el modelo no encuentra la pose"
        elif prev_d is not None and np.degrees(np.arccos(np.clip(d @ prev_d, -1, 1))) > SEGUIR_SALTO_DEG:
            why = (f"el objetivo salta de {modo_txt(src, prev_modo)} a {modo_txt(src, modo)} "
                   f"(Az={az:.1f}° El={el:.1f}°)")
            t_salto = t
        else:
            why = pose_problem(pose)
            p = pose_info(pose)
            if why is None and p["cw_el"] > CW_MAX_ELEV_DEG - SEGUIR_MARGEN_DEG:
                why = (f"el contrapeso llegaría a {p['cw_el']:.1f}° sobre la horizontal "
                       f"(límite {CW_MAX_ELEV_DEG:.0f}° - margen {SEGUIR_MARGEN_DEG:.0f}°)")
            elif why is None and abs(pose[0]) > PHI_MAX_DEG - SEGUIR_MARGEN_DEG:
                why = f"giro de RA {pose[0]:+.1f}° (límite {PHI_MAX_DEG:.0f}° - margen {SEGUIR_MARGEN_DEG:.0f}°)"
            elif why is None and SEGUIR_LIMITE_HC and abs(pose[0]) > hc_ra_max():
                why = (f"giro de RA {pose[0]:+.1f}°: llegaría al límite de RA del control de mano "
                       f"(±{90.0 + HC_RA_LIMIT_DEG:.0f}°, margen {HC_RA_MARGEN_DEG:.0f}°)")
            if why is None and prev is not None:
                try:
                    check_path([prev, pose], "seguimiento")
                except ValueError as e:
                    why = str(e)
        if why:
            return t_ok, why, pose0, t_salto
        prev, prev_d, prev_modo, t_ok = pose, d, modo, t
    return t_ok, None, pose0, None


def side_name(side, dec):
    """Nombre del lado (contrapeso 'este'/'oeste') con la fuente en el meridiano. Es fijo para cada signo de
    Dec-eje; en poses extremas (giro de RA > 90°) el contrapeso cruza y pose_info daría el nombre contrario."""
    return _cw_side(next(m for m in hadec_to_mech(0.0, dec) if np.sign(m[1]) == side))


def choose_side(src, pm, t0, t_end, pref=None, _rec=True):
    """Lado del pilar que permite seguir más tiempo (empate: (23) el lado actual `pref`, para no cruzar el polo
    sin necesidad; después, contrapeso más bajo). None si ninguno sirve.
    Devuelve (t_fin, side, name, why, t_plan): t_plan es el instante para el que se planifica el traslado (t0, o
    (23) el instante después de un SALTO del objetivo que ocurre antes de SEGUIR_MIN_TRAMO_S)."""
    opts, saltos = [], []
    dec = objetivo_hadec(src, t0, refresh=False)[1]
    for side in (1.0, -1.0):
        t_fin, why, pose0, t_salto = track_window(src, pm, side, t0, t_end)
        if t_salto is not None and t_salto - t0 < SEGUIR_MIN_TRAMO_S + SEGUIR_PASO_S:
            saltos.append(t_salto)
        p = pose_info(pose0)
        name = side_name(side, dec)
        if t_fin is None:
            print(f"    contrapeso al {name}: no se puede ahora ({why})")
            continue
        print(f"    contrapeso al {name}: pose RA-eje={pose0[0]:+.1f}° Dec-eje={pose0[1]:+.1f}° | contrapeso "
              f"{p['cw_el']:+.1f}° | se puede seguir hasta las {_hhmm(t_fin)}"
              + (f" ({why})" if why else " (todo el tiempo pedido)"))
        if t_fin - t0 >= SEGUIR_MIN_TRAMO_S:
            opts.append((round((t_fin - t0) / 60.0), -p["cw_el"], t_fin, side, name, why))
    if not opts:
        if saltos and _rec and max(saltos) < t_end - SEGUIR_MIN_TRAMO_S:
            t1 = max(saltos)
            print(f"  El objetivo SALTA cerca de las {_hhmm(t1)}: se planifica el traslado al objetivo de después del "
                  f"salto ({modo_txt(src, objetivo_hadec(src, t1, refresh=False)[2])}):")
            return choose_side(src, pm, t1, t_end, pref, _rec=False)
        return None
    _, _, t_fin, side, name, why = max(opts, key=lambda o: (o[0], o[3] == pref, o[1]))
    return t_fin, side, name, why, t0


_TRACK_COLS = ["utc", "fuente", "objetivo", "lado", "az_fuente", "el_fuente", "az_objetivo", "el_objetivo",
               "pose_pedida_ra", "pose_pedida_dec", "pose_medida_ra", "pose_medida_dec", "error_deg",
               "v_ra_deg_s", "v_dec_deg_s", "enganchado", "paso_ra_deg", "paso_dec_deg", "modo_seguimiento"]


def _confirmar_atraso(mount, axes, kin, pm, d_src, T, m0, err0, stats):
    """(32) El ciclo de seguimiento midió un error mayor que SEGUIR_ERR_MAX_DEG. Antes de la PARADA: frena (P = 0) y
    vuelve a leer los encoders SEGUIR_RELECTURAS veces. Si todas las lecturas nuevas dan un error dentro del máximo y
    coinciden entre sí, la primera lectura era mala: se anota y vuelve (el seguimiento sigue). Si no, PARADA."""
    raw0 = None if axes._prev is None else np.array(axes._prev, float).copy()
    mount.stop()                          # P = 0 en los dos ejes mientras se confirma (no pasa por el limitador)
    ms, errs = [], []
    for _ in range(SEGUIR_RELECTURAS):
        time.sleep(SEGUIR_RELECTURA_S)
        wd_feed()
        mi = kin.mech(axes.read())        # lectura nueva (también actualiza la caché del guardián)
        ms.append(mi)
        errs.append(float(np.hypot(*dir_err_deg(pm.direction(mi), d_src))))
    raw1 = None if axes._prev is None else np.array(axes._prev, float)
    spread = float(np.max(np.ptp(np.array(ms), axis=0)))
    ok = max(errs) <= SEGUIR_ERR_MAX_DEG and spread < 0.05
    fmt = lambda v: "None" if v is None else f"({v[0]:+.4f}°, {v[1]:+.4f}°)"
    detalle = (f"error {err0:.3f}° con ejes {fmt(m0)} (encoders crudos {fmt(raw0)}); pedida {fmt(T)}; "
               f"relecturas: error " + ", ".join(f"{e:.3f}°" for e in errs) + f", ejes {fmt(ms[-1])} "
               f"(crudos {fmt(raw1)})")
    if ok:
        now = time.time()
        stats.setdefault("descartes", []).append(now)
        rec = [t for t in stats["descartes"] if now - t <= SEGUIR_REANUDAR_VENTANA_S]
        log_evento("lectura de encoders anómala DESCARTADA en el seguimiento: " + detalle)
        print(f"  ⚠ {_hhmm(now, True)} Lectura de encoders anómala descartada (error {err0:.2f}° y, al volver a leer, "
              f"{max(errs):.3f}°). Se sigue. Detalle en {EVENTOS_LOG}.")
        if len(rec) > SEGUIR_DESCARTES_MAX:
            emergency_stop(mount)
            log_evento(f"PARADA: {len(rec)} lecturas anómalas en {SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min")
            raise UnsafePosition(f"PARADA: {len(rec)} lecturas de encoders anómalas en "
                                 f"{SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min (máx. {SEGUIR_DESCARTES_MAX}): la "
                                 "comunicación con la montura no es confiable.")
        return
    emergency_stop(mount)
    hc = ""
    if abs(ms[-1][0]) >= 90.0 + HC_RA_LIMIT_DEG - 1.0:
        hc = (f" El giro de RA está en {ms[-1][0]:+.2f}°, en el LÍMITE DE RA DEL CONTROL DE MANO (±"
              f"{90.0 + HC_RA_LIMIT_DEG:.0f}°): el control de mano frenó los motores ('slew warning'). Revisa "
              "HC_RA_LIMIT_DEG y los límites del control de mano.")
    log_evento("PARADA por atraso del seguimiento (confirmada al volver a leer): " + detalle)
    raise UnsafePosition(f"PARADA: el seguimiento se atrasó {err0:.2f}° (máx. {SEGUIR_ERR_MAX_DEG}°; al volver a leer: "
                         f"{max(errs):.2f}°): la montura no sigue la velocidad pedida.{hc or ' (¿no acepta velocidades tan lentas? ¿eje trabado?)'}")


def track_segment(mount, cap, axes, kin, pm, src, side, name, seg_end, final, stats, run_label):
    """Sigue el objetivo desde la pose actual hasta seg_end con comandos P (slew_enc -> limitador -> guardián).
    Devuelve "fin" (tiempo cumplido), "limite" (el tramo llegó a un límite) o "usuaria" ([f])."""
    t_start = time.time()
    ts = list(np.arange(t_start, seg_end, SEGUIR_PASO_S)) + [seg_end]
    enc_pts = np.array([kin.enc(source_pose(src, t, side, pm, refresh=False)[0]) for t in ts]
                       + [axes.read()])
    print(f"  Siguiendo con el contrapeso al {name} hasta las {_hhmm(seg_end)}  "
          f"([f] {_donde()} = terminar, [espacio] = PARADA)")
    STATE.update(marker=f"SEGUIMIENTO {src['nombre']}", it=None)
    new = not os.path.exists(SEGUIR_LOG)
    fp = open(SEGUIR_LOG, "a", newline="", encoding="utf-8")
    wr = csv.writer(fp)
    if new:
        wr.writerow(["corrida"] + _TRACK_COLS)
    acquired, t_acq, result, modo_prev = False, None, None, None
    prev_m, prev_t, last_log, last_print = None, None, -1e9, -1e9
    set_envelope(enc_pts.min(axis=0) - SEGUIR_CAJA_DEG, enc_pts.max(axis=0) + SEGUIR_CAJA_DEG,
                 f"seguimiento de {src['nombre']} (caja de ±{SEGUIR_CAJA_DEG:.0f}° alrededor de la trayectoria)")
    try:
        while True:
            wd_check(mount)
            now = time.time()
            if now >= seg_end:
                result = "fin" if final else "limite"
                break
            T, az, el, ok, modo = source_pose(src, now, side, pm)
            T2, az2, el2, ok2, _ = source_pose(src, now + SEGUIR_FF_S, side, pm)
            if not (ok and ok2):
                emergency_stop(mount)
                raise UnsafePosition("PARADA: el modelo dejó de encontrar la pose del objetivo")
            if modo != modo_prev:
                ha_s, dec_s = source_hadec(src, now)
                az_s, el_s = hadec_to_azel(ha_s, dec_s)
                if modo_prev is not None:
                    stats["cambios_obj"] += 1
                if modo == "fuente":
                    print(f"  ▶ {_hhmm(now, True)} OBJETIVO: {src['nombre']} (El={el_s:.1f}° ≥ "
                          f"{SEGUIR_EL_LIMITE_DEG:.0f}°)" if SEGUIR_LIMITE_ACTIVO else
                          f"  ▶ {_hhmm(now, True)} OBJETIVO: {src['nombre']}")
                else:
                    print(f"  ▶ {_hhmm(now, True)} OBJETIVO: {modo_txt(src, modo)}, Az={az:.1f}° El={el:.1f}° "
                          f"({src['nombre']} bajo El {SEGUIR_EL_LIMITE_DEG:.0f}°: Az={az_s:.1f}° El={el_s:.1f}°)")
                modo_prev = modo
            # El avance (feedforward) no debe cruzar un salto del objetivo (solo puede pasar al final del tramo)
            ff = (T2 - T) / SEGUIR_FF_S
            if np.degrees(np.arccos(np.clip(azel_vec(az, el) @ azel_vec(az2, el2), -1, 1))) > SEGUIR_SALTO_DEG:
                ff = np.zeros(2)
            m = kin.mech(axes.read())
            d_src = azel_vec(az, el)
            err = float(np.hypot(*dir_err_deg(pm.direction(m), d_src)))
            if not acquired:
                if err < SEGUIR_TOL_DEG:
                    acquired, t_acq = True, now
                    print(f"  Enganchado a las {_hhmm(now, True)}: error {err:.3f}° "
                          f"({now - t_start:.0f} s después de llegar)")
                elif now - t_start > SEGUIR_ACQ_S:
                    emergency_stop(mount)
                    raise UnsafePosition(f"PARADA: no se alcanza el objetivo en {SEGUIR_ACQ_S:.0f} s (error {err:.2f}°). "
                                         "¿La montura no acepta velocidades lentas? ¿Eje trabado?")
            elif err > SEGUIR_ERR_MAX_DEG:
                # (32) se frena y se confirma con lecturas nuevas antes de la PARADA (lanza la PARADA si se confirma)
                _confirmar_atraso(mount, axes, kin, pm, d_src, T, m, err, stats)
                continue                  # lectura mala descartada: el ciclo vuelve a leer y a mandar la velocidad
            if acquired:
                stats["err"].append(err)
                stats["el_min"] = min(stats["el_min"], el)
            if prev_m is not None and now - prev_t > 0.2:
                vm = float(np.max(np.abs(m - prev_m))) / (now - prev_t)
                if vm > SEGUIR_MAX_RATE * OVERSPEED_FACTOR + 0.05:
                    emergency_stop(mount)
                    raise UnsafePosition(f"PARADA: durante el seguimiento la montura va a {vm:.2f}°/s "
                                         f"(máx. {SEGUIR_MAX_RATE}°/s)")
            prev_m, prev_t = m, now
            v = np.clip(ff + SEGUIR_KP * (T - m), -SEGUIR_MAX_RATE, SEGUIR_MAX_RATE)
            mount.slew_enc(*(kin.s * v))
            if SEGUIR_HOOK is not None:
                SEGUIR_HOOK(now, d_src, acquired)
            if now - last_log >= SEGUIR_LOG_S:
                ha_s, dec_s = source_hadec(src, now)
                az_s, el_s = hadec_to_azel(ha_s, dec_s)
                wr.writerow([run_label, datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="seconds"),
                             src["nombre"], modo, name, f"{az_s:.4f}", f"{el_s:.4f}", f"{az:.4f}", f"{el:.4f}",
                             f"{T[0]:.4f}", f"{T[1]:.4f}", f"{m[0]:.4f}", f"{m[1]:.4f}", f"{err:.4f}",
                             f"{v[0]:.5f}", f"{v[1]:.5f}", int(acquired), "", "", "continuo"])
                last_log = now
            if now - last_print >= SEGUIR_PRINT_S:
                p = pose_info(m)
                print(f"    {_hhmm(now, True)}  objetivo ({MODO_TXT[modo]}) Az={az:6.2f}° El={el:5.2f}° | ejes "
                      f"RA={m[0]:+7.2f}° Dec={m[1]:+7.2f}° | contrapeso {p['cw_el']:+5.1f}° | error {err:.3f}°")
                last_print = now
            STATE["it"] = f"{MODO_TXT[modo]} | error {err:.3f} deg | contrapeso {name} | hasta {_hhmm(seg_end)}"
            t1, user = time.time(), False
            while time.time() - t1 < SEGUIR_PERIODO_S:
                ret, frame = cap.read()
                if not ret:
                    wd_check(mount)
                    continue
                if _show(frame, f"SIGUIENDO {modo_txt(src, modo)}  El {el:.1f}  error {err:.3f} deg  "
                                "[f]=terminar  [espacio]=PARADA") == ord("f"):
                    user = True
                    break
            if user:
                result = "usuaria"
                break
    finally:
        t_stop = time.time()
        mount.stop()
        clear_envelope()
        fp.close()
        if t_acq is not None:
            stats["t_track"] += t_stop - t_acq
    pump(cap, SETTLE_S, "seguimiento detenido")
    return result


# ---------- (34) SEGUIR POR PASOS: apunta una vez por minuto y queda detenida entre medio ----------
def _comprobar_quieta(mount, axes, ref_enc, stats):
    """(34) Entre pasos la montura debe estar DETENIDA (tracking apagado, P = 0). Si los encoders se alejaron más de
    SEGUIR_QUIETA_DEG de donde terminó el paso: frena y vuelve a leer SEGUIR_RELECTURAS veces. Si las relecturas están
    donde debían, era una lectura mala (se anota y se sigue, como en la 32); si no, PARADA."""
    enc = axes.read()
    d = float(np.max(np.abs(enc - ref_enc)))
    if d <= SEGUIR_QUIETA_DEG:
        return
    raw0 = enc.copy()
    mount.stop()
    reads = []
    for _ in range(SEGUIR_RELECTURAS):
        time.sleep(SEGUIR_RELECTURA_S)
        wd_feed()
        reads.append(axes.read())
    ds = [float(np.max(np.abs(r - ref_enc))) for r in reads]
    fmt = lambda v: f"({v[0]:+.4f}°, {v[1]:+.4f}°)"
    detalle = (f"montura detenida entre pasos: encoders {fmt(raw0)} ({d:.3f}° de donde terminó el paso, "
               f"{fmt(ref_enc)}); relecturas a " + ", ".join(f"{x:.3f}°" for x in ds))
    if max(ds) <= SEGUIR_QUIETA_DEG:
        now = time.time()
        stats.setdefault("descartes", []).append(now)
        rec = [t for t in stats["descartes"] if now - t <= SEGUIR_REANUDAR_VENTANA_S]
        log_evento("lectura de encoders anómala DESCARTADA en el seguimiento: " + detalle)
        print(f"  ⚠ {_hhmm(now, True)} Lectura de encoders anómala descartada ({d:.2f}°; al volver a leer, "
              f"{max(ds):.3f}°). Se sigue. Detalle en {EVENTOS_LOG}.")
        if len(rec) > SEGUIR_DESCARTES_MAX:
            emergency_stop(mount)
            log_evento(f"PARADA: {len(rec)} lecturas anómalas en {SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min")
            raise UnsafePosition(f"PARADA: {len(rec)} lecturas de encoders anómalas en "
                                 f"{SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min (máx. {SEGUIR_DESCARTES_MAX}): la "
                                 "comunicación con la montura no es confiable.")
        return
    emergency_stop(mount)
    log_evento("PARADA: la montura se movió SOLA entre pasos del seguimiento: " + detalle)
    raise UnsafePosition(f"PARADA: la montura se movió SOLA {max(ds):.2f}° mientras debía estar detenida entre dos "
                         "apuntamientos. ¿Otro programa usó el puerto (p. ej. el cron del equipo con un GOTO)? ¿El "
                         "tracking del control de mano quedó encendido? ¿Se movió con las flechas del control de mano? "
                         "Se mandó la parada (M + P = 0).")


def _pausa_seguir(mount, cap, axes, ref_enc, seconds, texto, stats, hook=None):
    """(34) Espera entre apuntamientos con la montura detenida: atiende las teclas ([f] terminar, [espacio] PARADA,
    [q] abortar) y cada SEGUIR_QUIETA_CHECK_S comprueba que no se mueva sola. Devuelve True si se apretó [f]."""
    t0 = time.time()
    last = t0
    while time.time() - t0 < seconds:
        ret, frame = cap.read()
        if ret:
            if _show(frame, texto) == ord("f"):
                return True
        else:
            wd_check(mount)
        if time.time() - last >= SEGUIR_QUIETA_CHECK_S:
            last = time.time()
            _comprobar_quieta(mount, axes, ref_enc, stats)
            if hook is not None:
                hook(last)
    return False


def track_segment_pasos(mount, cap, axes, kin, pm, src, side, name, seg_end, final, stats, run_label):
    """(34) Sigue el objetivo desde la pose actual hasta seg_end APUNTANDO cada SEGUIR_APUNTE_S: lleva los ejes a la pose
    del objetivo dentro de SEGUIR_ADELANTO_S (follow_path corto, mismas capas que un traslado) y deja la montura detenida
    hasta el minuto siguiente. Devuelve "fin", "limite" o "usuaria" ([f]), como track_segment."""
    t_start = time.time()
    print(f"  Siguiendo con el contrapeso al {name} hasta las {_hhmm(seg_end)}: un apuntamiento cada "
          f"{SEGUIR_APUNTE_S:.0f} s ([f] {_donde()} = terminar, [espacio] = PARADA)")
    STATE.update(marker=f"SEGUIMIENTO {src['nombre']}", it=None)
    new = not os.path.exists(SEGUIR_LOG)
    fp = open(SEGUIR_LOG, "a", newline="", encoding="utf-8")
    wr = csv.writer(fp)
    if new:
        wr.writerow(["corrida"] + _TRACK_COLS)
    acquired, t_acq, result, modo_prev, n = False, None, None, None, 0
    t_sched, rapido_prev = t_start, False
    ctx = dict(d=None, modo=None, el=None)

    def err_now(t, m):
        """Error (°) entre donde apunta el plato según el modelo y donde está el objetivo AHORA."""
        _, az, el, _, modo = source_pose(src, t, side, pm)
        d = azel_vec(az, el)
        ctx.update(d=d, modo=modo, el=el)
        return float(np.hypot(*dir_err_deg(pm.direction(m), d)))

    def hook(t):
        m = kin.mech(axes.read())
        e = err_now(t, m)
        if acquired:
            stats["err"].append(e)
            stats["el_min"] = min(stats["el_min"], ctx["el"])
        if SEGUIR_HOOK is not None:
            SEGUIR_HOOK(t, ctx["d"], acquired)

    try:
        while True:
            wd_check(mount)
            now = time.time()
            if now >= seg_end - 1.0:
                result = "fin" if final else "limite"
                break
            # ¿El objetivo se mueve rápido? (fuente ~0.26°/min; plano galáctico a El 30° hasta ~3°/min unos minutos)
            intervalo = SEGUIR_APUNTE_S
            if SEGUIR_APUNTE_RAPIDO_S:
                Ta, _, _, oka, _ = source_pose(src, now, side, pm)
                Tb, _, _, okb, _ = source_pose(src, min(now + SEGUIR_APUNTE_S, seg_end), side, pm)
                if oka and okb and float(np.max(np.abs(Tb - Ta))) > SEGUIR_PASO_RAPIDO_DEG:
                    intervalo = SEGUIR_APUNTE_RAPIDO_S
            rapido = intervalo < SEGUIR_APUNTE_S
            if rapido != rapido_prev:
                print(f"  {_hhmm(now, True)} el objetivo se mueve " + ("RÁPIDO (> " if rapido else "lento de nuevo (< ")
                      + f"{SEGUIR_PASO_RAPIDO_DEG}° por minuto): se apunta cada {intervalo:.0f} s")
                rapido_prev = rapido
            adelanto = SEGUIR_ADELANTO_S * intervalo / SEGUIR_APUNTE_S
            t_obj = min(now + adelanto, seg_end)                  # nunca más allá de lo planificado y revisado
            T, az, el, ok, modo = source_pose(src, t_obj, side, pm)
            if not ok:
                emergency_stop(mount)
                raise UnsafePosition("PARADA: el modelo dejó de encontrar la pose del objetivo")
            if modo != modo_prev:
                ha_s, dec_s = source_hadec(src, now)
                az_s, el_s = hadec_to_azel(ha_s, dec_s)
                if modo_prev is not None:
                    stats["cambios_obj"] += 1
                if modo == "fuente":
                    print(f"  ▶ {_hhmm(now, True)} OBJETIVO: {src['nombre']}"
                          + (f" (El={el_s:.1f}° ≥ {SEGUIR_EL_LIMITE_DEG:.0f}°)" if SEGUIR_LIMITE_ACTIVO else ""))
                else:
                    print(f"  ▶ {_hhmm(now, True)} OBJETIVO: {modo_txt(src, modo)}, Az={az:.1f}° El={el:.1f}° "
                          f"({src['nombre']} bajo El {SEGUIR_EL_LIMITE_DEG:.0f}°: Az={az_s:.1f}° El={el_s:.1f}°)")
                modo_prev = modo
            m0 = kin.mech(axes.read())
            e_antes = err_now(now, m0)
            if acquired:
                stats["err"].append(e_antes)
                stats["el_min"] = min(stats["el_min"], ctx["el"])
            paso = T - m0
            # Que la montura no se movió sola entre pasos ya lo revisa _comprobar_quieta (cada 2 s). Aquí solo se limita
            # el TAMAÑO del paso: el objetivo puede avanzar más rápido que la fuente (plano galáctico a El 30°, cambio
            # de objetivo), pero un salto de más de SEGUIR_PASO_MAX_DEG no se hace con un paso (track_window termina el
            # tramo antes de un salto así y se hace un traslado).
            if acquired and float(np.max(np.abs(paso))) > SEGUIR_PASO_MAX_DEG:
                emergency_stop(mount)
                raise UnsafePosition(f"PARADA: el apuntamiento pediría mover un eje {np.max(np.abs(paso)):.2f}° (máx. "
                                     f"{SEGUIR_PASO_MAX_DEG}° por paso): el objetivo saltó o la montura no está donde "
                                     "se la dejó.")
            text = f"apuntamiento {n + 1} -> {modo_txt(src, modo)}"
            try:
                check_path([m0, T], text)
                follow_path(mount, cap, axes, [kin.enc(T)], text, tol=SEGUIR_PASO_TOL_DEG, rate=SEGUIR_PASO_RATE,
                            min_rate=SEGUIR_PASO_MIN_RATE, min_step=0.0, quiet=True)
            except UnsafePosition as e:
                if abs(kin.mech(axes.read())[0]) >= 90.0 + HC_RA_LIMIT_DEG - 1.0:
                    raise UnsafePosition(f"{e} El giro de RA está en el LÍMITE DE RA DEL CONTROL DE MANO (±"
                                         f"{90.0 + HC_RA_LIMIT_DEG:.0f}°): el control de mano frenó los motores ('slew "
                                         "warning'). Revisa HC_RA_LIMIT_DEG y los límites del control de mano.") from e
                raise
            n += 1
            ref_enc = axes.read()
            m = kin.mech(ref_enc)
            if float(np.max(np.abs(m - T))) > 0.05:
                emergency_stop(mount)
                raise UnsafePosition(f"PARADA: el apuntamiento quedó a {np.max(np.abs(m - T)):.3f}° de la pose pedida")
            t_now = time.time()
            e_desp = err_now(t_now, m)
            if not acquired:
                acquired, t_acq = True, t_now
                print(f"  Apuntado a las {_hhmm(t_now, True)} ({t_now - t_start:.0f} s después de llegar). Desde ahora, "
                      f"un apuntamiento cada {SEGUIR_APUNTE_S:.0f} s.")
            else:
                stats["err"].append(e_desp)
            if SEGUIR_HOOK is not None:
                SEGUIR_HOOK(t_now, ctx["d"], acquired)
            wr.writerow([run_label, datetime.fromtimestamp(t_now, timezone.utc).isoformat(timespec="seconds"),
                         src["nombre"], modo, name, "", "", f"{az:.4f}", f"{el:.4f}", f"{T[0]:.4f}", f"{T[1]:.4f}",
                         f"{m[0]:.4f}", f"{m[1]:.4f}", f"{e_desp:.4f}", "", "", int(acquired),
                         f"{paso[0]:.4f}", f"{paso[1]:.4f}", "pasos"])
            fp.flush()
            p = pose_info(m)
            print(f"    {_hhmm(t_now, True)}  apuntado a {MODO_TXT[modo]} Az={az:6.2f}° El={el:5.2f}° | movió "
                  f"RA {paso[0]:+.3f}° Dec {paso[1]:+.3f}° | ejes RA={m[0]:+7.2f}° Dec={m[1]:+7.2f}° | contrapeso "
                  f"{p['cw_el']:+5.1f}° | desfase antes {e_antes:.3f}° -> ahora {e_desp:.3f}°")
            STATE["it"] = f"{MODO_TXT[modo]} | apuntamiento {n} | contrapeso {name} | hasta {_hhmm(seg_end)}"
            t_sched = max(t_sched + intervalo, t_now - intervalo)
            t_next = max(t_now + min(5.0, intervalo / 2.0), t_sched)
            wait = min(t_next, seg_end) - time.time()
            if wait > 0 and _pausa_seguir(mount, cap, axes, ref_enc, wait,
                                          f"SIGUIENDO {modo_txt(src, modo)}  proximo apuntamiento {_hhmm(t_next, True)}  "
                                          "[f]=terminar  [espacio]=PARADA", stats, hook):
                result = "usuaria"
                break
    finally:
        t_stop = time.time()
        mount.stop()
        clear_envelope()
        fp.close()
        if t_acq is not None:
            stats["t_track"] += t_stop - t_acq
    pump(cap, SETTLE_S, "seguimiento detenido")
    return result


def _corte_reanudable(mount, axes, e, stats):
    """(30) Después de un corte del USB (ya reconectado) o de una parada del perro guardián durante el seguimiento:
    confirma con los encoders que la montura quedó DETENIDA y que no saltaron. Devuelve el motivo (texto) para
    reanudar; si no se puede reanudar, lanza la PARADA (la corrida termina como en la 29)."""
    tipo = "un corte de la conexión USB" if isinstance(e, CommLost) else "una parada del perro guardián"
    print(f"\n⛔ {e}")
    clear_envelope()
    if not SEGUIR_REANUDAR or (isinstance(e, CommLost) and not e.recovered):
        raise e
    now = time.time()
    stats["cortes"].append(now)
    rec = [t for t in stats["cortes"] if now - t <= SEGUIR_REANUDAR_VENTANA_S]
    if len(rec) > SEGUIR_REANUDAR_MAX:
        log_evento(f"NO se reanuda: {len(rec)} cortes en {SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min")
        raise UnsafePosition(f"PARADA: {len(rec)} cortes en {SEGUIR_REANUDAR_VENTANA_S / 60:.0f} min (máx. "
                             f"{SEGUIR_REANUDAR_MAX}): el USB o la cámara fallan demasiado seguido; NO se reanuda.")
    before = None if axes._last is None else axes._last.copy()
    print("  Verificando con los encoders que la montura quedó detenida...")
    st = mount.verify_stopped()
    WD["trip"] = None                 # el perro guardián pudo dispararse mientras se reconectaba: ya se verificó
    wd_feed()
    report_stop_state(st)
    if st is not True:
        raise UnsafePosition("PARADA: después del corte no se pudo confirmar que la montura esté detenida; "
                             "NO se reanuda el seguimiento.")
    after = axes.read()
    if before is not None:
        salto = float(np.max(np.abs(after - before)))
        if salto > LINK_MAX_SALTO_DEG:
            raise UnsafePosition(f"PARADA: durante el corte los encoders cambiaron {salto:.1f}° (máx. "
                                 f"{LINK_MAX_SALTO_DEG:.0f}°): ¿se reinició el control de mano? NO se reanuda.")
        print(f"  Durante el corte la montura se movió {salto:.2f}° (encoders). Corte n.° {len(stats['cortes'])}.")
    return tipo


def seguir_fuente(mount, cap, axes, kin, pm, src, minutos, run_label):
    """Sigue la fuente `minutos` minutos (o hasta que no se pueda), con la regla de elevación (23) y cambio de
    lado del pilar / de objetivo si hace falta."""
    t0 = time.time()
    sin_fin = minutos is None                    # (34) hasta que la usuaria lo detenga
    t_end = float("inf") if sin_fin else t0 + 60.0 * minutos
    ha, dec = source_hadec(src, t0)
    az, el = hadec_to_azel(ha, dec)
    print(f"\n=== SEGUIMIENTO: {src['nombre']} (RA={src['ra']:.4f}° Dec={src['dec']:+.4f}°, ICRS) ===")
    print(f"  Ahora ({_hhmm(t0)}): Az={az:.1f}° El={el:.1f}° | HA={ha / 15.0:+.2f} h | tránsito "
          + (f"hace {ha / 15.0 * 60:.0f} min" if ha > 0 else f"en {-ha / 15.0 * 60:.0f} min")
          + f" (El máx. {90.0 - abs(SITE_LAT_DEG - dec):.1f}°)")
    if SEGUIR_LIMITE_ACTIVO:
        ho, do, modo = objetivo_hadec(src, t0)
        azo, elo = hadec_to_azel(ho, do)
        print(f"  Regla de elevación (programa del equipo, limit_angle): si {src['nombre']} está bajo "
              f"El {SEGUIR_EL_LIMITE_DEG:.0f}°, se sigue el plano galáctico a El {SEGUIR_EL_LIMITE_DEG:.0f}° (el punto "
              "más cercano en Az) o el cénit.")
        print(f"  Objetivo ahora: {modo_txt(src, modo)} (Az={azo:.1f}° El={elo:.1f}°)")
    if sin_fin:
        print(f"  Tiempo pedido: SIN FIN. Para terminar: [f] (vuelve a la pose de partida) o [q] / Ctrl+C (se detiene "
              f"donde está), {_donde()}. | {pm.describe()}")
    else:
        print(f"  Tiempo pedido: {minutos:.0f} min (hasta las {_hhmm(t_end)}) | {pm.describe()}")
    if SEGUIR_MODO == "pasos":
        print(f"  Modo de seguimiento: APUNTA cada {SEGUIR_APUNTE_S:.0f} s a donde estará el objetivo en "
              f"{SEGUIR_ADELANTO_S:.0f} s y queda DETENIDA entre medio (se comprueba cada {SEGUIR_QUIETA_CHECK_S:.0f} s "
              "que no se mueva sola).")
    else:
        print(f"  Modo de seguimiento: CONTINUO (velocidad corregida cada {SEGUIR_PERIODO_S:.0f} s).")
    if SEGUIR_LIMITE_HC:
        print(f"  ⚠ Límite de RA del CONTROL DE MANO: {HC_RA_LIMIT_DEG:.0f}° más allá de la barra horizontal (giro de RA "
              f"±{90.0 + HC_RA_LIMIT_DEG:.0f}°). Cada tramo termina antes de ±{hc_ra_max():.0f}° y se cambia de lado.\n"
              "    Si cambiaste los límites en el control de mano ('Límite Este AR' / 'Límite Oeste AR'),\n"
              "    pon el mismo valor en HC_RA_LIMIT_DEG; si no, el control de mano frena el seguimiento.")
    else:
        print("  ⚠ SEGUIR_LIMITE_HC = False: NO se planifica con el límite de RA del control de mano (como la 31).")
    stats = dict(err=[], t_track=0.0, cambios=0, tramos=0, traslados_obj=0, cambios_obj=0, el_min=90.0, cortes=[],
                 descartes=[])
    reason, moved, prev_side = "tiempo cumplido", False, None
    reanudar = None                      # (30) motivo, si el tramo anterior se cortó (USB / perro guardián)
    while time.time() < t_end - SEGUIR_MIN_TRAMO_S:
        now = time.time()
        t_plan_end = min(t_end, now + 3600.0 * SEGUIR_HORIZONTE_H)    # (34) sin fin: se planifica por tramos
        print(f"  Lados del pilar posibles ({_hhmm(now)}):")
        best = choose_side(src, pm, now, t_plan_end, prev_side)
        if best is None:
            reason = "no hay lado del pilar desde el que se pueda seguir el objetivo ahora"
            break
        t_fin, side, name, why, t_plan = best
        final = why is None and t_fin >= t_end
        if why is None and not final:
            why = f"fin de lo planificado ({SEGUIR_HORIZONTE_H:.0f} h): se vuelve a planificar"
        modo = objetivo_hadec(src, t_plan, refresh=False)[2]
        if reanudar is not None:
            txt = (f"REANUDAR el seguimiento después de {reanudar}: {modo_txt(src, modo)} con el contrapeso al {name} "
                   f"(traslado seguro) hasta las {_hhmm(t_fin)}")
            if SEGUIR_DESATENDIDO or not CONFIRMAR:
                ok = auto_confirm(cap, txt, SEGUIR_REANUDAR_ESPERA_S)
            else:
                ok = ask_key(cap, txt + " [c]=continuar [f]=terminar", ("c", "f")) == "c"
            if not ok:
                reason = f"terminado por la usuaria después de {reanudar}"
                break
            print(f"  Se REANUDA el seguimiento ({_hhmm(time.time(), True)}).")
            log_evento(f"seguimiento REANUDADO después de {reanudar}")
            if prev_side is not None and side != prev_side:
                stats["cambios"] += 1
            reanudar = None
        elif stats["tramos"] == 0:
            txt0 = (f"Traslado a {modo_txt(src, modo)} con el contrapeso al {name} (Dec->polo, RA, Dec) "
                    f"y seguimiento hasta las {_hhmm(t_fin)}")
            if SEGUIR_DESATENDIDO or not CONFIRMAR:
                if not auto_confirm(cap, txt0):
                    reason = "terminado por la usuaria (no continuó)"
                    break
            elif CONFIRM_MOVES:
                wait_confirm(cap, txt0)
        else:
            if not SEGUIR_CAMBIO_LADO:
                reason = "llegó a un límite (SEGUIR_CAMBIO_LADO = False)"
                break
            salto = t_plan > now
            if salto and side != prev_side:
                txt = (f"CAMBIO DE OBJETIVO Y DE LADO DEL PILAR: ¿trasladarse a {modo_txt(src, modo)} con el "
                       f"contrapeso al {name} (traslado por el polo) y seguir hasta las {_hhmm(t_fin)}?")
            elif salto:
                txt = (f"CAMBIO DE OBJETIVO: ¿trasladarse a {modo_txt(src, modo)} (contrapeso al {name}, "
                       f"traslado por el polo) y seguir hasta las {_hhmm(t_fin)}?")
            else:
                txt = (f"CAMBIO DE LADO DEL PILAR: ¿pasar al contrapeso al {name} (traslado por el polo) y "
                       f"seguir {modo_txt(src, modo)} hasta las {_hhmm(t_fin)}?")
            if SEGUIR_DESATENDIDO or not CONFIRMAR:
                k = "c" if auto_confirm(cap, txt) else "f"
            else:
                k = ask_key(cap, txt + " [c]=continuar [f]=terminar", ("c", "f"))
            if k != "c":
                reason = "terminado por la usuaria (no continuó)"
                break
            if side != prev_side:
                stats["cambios"] += 1
                print(f"  Cambio de lado del pilar: contrapeso al {name}")
            if salto:
                stats["traslados_obj"] += 1
                print(f"  Traslado al nuevo objetivo: {modo_txt(src, modo)}")
        pose, _, _, ok, modo = source_pose(src, max(time.time(), t_plan), side, pm)
        if not ok:
            reason = "el modelo no encuentra la pose del objetivo"
            break
        STATE.update(marker=f"SEGUIMIENTO {src['nombre']}", it="traslado")
        try:
            move_to_pose(mount, cap, axes, kin, pose, f"-> {modo_txt(src, modo)} (contrapeso al {name})")
            moved = True
            check_consistency(mount, kin, axes, src["nombre"])
            stats["tramos"] += 1
            prev_side = side
            seg = track_segment_pasos if SEGUIR_MODO == "pasos" else track_segment
            res = seg(mount, cap, axes, kin, pm, src, side, name, t_fin, final, stats, run_label)
        except (CommLost, WatchdogTrip) as e:
            moved = True
            reanudar = _corte_reanudable(mount, axes, e, stats)     # si no se puede reanudar, relanza la PARADA
            continue
        if res == "usuaria":
            reason = "terminado por la usuaria ([f])"
            break
        if res == "fin":
            break
        print(f"  El tramo terminó a las {_hhmm(time.time())}: {why}")
    e = np.array(stats["err"])
    print(f"\n=== FIN DEL SEGUIMIENTO ({reason}) ===")
    if stats["cortes"]:
        print(f"  Cortes durante el seguimiento (USB / perro guardián), todos reanudados: {len(stats['cortes'])} "
              f"(detalle en {EVENTOS_LOG})")
    if stats["descartes"]:
        print(f"  Lecturas de encoders anómalas descartadas (al volver a leer estaban bien): {len(stats['descartes'])} "
              f"(detalle en {EVENTOS_LOG})")
    print(f"  Seguido {stats['t_track'] / 60.0:.1f} min en {stats['tramos']} tramo(s), "
          f"{stats['cambios']} cambio(s) de lado del pilar, {stats['traslados_obj']} traslado(s) por salto del "
          f"objetivo, {stats['cambios_obj']} paso(s) sin parar entre {src['nombre']} y el plano galáctico")
    if e.size:
        if SEGUIR_MODO == "pasos":
            print(f"  Desfase entre donde apunta el plato (según el modelo) y el objetivo: RMS {np.sqrt(np.mean(e ** 2)):.3f}° "
                  f" máx {e.max():.3f}° | El mínima del objetivo {stats['el_min']:.1f}°")
            print(f"    (con un apuntamiento cada {SEGUIR_APUNTE_S:.0f} s el objetivo se adelanta y se atrasa ~"
                  f"{SEGUIR_APUNTE_S / 2 / 240:.2f}° entre apuntamientos: es lo esperado)")
        else:
            print(f"  Error de seguimiento (ya enganchado; pose de los ejes vs. la que pide el modelo): "
                  f"RMS {np.sqrt(np.mean(e ** 2)):.3f}°  máx {e.max():.3f}° | El mínima del objetivo "
                  f"{stats['el_min']:.1f}°")
    print("  Esto mide qué tan bien la montura siguió al MODELO. El error real de apuntamiento al cielo es además el del "
          "modelo (~1° en los marcadores).")
    print(f"  Registro: {SEGUIR_LOG}")
    return moved


def seguir_main(mount, cap, detector, K, D, axes, pm, data, run_label, minutos):
    """Modo seguir: (si hace falta) mide el índice de la sesión con marcadores y sigue FUENTE."""
    moved = False
    mine = [p for p in converged_poses(data) if p["sesion"] == pm.sesion]
    need = SEGUIR_MEDIR_INDICE == "siempre" or (SEGUIR_MEDIR_INDICE == "si_falta" and pm.sesion not in pm.idx)
    if pm.sesion in pm.idx and not need:
        print(f"Índice de la sesión {pm.sesion}: medido con {len(mine)} poses (la última a las "
              f"{max(p['utc'] for p in mine)} UTC).\n  ⚠ Si apagaste la montura después de eso, aborta con [q] y "
              "corre con --nueva-sesion (el índice cambia en cada encendido).")
    if need:
        if SEGUIR_MEDIR_INDICE == "nunca":
            raise RuntimeError(f"La sesión {pm.sesion} no tiene índice medido y SEGUIR_MEDIR_INDICE = 'nunca'.")
        print(f"\nLa sesión {pm.sesion} no tiene índice medido: se mide con "
              + ", ".join(marker_label(m, sd) for m, sd in SEGUIR_MARCADORES_INDICE) + " antes de seguir la fuente.")
        ok = 0
        for mid, sd in SEGUIR_MARCADORES_INDICE:
            label = marker_label(mid, sd)
            try:
                rec = align_to_marker(mount, cap, detector, K, D, mid, (0.0, 0.0), np.zeros(2), sd, pm)
            except ValueError as e:
                print(f"\n⚠ Se OMITE {label}: {e}")
                continue
            except UnsafePosition:
                raise
            except RuntimeError as e:
                clear_envelope()
                moved = True
                print(f"\n⚠ {label}: {e}")
                continue
            moved = True
            append_data(data, _data_entry(session_label(), run_label, rec, "Prueba34M seguir (índice)", par=par_tag()))
            if rec["converged"]:
                ok += 1
                pm.refit_session(converged_poses(data))
                print(f"  Índice de la sesión: {pm.describe()}")
        if not ok:
            print("\n✗ No convergió ningún marcador: no se conoce el índice de esta sesión. No se sigue la fuente.")
            return moved
    CTX["mid"] = None
    return seguir_fuente(mount, cap, axes, CTX["kin"], pm, FUENTE, minutos, run_label) or moved


def _close(mount, cap):
    wd_stop()
    if mount is not None:
        mount.close()
    cap.release()
    if CTX.get("keys") is not None:          # (31) la consola vuelve a su modo normal
        CTX["keys"].close()
        CTX["keys"] = None
    else:
        cv2.destroyAllWindows()


def _corrida(mode, minutos=None):
    """La corrida (lo que era main() hasta la 32). `mode` ya viene resuelto con MODE_ALIASES."""
    if mode == "home":
        print("La 19 no usa el modo 'home': alinea con el control de mano y corre centro | desplazada | calibrar.")
        return
    center = None
    if mode == "paralaje_desplazada":
        center = load_json(PARALLAX_CENTER_FILE)
        if center is None or not center.get("markers"):
            print(f"✗ No hay {PARALLAX_CENTER_FILE}: primero corre el paso 1 con la cámara al centro "
                  "(python main.py centro).")
            return
    par_desc = setup_parallax(mode)
    CTX["par_desc"] = f"{mode}: {par_desc}"
    print(f"MODO: {mode}\nParalaje: {par_desc}")
    if mode == "paralaje_centro":
        print("  Paso 1: la cámara debe estar en el CENTRO del plato y mirando paralela a su eje.")
    elif mode == "paralaje_desplazada":
        print(f"  Paso 2: cámara en su posición definitiva. Se usan las poses del paso 1 ({center.get('utc')}).")

    data, K, D = V.load_calibration(V.CALIB_FILE)
    CTX["keys"] = None
    if mode == "seguir" and SEGUIR_SIN_CAMARA:
        # (31) sin cámara ni ventana: teclas y monitoreo en la consola
        try:
            keys = open_console_keys()
        except RuntimeError as e:
            print(f"✗ {e}")
            return
        import atexit
        atexit.register(keys.close)          # la consola vuelve a la normalidad aunque el programa se caiga
        CTX["keys"] = keys
        cap = ConsoleCap()
        print("SEGUIR SIN CÁMARA (SEGUIR_SIN_CAMARA = True): no se abre la cámara ni la ventana de video.\n"
              "  Teclas en ESTA consola, sin Enter: [c] continuar, [f] terminar el seguimiento, [espacio] PARADA, "
              "[q] abortar (Ctrl+C también aborta).")
    else:
        cap, w, h = V.open_camera()
        V.diagnose_calibration(data, K, D, w, h)
        # (34, 17-12-2026) Sin cámara estos modos no sirven: se detiene ANTES de abrir el puerto (no se mueve nada).
        ok_cam, fr = cap.read() if w > 0 and h > 0 else (False, None)
        if not ok_cam or fr is None:
            cap.release()
            print(f"✗ No se pudo abrir la cámara (resolución {w}x{h}, sin imagen): el modo {mode} la necesita para ver "
                  "los marcadores. No se movió nada.\n  Revisa que esté conectada (Linux: ls /dev/video*) y que ningún "
                  "otro programa la use. Solo 'seguir' funciona sin cámara.")
            return
        if (w, h) != (V.FRAME_W, V.FRAME_H):
            cap.release()
            print(f"✗ La cámara entregó {w}x{h} y la calibración de la cámara es de {V.FRAME_W}x{V.FRAME_H}: los ángulos "
                  "a los marcadores saldrían mal. No se movió nada.")
            return
    detector = V.make_detector()

    # ---- CAPA 1: comunicación ----
    try:
        mount = Mount(PORT, precise=PRECISE)
    except serial.SerialException as e:
        print(f"✗ No se pudo abrir {resolve_port()} (PORT={PORT!r}): {e}\n  ¿Otro programa tiene el puerto abierto "
              "(en Linux: sudo fuser -v /dev/ttyUSB0)? ¿Está conectado el adaptador? ¿Cambió el COM?")
        _close(None, cap)
        return
    if not mount.ping():
        print(f"✗ La montura no responde en {mount.port}. Revisa el control de mano (¿error de motor? apágala y "
              "enciéndela en HOME), que ningún otro programa use el puerto y el cable.")
        _close(mount, cap)
        return
    print(f"Montura responde en {mount.port}. Si el USB se desconecta, el puerto se reabre solo y se manda la parada "
          f"(eventos en {EVENTOS_LOG}).")
    log_evento(f"inicio ({mode}) en {mount.port}")
    CTX.update(detector=detector, K=K, D=D, mount=mount, cap=cap, hc_ok=False)
    wd_start(mount)
    print(f"Perro guardián activo: frena la montura si el programa se detiene más de {WATCHDOG_S:.1f} s.")

    print(f"Centro del plato en marco cámara (m): {DISH_OFFSET_CAM} | servo: {SERVO_TARGET}")
    print("Paralaje esperado: " + "  ".join(f"{d} m -> {V.parallax_deg(d):.2f}°" for d in (1.0, 1.6, 2, 3)))

    try:
        prev_tracking = mount.get_tracking()
        print(f"Tracking previo: {prev_tracking} -> se apaga durante la calibración")
        mount.set_tracking(0)
        if SYNC_MOUNT_CLOCK:
            mount.sync_clock_and_site(SITE_LAT_DEG, SITE_LON_DEG)
            print("Hora UTC y sitio escritos en la montura.")
        loc = mount.get_location()
        print(f"Sitio en la montura: {loc} | sitio en este script: ({SITE_LAT_DEG}, {SITE_LON_DEG})")
        if ALINEACION_NATIVA:
            ra0, dec0 = mount.get_radec()
            az0, el0 = radec_to_azel(ra0, dec0)
            print(f"Posición según el CONTROL DE MANO (se usa solo para VERIFICAR): RA={ra0:.3f} Dec={dec0:.3f} "
                  f"(Az={az0:.3f} El={el0:.3f})")
        else:
            print("SIN ALINEACIÓN NATIVA (ALINEACION_NATIVA = False): el control de mano NO se usa; referencia = "
                  "posición índice + encoders.")
            try:
                r = mount._send("J", nbytes=1)
                print(f"  (info) control de mano alineado: {('sí' if r[:1] == bytes([1]) else 'no') if r else '?'}")
            except Exception as e:
                print(f"  (info) 'J' sin respuesta: {e}")
            try:
                ra0, dec0 = mount.get_radec()
                print(f"  (info) lo que reporta el control de mano: RA={ra0:.3f}° Dec={dec0:.3f}° (no se usa)")
            except Exception as e:
                print(f"  (info) el control de mano no entrega RA/Dec ({e}); no se necesita.")
        axes = AxisReader(mount)
        CTX["axes"] = axes
    except RuntimeError as e:
        print(f"✗ {e}")
        emergency_stop(mount)
        _close(mount, cap)
        return

    HISTORY_PREV[:] = load_history()
    if HISTORY_PREV:
        pm = HISTORY_PREV[-1]["mean_offset"]
        print(f"Offset medio de la corrida anterior ({HISTORY_PREV[-1].get('utc')}): "
              f"RA={pm['ra']:+.3f}°  Dec={pm['dec']:+.3f}°  | corridas en el historial: {len(HISTORY_PREV)}")

    records, learned, errors = {}, np.zeros(2), []
    at_marker = False
    # ---- 21: SUR por los dos lados + datos acumulados + modelo de apuntamiento (solo en "calibrar") ----
    pm, data = None, None
    if mode == "calibrar":
        sequence = list(SEQUENCE_CAL)
        data = load_data()
        print(f"Datos de apuntamiento: {len(converged_poses(data))} poses convergidas en "
              f"{DATA_STATE['file']} | sesión de hoy: {session_label()}")
        if USE_POINTING_MODEL:
            pm = build_pointing_model(data)
    elif mode == "seguir":
        sequence = []
        data = load_data()
        print(f"Datos de apuntamiento: {len(converged_poses(data))} poses convergidas en "
              f"{DATA_STATE['file']} | sesión de hoy: {session_label()}")
        pm = build_pointing_model(data)
        try:
            minutos = float(minutos) if minutos is not None else SEGUIR_MIN_DEFAULT
        except ValueError:
            minutos = SEGUIR_MIN_DEFAULT
        print(f"Fuente: {FUENTE['nombre']} | seguimiento pedido: "
              + ("SIN FIN (hasta que lo detengas)" if minutos is None else f"{minutos:.0f} min"))
    elif mode == "verificar":
        # (28) se apunta con la calibración ANTERIOR congelada (términos + índice de la corrida de referencia)
        sequence = list(VERIF_SEQUENCE or SEQUENCE_CAL)
        data = load_data()
        ref = find_reference_run(data)
        pm = build_pointing_model(data)
        if ref[0] is not None:
            c_ref = fit_pointing([dict(p, sesion="ref") for p in ref[1]], fixed=pm.g)["idx"]["ref"]
            pm.idx[pm.sesion] = np.array(c_ref, float)
            ses_ref = sorted({p["sesion"] for p in ref[1]})
            print(f"VERIFICACIÓN contra la corrida {ref[0]} (sesión {', '.join(ses_ref)}, {len(ref[1])} poses): se apunta "
                  f"con esa calibración CONGELADA (el índice no se reajusta durante la verificación).\n  {pm.describe()}")
            if session_label() not in ses_ref:
                print(f"  La sesión de ahora ({session_label()}) es otra: el índice de la referencia no es el de este "
                      "encendido; si el marcador no se ve al llegar, lo encuentra la búsqueda.")
    else:
        sequence = [(mid, None) for mid in SEQUENCE_IDS]
    if sequence:
        print("Secuencia: " + " -> ".join(marker_label(mid, sd) for mid, sd in sequence))
    run_label = f"v34 {utc_now().isoformat(timespec='seconds')}"
    try:
        if mode == "verificar" and ref[0] is None:
            raise RuntimeError(f"No hay una calibración anterior en {DATA_STATE['file']} (corrida 'calibrar' con al "
                               f"menos {VERIF_REF_MIN_POSES} poses convergidas): corre primero calibrar. No se movió nada.")
        if mode == "seguir" and not pm.fitted:
            raise RuntimeError(f"No hay modelo de apuntamiento ajustado (se necesitan al menos {MODEL_MIN_POSES_FIT} poses "
                               f"convergidas en {DATA_FILE} o {MODEL_FILE}): corre primero la calibración. No se movió nada.")
        if mode == "seguir" and CTX.get("keys") is not None and (SEGUIR_MEDIR_INDICE == "siempre"
                                                                 or pm.sesion not in pm.idx):
            raise RuntimeError(f"SEGUIR SIN CÁMARA: la sesión {pm.sesion} no tiene el índice medido y sin cámara no se "
                               "pueden medir los marcadores. Corre antes 'calibrar' en este mismo encendido (o pon "
                               "SEGUIR_SIN_CAMARA = False). No se movió nada.")
        home, s = establish_reference(mount, cap, axes, center)
        CTX["kin"] = Kin(home, s)

        if mode == "seguir":
            at_marker = seguir_main(mount, cap, detector, K, D, axes, pm, data, run_label, minutos)

        if center is not None:
            at_marker = True
            rows = measure_parallax(mount, cap, detector, K, D, axes, center)
            if rows:
                report_parallax(rows, center)
                STATE.update(marker="PARALAJE MEDIDO", it=None)
                pump(cap, SUMMARY_S, "Paralaje medido")
            else:
                print("\n✗ No se midió ningún marcador.")

        for mid, side_req in (sequence if center is None else []):
            label = marker_label(mid, side_req)
            try:
                rec = align_to_marker(mount, cap, detector, K, D, mid, predict_offset(records), learned,
                                      side_req, pm)
            except ValueError as e:
                print(f"\n⚠ Se OMITE {label}: {e}")
                continue
            except UnsafePosition:
                raise                       # PARADA de seguridad: se corta TODA la corrida, no se sigue moviendo
            except RuntimeError as e:
                clear_envelope()
                at_marker = True
                print(f"\n⚠ {label}: {e}")
                continue
            at_marker = True
            records[record_key(mid, side_req)] = rec
            if data is not None and (mode != "verificar" or VERIF_GUARDAR_POSES):
                append_data(data, _data_entry(session_label(), run_label, rec, f"Prueba34M {mode}", par=par_tag()))
                rec["sesion"] = session_label()
            if mode == "verificar":
                pass                        # (28) calibración anterior CONGELADA: no se reajusta el índice
            elif pm is not None and rec["converged"]:
                pm.refit_session(converged_poses(data))
                print(f"  Índice de la sesión actualizado con lo medido: {pm.describe()}")
            elif pm is None and LEARN_OFFSET and rec["converged"]:
                errors.append(np.array(rec["pose_error_sky"]))
                learned = np.clip(np.mean(errors, axis=0), -LEARN_MAX_DEG, LEARN_MAX_DEG)
                print(f"  Corrección para los siguientes (grados de cielo): giro RA {learned[0]:+.2f}° "
                      f"| desde el polo {learned[1]:+.2f}°")
            if mode != "verificar":
                save_results(records, learned=learned)

        if records and mode == "verificar":
            if VERIF_GUARDAR_POSES:
                vdata = data
            else:                           # sin guardar: se compara con una copia en memoria
                vdata = dict(poses=list(data.get("poses", [])) + [
                    _data_entry(session_label(), run_label, r, "Prueba34M verificar") for r in records.values()])
            try:
                report_descalibracion(vdata, run_label, pm.g, "verificar", records, ref=ref)
            except (ValueError, np.linalg.LinAlgError) as e:
                print(f"⚠ No se pudo comparar con la calibración anterior: {e}")
            STATE.update(marker="VERIFICACION", it=None)
            pump(cap, SUMMARY_S, "Verificacion completa")
        elif records:
            out = save_results(records, final=True, learned=learned)
            mo, so = out["mean_offset"], out["std_offset"]
            STATE["off_mean"] = (mo["ra"], mo["dec"])
            print("\n=== RESUMEN POR MARCADOR ===")
            print(f"  {'marcador':12s} {'¿centrado?':12s} {'holgura RA / Dec':>18s}   pose de los ejes centrado (RA, Dec)")
            for r in records.values():
                pr = r.get("probe", {})
                bl = " / ".join(f"{pr[ax]['backlash_deg']:.2f}°" if ax in pr and pr[ax].get("backlash_deg") is not None
                                else "—" for ax in ("RA", "Dec"))
                pz = r.get("pose_dish_on_marker")
                print(f"  {r.get('label', r['name']):12s} {'sí' if r['converged'] else 'NO (aprox.)':12s} {bl:>18s}   "
                      + (f"({pz[0]:+.3f}°, {pz[1]:+.3f}°)" if pz is not None else "—"))
            print("  holgura = juego de los engranajes (backlash) medido con los pulsos de prueba.")
            print(f"  (Los offsets RA/Dec del formato antiguo siguen guardados en {OFFSETS_FILE}, pero ya no se usan para "
                  "apuntar: se apunta con el modelo de abajo.)")
            if data is not None:
                fit = None
                try:
                    fit = report_model(data, records, session_label())
                except (ValueError, np.linalg.LinAlgError) as e:
                    print(f"⚠ No se pudo ajustar el modelo de apuntamiento: {e}")
                if mode == "calibrar":      # (28) comparación con la calibración ANTERIOR
                    try:
                        report_descalibracion(data, run_label, fit["g"] if fit else (pm.g if pm else {}), "calibrar",
                                              records)
                    except (ValueError, np.linalg.LinAlgError) as e:
                        print(f"⚠ No se pudo comparar con la calibración anterior: {e}")
            if mode == "paralaje_centro":
                save_center_file(records, home, s, mount.p_enc)
            if VERIFY:
                verify(mount, cap, detector, K, D, learned, sequence, pm)
            STATE["marker"] = "RESUMEN FINAL"
            STATE["it"] = None
            pump(cap, SUMMARY_S, "Calibracion completa")

        if RETURN_TO and at_marker:
            park = CTX["start_pose"] if RETURN_TO == "inicio" else np.zeros(2)
            where = "la posición INICIAL" if RETURN_TO == "inicio" else "HOME"
            if CTX.get("park_indice"):           # (24) sin alineación: a la posición índice exacta
                park, where = np.zeros(2), "la posición ÍNDICE"
            if hc_problem(park):                 # (33) no volver más allá del límite de RA del control de mano
                park = np.array([np.sign(park[0]) * hc_ra_max(), park[1]], float)
                where += f" (con el giro de RA en {park[0]:+.0f}°, dentro del límite del control de mano)"
            STATE.update(marker=f"Volviendo a {where}", it="traslado")
            if CONFIRM_MOVES:
                wait_confirm(cap, f"Volver a {where} (Dec->polo, RA, Dec)")
            move_to_pose(mount, cap, axes, CTX["kin"], park, f"-> {where}")
        if mode == "paralaje_centro" and records:
            print("\nPASO 1 TERMINADO. NO apagues la montura, no sueltes los embragues y NO la vuelvas a alinear.\n"
                  "  Mueve la cámara a su posición definitiva y corre:\n"
                  "      python main.py desplazada")
    except KeyboardInterrupt:
        print("\nAbortado por el usuario.")
    except UnsafePosition as e:
        print(f"\n⛔ {e}\n   Se mandó la parada y la corrida se CORTÓ (no se sigue con otros marcadores); abajo se confirma con los encoders si la montura quedó detenida. "
              "Revisa la posición antes de volver a correr. Con REFERENCE_MODE='indice' la referencia se mantiene "
              "mientras no apagues la montura; con 'postura', déjala de nuevo en la postura de referencia.")
    except (RuntimeError, ValueError) as e:
        print(f"\n✗ {e}")
    finally:
        emergency_stop(mount)
        st_stop = mount.verify_stopped()           # (30) nunca se informa DETENIDA sin comprobarlo
        report_stop_state(st_stop)
        log_evento(f"fin ({mode}); detenida confirmada: {st_stop}")
        if RESTORE_TRACKING and prev_tracking is not None:
            try:
                mount.set_tracking(prev_tracking)
            except Exception:
                pass
        else:
            print("Tracking queda APAGADO (seguridad).")
        _close(mount, cap)


# ==========================================
# (33) SESIÓN, ARCHIVOS DE DATOS Y LOG DE LA CONSOLA
# ==========================================
# (34) Nombres hasta la 33 (en la carpeta del programa) -> variable con el nombre nuevo (en datos/ o logs/)
ARCHIVOS_ANTIGUOS = [
    ("datos_apuntamiento.json", "DATA_FILE"),
    ("modelo_apuntamiento.json", "MODEL_FILE"),
    ("sesion_actual.json", "SESION_FILE"),
    ("verificaciones.json", "VERIF_FILE"),
    ("offsets_montura.json", "OFFSETS_FILE"),
    ("paralaje_centro.json", "PARALLAX_CENTER_FILE"),
    ("paralaje_medido.json", "PARALLAX_FILE"),
    ("ejes_montura.json", "AXES_CACHE"),
    ("eventos_montura.txt", "EVENTOS_LOG"),
]


def ensure_dirs():
    """(34) Crea las carpetas de los archivos de datos y registros (datos/, logs/, logs/consola/)."""
    for k in ("DATA_FILE", "MODEL_FILE", "SESION_FILE", "VERIF_FILE", "OFFSETS_FILE", "PARALLAX_CENTER_FILE",
              "PARALLAX_FILE", "AXES_CACHE", "EVENTOS_LOG", "ITER_LOG", "SEGUIR_LOG"):
        d = os.path.dirname(globals()[k])
        if d:
            os.makedirs(d, exist_ok=True)
    if LOG_CONSOLA:
        os.makedirs(LOG_DIR, exist_ok=True)


def migrar_archivos(verbose=True):
    """(34) La primera vez con la 34: COPIA los archivos con los nombres de la 33 a los nombres nuevos. No borra ni cambia
    los antiguos. Si el archivo nuevo ya existe, ese no se toca. La llama main.py (no el simulador)."""
    ensure_dirs()
    hechos = []
    for old, var in ARCHIVOS_ANTIGUOS:
        new = globals()[var]
        if os.path.exists(old) and not os.path.exists(new):
            shutil.copy2(old, new)
            hechos.append((old, new))
    if hechos and verbose:
        print("Primera vez con los nombres nuevos de la 34: se COPIARON estos archivos (los antiguos quedan igual, como "
              "respaldo; desde ahora se usan solo los nuevos):")
        for old, new in hechos:
            print(f"    {old:28s} -> {new}")
        print()
    return hechos


def _read_json_utf8(path):
    """Lee un JSON en UTF-8 sin avisos (None si no existe o no se puede leer)."""
    try:
        with open(path, encoding="utf-8") as fp:
            return json.load(fp)
    except (OSError, ValueError):
        return None


def data_sessions():
    """Sesiones que hay en DATA_FILE: nombre -> lista de poses. Solo lee (no siembra ni escribe nada)."""
    out = {}
    for p in (_read_json_utf8(DATA_FILE) or {}).get("poses", []):
        out.setdefault(p.get("sesion"), []).append(p)
    return out


def latest_session():
    """(sesión, utc) de la pose más reciente de DATA_FILE, o (None, None) si no hay poses."""
    best = (None, "")
    for ses, poses in data_sessions().items():
        u = max(str(p.get("utc") or "") for p in poses)
        if ses and u > best[1]:
            best = (ses, u)
    return best if best[0] else (None, None)


def next_session_name(used):
    """Fecha local de hoy con la primera letra libre: 2026-12-16, 2026-12-16b, 2026-12-16c..."""
    base = utc_now().astimezone().strftime("%Y-%m-%d")
    for suf in [""] + [chr(c) for c in range(ord("b"), ord("z") + 1)]:
        if base + suf not in used:
            return base + suf
    return base + utc_now().astimezone().strftime("-%H%M")


def resolve_session(nombre=None, nueva=False):
    """Nombre concreto de la sesión de esta corrida (queda en SES_INFO['nombre'] y en SESION_FILE).
    Prioridad: nombre (--sesion) > nueva (--nueva-sesion) > SESION del programa ("actual" = la de SESION_FILE).
    SESION no se modifica (es la configuración)."""
    SESION = globals()["SESION"]
    prev = _read_json_utf8(SESION_FILE)
    prev = prev if isinstance(prev, dict) and prev.get("nombre") else None
    if nombre:
        SESION, origen = str(nombre), "elegida con --sesion"
    elif nueva:
        # (17-12-2026) Solo cuentan como usadas las sesiones CON mediciones: una sesión sin poses no tiene índice
        # que mezclar (pasó con una corrida abortada antes de medir: salía "2026-12-17b" sin necesidad).
        used = set(data_sessions())
        SESION, origen = next_session_name(used), "NUEVA (--nueva-sesion): nuevo encendido de la montura"
    elif SESION in (None, "", "actual"):
        if prev:
            SESION = prev["nombre"]
            origen = f"la última usada, de {SESION_FILE} (en uso desde {_utc_txt(prev.get('desde'))} UTC)"
        else:
            ses_u, u = latest_session()
            if ses_u:
                SESION = ses_u
                origen = (f"no había {SESION_FILE}: se usa la de la pose más reciente de {DATA_FILE} "
                          f"({_utc_txt(u)} UTC)")
            else:
                SESION = utc_now().astimezone().strftime("%Y-%m-%d")
                origen = f"no había {SESION_FILE} ni poses: se usa la fecha"
    elif SESION == "auto":
        SESION, origen = utc_now().astimezone().strftime("%Y-%m-%d"), "la fecha (SESION = 'auto')"
    else:
        origen = "fija en el programa (SESION)"
    now = utc_now().isoformat(timespec="seconds")
    out = dict(nombre=SESION, desde=prev["desde"] if prev and prev["nombre"] == SESION else now,
               ultimo_uso=now, origen=origen,
               nota="Sesión = un encendido de la montura. Al apagar y volver a encender: python main.py ... "
                    "--nueva-sesion")
    try:
        with open(SESION_FILE, "w", encoding="utf-8") as fp:
            json.dump(out, fp, indent=2, ensure_ascii=False)
    except OSError as e:
        print(f"⚠ No se pudo escribir {SESION_FILE}: {e}")
    SES_INFO.update(nombre=SESION, origen=origen, nueva=not (prev and prev["nombre"] == SESION))
    return SESION


def _utc_txt(u):
    return str(u or "?")[:16].replace("T", " ")


def _files_for(mode):
    """(verbo, archivo, para qué) de los archivos que usa cada modo."""
    cal, ver, seg = mode == "calibrar", mode == "verificar", mode == "seguir"
    pc, pd = mode == "paralaje_centro", mode == "paralaje_desplazada"
    rows = []

    def add(cond, verb, path, desc):
        if cond:
            rows.append((verb, path, desc))
    add(cal or (ver and VERIF_GUARDAR_POSES), "agrega", DATA_FILE,
        "cada medición: posición de los ejes con el plato centrado en un marcador (todas las sesiones; nunca se borra)")
    add(seg or (ver and not VERIF_GUARDAR_POSES), "lee", DATA_FILE,
        "mediciones de todas las sesiones (de ahí sale el modelo y el cero de la sesión)")
    add(cal, "escribe", MODEL_FILE, "el modelo ajustado: NP, MA, ME y el cero de los ejes de cada sesión")
    add(ver or seg, "lee", MODEL_FILE, "el modelo (respaldo si hay pocas mediciones)")
    add(cal or ver, "agrega", VERIF_FILE, "cada informe '¿cuánto se descalibró?'")
    add(cal or ver, "lee", PARALLAX_FILE, "dónde ve la cámara cada marcador cuando el plato lo apunta (paralaje)")
    add(pd, "escribe", PARALLAX_FILE, "paralaje cámara-plato por marcador (resultado del paso 2)")
    add(pc, "escribe", PARALLAX_CENTER_FILE, "posición de los ejes con la cámara al centro del plato (paso 1)")
    add(pd, "lee", PARALLAX_CENTER_FILE, "posiciones del paso 1")
    add(cal, "escribe", OFFSETS_FILE, "detalle técnico de la última calibración por marcador (pulsos, holguras)")
    add(cal or ver or pc, "agrega", ITER_LOG, "cada ciclo del centrado con la cámara (para revisar)")
    add(seg, "agrega", SEGUIR_LOG, "cada apuntamiento: objetivo, posición pedida y medida, desfase")
    add(True, "lee", AXES_CACHE, "hacia dónde gira cada motor (se confirma con el control de mano)")
    add(True, "agrega", EVENTOS_LOG, "cortes del USB, reconexiones y paradas (hora UTC)")
    add(True, "escribe", SESION_FILE, "qué sesión (encendido) se está usando")
    add(LOG_CONSOLA, "escribe", LOG_STATE["path"] or os.path.join(LOG_DIR, "..."), "copia de esta consola")
    return rows


def report_session(mode):
    """Al partir: la sesión (de dónde salió, cuántas poses tiene) y los archivos que usa el modo."""
    ses = session_label()
    poses = data_sessions().get(ses, [])
    conv = [p for p in poses if p.get("converged")]
    print("\n=== SESIÓN Y DATOS ===")
    print(f"  Sesión: {ses}   ({SES_INFO.get('origen') or 'fija en el programa'})")
    print("    (sesión = un ENCENDIDO de la montura: el índice se pone a mano al encender, así que cada encendido "
          "tiene su propio índice)")
    if poses:
        modos = sorted({str(p.get("fuente", "?")).split()[-1] for p in poses})
        last = max(str(p.get("utc") or "") for p in poses)
        print(f"    En {DATA_FILE}: {len(poses)} poses de esta sesión ({len(conv)} convergidas; "
              f"{', '.join(modos)}), la última el {_utc_txt(last)} UTC.")
        print(f"    ⚠ Si apagaste la montura después de esa hora, NO es la misma sesión: aborta y corre con "
              "--nueva-sesion.")
    else:
        print(f"    Sesión SIN poses todavía en {DATA_FILE}.")
        if mode == "seguir":
            print("    Seguir (sin cámara) necesita el índice de la sesión: corre antes 'calibrar' en este encendido.")
        elif mode == "calibrar":
            print("    Calibrar mide el índice de esta sesión (el primer marcador usa el promedio de las anteriores).")
    ses_u, u = latest_session()                       # ¿hay poses más nuevas de OTRA sesión?
    last_here = max((str(p.get("utc") or "") for p in poses), default="")
    if ses_u and ses_u != ses and u > last_here:
        print(f"    ⚠⚠ OJO: la pose MÁS RECIENTE de {DATA_FILE} es de la sesión '{ses_u}' ({_utc_txt(u)} UTC), no de "
              f"'{ses}'. Si la montura no se apagó desde entonces, esa es la sesión: aborta ([q]) y corre con "
              f"--sesion {ses_u}")
    print(f"  Carpeta de datos: {os.path.abspath('.')}")
    print(f"  Archivos que usa este modo ({mode}):")
    for verb, path, desc in _files_for(mode):
        print(f"    {verb:8s} {path:42s} {desc}")
    print(f"  Límite de RA del control de mano: ±{90.0 + HC_RA_LIMIT_DEG:.0f}° (HC_RA_LIMIT_DEG = "
          f"{HC_RA_LIMIT_DEG:.0f}°); se planifica hasta ±{hc_ra_max():.0f}° "
          + ("en todos los modos." if HC_LIMITE_MARCADORES and SEGUIR_LIMITE_HC else
             "(⚠ desactivado en algún modo: HC_LIMITE_MARCADORES / SEGUIR_LIMITE_HC)."))


_WATCH = ("DATA_FILE", "MODEL_FILE", "VERIF_FILE", "OFFSETS_FILE", "ITER_LOG", "SEGUIR_LOG", "PARALLAX_FILE",
          "PARALLAX_CENTER_FILE", "AXES_CACHE", "EVENTOS_LOG")


def _stat(path):
    try:
        st = os.stat(path)
        return st.st_mtime_ns, st.st_size
    except OSError:
        return None


def _watched_paths():
    paths = [globals()[k] for k in _WATCH]
    base = OFFSETS_FILE.replace("_centro.json", ".json")
    paths += [base, base.replace(".json", "_centro.json")]
    if DATA_STATE.get("file"):
        paths.append(DATA_STATE["file"])
    return list(dict.fromkeys(paths))


def files_snapshot():
    return {p: _stat(p) for p in _watched_paths()}, len((_read_json_utf8(DATA_FILE) or {}).get("poses", []))


def report_saved(snap0):
    """Al terminar: qué archivos cambiaron en esta corrida (y cuántas poses se agregaron)."""
    before, n0 = snap0
    print("\n=== DATOS GUARDADOS EN ESTA CORRIDA ===")
    print(f"  Carpeta: {os.path.abspath('.')} | sesión {session_label()}")
    n = 0
    for path in _watched_paths():
        now, old = _stat(path), before.get(path)
        if now is None or now == old:
            continue
        n += 1
        extra = ""
        if path in (DATA_FILE, DATA_STATE.get("file")):
            d = _read_json_utf8(path) or {}
            n1 = len(d.get("poses", []))
            extra = f"+{n1 - n0} poses (sesión {session_label()}); total {n1}"
        print(f"    {'creado' if old is None else 'actualizado':11s} {path:42s} {extra}")
    if not n:
        print("    (no cambió ningún archivo de datos)")
    if LOG_STATE["path"]:
        print(f"    {'consola':11s} {LOG_STATE['path']}")


LOG_STATE = dict(path=None, fp=None, out=None, err=None)


class _Tee:
    """Copia lo que se escribe en la consola al archivo del log, con la hora UTC al principio de cada línea."""

    def __init__(self, stream, fp, lock, state):
        self.stream, self.fp, self.lock, self.state = stream, fp, lock, state

    def write(self, s):
        try:
            with self.lock:
                out = []
                for part in str(s).splitlines(True):
                    if self.state["bol"]:
                        out.append(utc_now().strftime("%H:%M:%S "))
                    out.append(part)
                    self.state["bol"] = part.endswith("\n")
                self.fp.write("".join(out))
        except Exception:
            pass
        return self.stream.write(s)

    def flush(self):
        try:
            self.fp.flush()
        except Exception:
            pass
        self.stream.flush()

    def __getattr__(self, name):
        return getattr(self.stream, name)


def _safe_name(x):
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in str(x))


def start_console_log(mode):
    """Empieza a copiar la consola (stdout y stderr) a LOG_DIR/AAAA-MM-DD_HHMMSS_<modo>_<sesión>.txt."""
    if not LOG_CONSOLA or LOG_STATE["fp"] is not None:
        return None
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        loc = utc_now().astimezone()
        path = os.path.join(LOG_DIR, f"{loc:%Y-%m-%d_%H%M%S}_{_safe_name(mode)}_{_safe_name(session_label())}.txt")
        base, k = path[:-4], 2
        while os.path.exists(path):                  # dos corridas en el mismo segundo (simulador)
            path, k = f"{base}~{k}.txt", k + 1
        fp = open(path, "a", encoding="utf-8", buffering=1)
        fp.write(f"# Prueba34M | modo {mode} | sesión {session_label()} | inicio {loc:%Y-%m-%d %H:%M:%S} (hora local), "
                 f"{utc_now():%Y-%m-%d %H:%M:%S} UTC\n# comando: {' '.join(sys.argv)}\n"
                 f"# cada línea empieza con la hora UTC (la misma de {EVENTOS_LOG} y de los datos)\n")
    except OSError as e:
        print(f"⚠ No se pudo crear el log de la consola en {LOG_DIR} ({e}); se sigue sin log.")
        return None
    lock, state = threading.Lock(), dict(bol=True)
    LOG_STATE.update(path=path, fp=fp, out=sys.stdout, err=sys.stderr)
    sys.stdout = _Tee(sys.stdout, fp, lock, state)
    sys.stderr = _Tee(sys.stderr, fp, lock, state)
    return path


def stop_console_log():
    if LOG_STATE["fp"] is None:
        return
    sys.stdout, sys.stderr = LOG_STATE["out"], LOG_STATE["err"]
    try:
        LOG_STATE["fp"].close()
    except OSError:
        pass
    LOG_STATE.update(fp=None, out=None, err=None)


def show_sessions(n=10):
    """python main.py sesion: la sesión en uso y las últimas sesiones con datos. No abre el puerto ni mueve nada."""
    ses_all = data_sessions()
    model = load_json(MODEL_FILE) or {}
    idx = model.get("index_by_session", {})
    print(f"\n=== SESIONES ({DATA_FILE}: {sum(len(v) for v in ses_all.values())} poses, {len(ses_all)} sesiones) ===")
    print(f"  Sesión en uso: {session_label()}   ({SES_INFO.get('origen', '')})")
    rows = sorted(ses_all.items(), key=lambda kv: max(str(p.get("utc") or "") for p in kv[1]))[-n:]
    print(f"  {'sesión':22s} {'poses':>5s} {'conv.':>5s}  {'primera (UTC)':16s}  {'última (UTC)':16s}  índice RA/Dec-eje")
    for name, poses in rows:
        utcs = sorted(str(p.get("utc") or "") for p in poses)
        ix = idx.get(name)
        ixt = f"({ix[0]:+.2f}°, {ix[1]:+.2f}°)" if ix else "-"
        mark = "  <- en uso" if name == session_label() else ""
        print(f"  {str(name):22s} {len(poses):5d} {sum(1 for p in poses if p.get('converged')):5d}  "
              f"{_utc_txt(utcs[0]):16s}  {_utc_txt(utcs[-1]):16s}  {ixt}{mark}")
    if session_label() not in ses_all:
        print(f"  {session_label():22s}     0      (sin poses todavía){'  <- en uso'}")
    if model:
        g = model.get("terms", {})
        print(f"  Modelo ({MODEL_FILE}, {_utc_txt(model.get('utc'))} UTC): "
              + " ".join(f"{k}={v:+.2f}°" for k, v in g.items()) + f" | RMS {model.get('rms_deg', float('nan')):.2f}° "
              f"con {model.get('n_poses', '?')} poses")
    print(f"  Carpeta de datos: {os.path.abspath('.')}")


def main(mode=None, minutos=None, sesion=None, nueva_sesion=False):
    """(33) Resuelve el modo y la sesión, abre el log de la consola, informa sesión y archivos, corre y dice qué se
    guardó. main.py la llama con lo que se eligió en la línea de comandos."""
    mode_r = MODE_ALIASES.get(str(mode or MODE).lower())
    if mode_r is None:
        print("✗ Modo desconocido. Usa: calibrar | verificar | seguir [minutos, sin nada = sin fin] | centro | desplazada "
              "(python main.py --help)")
        return
    ensure_dirs()
    resolve_session(sesion, nueva_sesion)
    snap = files_snapshot()
    start_console_log(mode_r)
    try:
        loc = utc_now().astimezone()
        print(f"Prueba34M | modo {mode_r} | {loc:%Y-%m-%d %H:%M:%S} hora local ({utc_now():%H:%M:%S} UTC)")
        report_session(mode_r)
        print()
        _corrida(mode_r, minutos)
        report_saved(snap)
    except BaseException:
        if LOG_STATE["fp"] is not None:
            try:
                LOG_STATE["fp"].write(traceback.format_exc())
            except Exception:
                pass
        raise
    finally:
        path = LOG_STATE["path"]
        stop_console_log()
        LOG_STATE["path"] = None
        if path:
            print(f"Consola guardada en {os.path.abspath(path)}")



if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    migrar_archivos()
    main(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else None)
