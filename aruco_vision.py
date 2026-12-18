import cv2
import numpy as np
import os
import csv
import time
from collections import deque
from datetime import datetime, timezone

# ==========================================
# 1. PARÁMETROS
# ==========================================
MARKER_SIZE = 0.05         # lado del cuadrado NEGRO en metros (medido con regla/calibre)
                           # ¡Debe ser el de los marcadores del DOMO! La corrección de paralaje
                           # resta un vector en metros, así que un tamaño mal puesto la escala mal.
ARUCO_DICT = cv2.aruco.DICT_4X4_50
CALIB_FILE = "camera_calibration.npz"
TARGET_ID = None                 # None = primer marcador detectado; o un ID fijo, ej. 0
FRAME_W, FRAME_H = 1280, 720     # DEBE ser igual a la resolución de calibración
FOCUS_VALUE = 30                 # DEBE ser igual al foco usado al calibrar
N_AVG = 40                       # frames por medición promediada
MAX_REPROJ_PX = 1.0              # rechaza poses con reproyección peor que esto
MIN_SIDE_PX = 40                 # lado mínimo aparente del marcador en píxeles
MAX_TILT_DEG = 60.0              # inclinación máxima marcador vs eje óptico
LOG_FILE = "mediciones.csv"
# Otras resoluciones: 1920x1080, 1024x768, 640x480, 800x600

# ==========================================
# 2. CALIBRACIÓN + DIAGNÓSTICO
# ==========================================
def load_calibration(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontró '{path}'. Ejecuta primero la calibración.")
    data = np.load(path)
    return data, data["camera_matrix"].astype(np.float64), data["dist_coeffs"].astype(np.float64)

def diagnose_calibration(data, K, D, w, h):
    print("\n=== DIAGNÓSTICO DE CALIBRACIÓN ===")
    fx, fy, cx, cy = K[0, 0], K[1, 1], K[0, 2], K[1, 2]
    print(f"fx={fx:.2f}  fy={fy:.2f}  cx={cx:.2f}  cy={cy:.2f}")
    print(f"dist = {D.ravel()}")
    warnings = []

    # Resolución de calibración (si la guardaste)
    for key in ("image_size", "img_size", "resolution"):
        if key in data.files:
            cal_size = tuple(int(v) for v in np.array(data[key]).ravel()[:2])
            print(f"Resolución de calibración: {cal_size}  |  de uso: {(w, h)}")
            if cal_size not in [(w, h), (h, w)]:
                warnings.append(f"Resolución distinta a la de calibración {cal_size} vs {(w, h)}: "
                                "la camera_matrix NO es válida.")
            break
    else:
        print("(El .npz no guarda la resolución de calibración; guárdala la próxima vez.)")
        # Heurística: cx,cy deberían estar cerca del centro de la imagen de uso
        if abs(cx - w / 2) > 0.1 * w or abs(cy - h / 2) > 0.1 * h:
            warnings.append("cx,cy lejos del centro de la imagen actual: posible resolución distinta.")

    for key in ("rms", "reprojection_error", "ret"):
        if key in data.files:
            rms = float(np.array(data[key]).ravel()[0])
            print(f"RMS de calibración: {rms:.3f} px")
            if rms > 0.7:
                warnings.append(f"RMS alto ({rms:.2f} px). Objetivo < 0.5 px.")
            break

    if abs(fx - fy) / max(fx, fy) > 0.02:
        warnings.append(f"fx y fy difieren {abs(fx-fy)/max(fx,fy)*100:.1f}% (>2%): posible sobreajuste.")
    if np.any(np.abs(D.ravel()) > 2.0):
        warnings.append("Coeficientes de distorsión muy grandes: posible sobreajuste (usa CALIB_FIX_K3).")

    # FOV horizontal implícito: debería ser razonable para una webcam (50-90°)
    fov = np.degrees(2 * np.arctan(w / (2 * fx)))
    print(f"FOV horizontal implícito: {fov:.1f}°")
    if not (40 < fov < 110):
        warnings.append(f"FOV implícito {fov:.1f}° poco plausible para una webcam.")

    if warnings:
        print("\n ADVERTENCIAS:")
        for wmsg in warnings:
            print("  -", wmsg)
    else:
        print("Sin advertencias.")
    print("==================================\n")

# ==========================================
# 3. CÁMARA
# ==========================================
CAMERA_INDEX = 0                 # /dev/video0 en Linux (arte-pc); la primera cámara en Windows


def open_camera():
    """Abre la cámara con el backend del sistema: DirectShow en Windows, V4L2 en Linux (arte-pc).
    (17-12-2026: CAP_DSHOW solo existe en Windows; en Linux la cámara no se abría y daba -1x-1.)"""
    if os.name == "nt":
        cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    else:
        cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_V4L2)
        if not cap.isOpened():                       # por si OpenCV no trae V4L2: el backend por defecto
            cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)
    cap.set(cv2.CAP_PROP_FOCUS, FOCUS_VALUE)
    time.sleep(1.0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"Resolución real obtenida: {w}x{h} | autofoco={cap.get(cv2.CAP_PROP_AUTOFOCUS)} "
          f"| foco={cap.get(cv2.CAP_PROP_FOCUS)}")
    if (w, h) != (FRAME_W, FRAME_H):
        print(" La cámara no entregó la resolución pedida.")
    return cap, w, h

# ==========================================
# 3b. OVERLAY: TEXTO CON FONDO + RETÍCULO CENTRAL
# ==========================================
def put_text_bg(img, text, org, scale=0.5, color=(0, 255, 0), thick=2,
                bg=(0, 0, 0), pad=4):
    """Dibuja texto con un rectángulo de fondo (por defecto negro) para legibilidad."""
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), base = cv2.getTextSize(text, font, scale, thick)
    x, y = org
    cv2.rectangle(img, (x - pad, y - th - pad), (x + tw + pad, y + base + pad), bg, -1)
    cv2.putText(img, text, (x, y), font, scale, color, thick, cv2.LINE_AA)

def draw_reticle(img):
    """Retículo central: cruz roja + esquinas blancas, y marco de visor en las 4 esquinas."""
    h, w = img.shape[:2]
    cx, cy = w // 2, h // 2
    white, red = (255, 255, 255), (0, 0, 255)

    # Cruz roja en el centro
    arm_cross = 10
    cv2.line(img, (cx - arm_cross, cy), (cx + arm_cross, cy), red, 2, cv2.LINE_AA)
    cv2.line(img, (cx, cy - arm_cross), (cx, cy + arm_cross), red, 2, cv2.LINE_AA)

    # Esquinas blancas alrededor del centro
    s, arm = 24, 10
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = cx + sx * s, cy + sy * s
            cv2.line(img, (px, py), (px - sx * arm, py), white, 2, cv2.LINE_AA)
            cv2.line(img, (px, py), (px, py - sy * arm), white, 2, cv2.LINE_AA)

    # Esquinas de visor en los bordes de la imagen
    m, L, t = 20, 50, 3
    for (px, py, sx, sy) in [(m, m, 1, 1), (w - m, m, -1, 1),
                             (m, h - m, 1, -1), (w - m, h - m, -1, -1)]:
        cv2.line(img, (px, py), (px + sx * L, py), white, t, cv2.LINE_AA)
        cv2.line(img, (px, py), (px, py + sy * L), white, t, cv2.LINE_AA)

# ==========================================
# 4. DETECCIÓN Y POSE
# ==========================================
half = MARKER_SIZE / 2.0
OBJ_POINTS = np.array([[-half,  half, 0], [half,  half, 0],
                       [ half, -half, 0], [-half, -half, 0]], dtype=np.float32)

def make_detector():
    dictionary = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
    p = cv2.aruco.DetectorParameters()
    p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    p.cornerRefinementWinSize = 5
    p.cornerRefinementMaxIterations = 50
    p.cornerRefinementMinAccuracy = 0.01
    return cv2.aruco.ArucoDetector(dictionary, p)

def side_px(c):
    c = c.reshape(4, 2)
    return np.mean([np.linalg.norm(c[i] - c[(i + 1) % 4]) for i in range(4)])

def estimate_pose(corners, K, D):
    """Devuelve (rvec, tvec, reproj_err, ambiguity_ratio) usando IPPE_SQUARE (2 soluciones)."""
    img = corners.reshape(4, 2).astype(np.float32)
    n, rvecs, tvecs, errs = cv2.solvePnPGeneric(
        OBJ_POINTS, img, K, D, flags=cv2.SOLVEPNP_IPPE_SQUARE)
    if n == 0:
        return None
    errs = np.array(errs).ravel()
    order = np.argsort(errs)
    best = order[0]
    # ratio ~1 => las dos soluciones son igual de buenas => pose ambigua
    ambiguity = errs[order[1]] / max(errs[best], 1e-9) if n > 1 else np.inf
    rvec, tvec = rvecs[best], tvecs[best]
    # Refinamiento con LM partiendo de la mejor solución
    rvec, tvec = cv2.solvePnPRefineLM(OBJ_POINTS, img, K, D, rvec, tvec)
    proj, _ = cv2.projectPoints(OBJ_POINTS, rvec, tvec, K, D)
    reproj = float(np.sqrt(np.mean(np.sum((proj.reshape(4, 2) - img) ** 2, axis=1))))
    return rvec, tvec, reproj, ambiguity

def tilt_deg(rvec):
    """Ángulo entre la normal del marcador y el eje óptico (0° = de frente)."""
    R, _ = cv2.Rodrigues(rvec)
    normal = R[:, 2]
    return float(np.degrees(np.arccos(np.clip(abs(normal[2]), 0, 1))))

def xyz_to_angles(t):
    x, y, z = t
    yaw = np.degrees(np.arctan2(x, z))
    pitch = np.degrees(np.arctan2(-y, np.hypot(x, z)))
    return pitch, yaw, float(np.linalg.norm(t))

def pick_marker(corners, ids):
    if ids is None:
        return None
    ids = ids.flatten()
    if TARGET_ID is None:
        return 0
    idx = np.where(ids == TARGET_ID)[0]
    return int(idx[0]) if len(idx) else None

# ==========================================
# 5. MEDICIÓN PROMEDIADA CON CONTROL DE CALIDAD
# ==========================================
def capture_average(cap, detector, K, D, n=N_AVG, window="Medicion"):
    """Promedia n poses válidas. Devuelve dict con media, std y métricas de calidad."""
    tvecs, reprojs, sides, tilts, ambs = [], [], [], [], []
    rejected = 0
    t0 = time.time()
    while len(tvecs) < n and time.time() - t0 < 30:
        ret, frame = cap.read()
        if not ret:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detector.detectMarkers(gray)
        k = pick_marker(corners, ids)
        if k is not None:
            c = corners[k]
            res = estimate_pose(c, K, D)
            if res is not None:
                rvec, tvec, reproj, amb = res
                s, tl = side_px(c), tilt_deg(rvec)
                ok = (reproj < MAX_REPROJ_PX and s > MIN_SIDE_PX and tl < MAX_TILT_DEG and amb > 1.5)
                if ok:
                    tvecs.append(tvec.flatten()); reprojs.append(reproj)
                    sides.append(s); tilts.append(tl); ambs.append(amb)
                else:
                    rejected += 1
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
        draw_reticle(frame)
        put_text_bg(frame, f"Capturando {len(tvecs)}/{n} (rechazados: {rejected})",
                    (30, 40), 0.6, (0, 255, 255), 2)
        cv2.imshow(window, frame)
        cv2.waitKey(1)

    if len(tvecs) < 5:
        print("✗ Muy pocas poses válidas. Revisa iluminación, foco, distancia o inclinación.")
        return None

    T = np.array(tvecs)
    # Rechazo de outliers por MAD sobre la norma
    norms = np.linalg.norm(T, axis=1)
    med = np.median(norms); mad = np.median(np.abs(norms - med)) + 1e-9
    keep = np.abs(norms - med) < 4 * 1.4826 * mad
    T = T[keep]

    mean = T.mean(axis=0)
    std = T.std(axis=0, ddof=1)
    # Coherencia física: tamaño aparente esperado vs medido
    z = mean[2]
    expected_side = K[0, 0] * MARKER_SIZE / z
    result = dict(mean=mean, std=std, n=len(T), rejected=rejected,
                  reproj=float(np.mean(reprojs)), side_px=float(np.mean(sides)),
                  expected_side_px=float(expected_side), tilt=float(np.mean(tilts)),
                  ambiguity=float(np.mean(ambs)))
    return result

def print_measurement(r, title="MEDICIÓN"):
    m, s = r["mean"], r["std"]
    pitch, yaw, d = xyz_to_angles(m)
    print(f"\n--- {title} (n={r['n']}, rechazados={r['rejected']}) ---")
    print(f"XYZ media (cm): [{m[0]*100:.2f}, {m[1]*100:.2f}, {m[2]*100:.2f}]")
    print(f"XYZ std   (mm): [{s[0]*1000:.2f}, {s[1]*1000:.2f}, {s[2]*1000:.2f}]")
    print(f"Elevación={pitch:.2f}°  Azimut={yaw:.2f}°  Dist={d*100:.2f} cm")
    print(f"Reproyección={r['reproj']:.3f} px | inclinación marcador={r['tilt']:.1f}° "
          f"| ambigüedad={r['ambiguity']:.2f}")
    print(f"Lado aparente: {r['side_px']:.1f} px (esperado por pinhole: {r['expected_side_px']:.1f} px)")
    if s[2] * 1000 > 3:
        print("⚠ std en Z > 3 mm: hay ruido alto (iluminación, foco, marcador pequeño).")

# ==========================================
# 6. PRUEBAS DE VALIDACIÓN
# ==========================================
def test_absolute(r, log):
    """Compara con distancia real medida desde el CENTRO ÓPTICO (no desde el borde de la carcasa)."""
    try:
        z_real = float(input("Distancia real en Z al marcador (cm): ")) / 100.0
        off = input("Offset centro óptico -> frente de carcasa en cm [Enter=0]: ").strip()
        z_real += (float(off) / 100.0) if off else 0.0
    except ValueError:
        print("Entrada inválida."); return
    z_meas = r["mean"][2]
    ratio = z_meas / z_real
    print(f"\n[ABSOLUTA] Z medido={z_meas*100:.2f} cm | Z real={z_real*100:.2f} cm | "
          f"error={(z_meas-z_real)*100:.2f} cm | escala={ratio:.4f}")
    print("Repite a 3-4 distancias: ESCALA constante => fx o MARKER_SIZE incorrecto; "
          "ERROR constante (cm) => offset del origen de referencia.")
    log.writerow(["absoluta", f"{z_real:.4f}", f"{z_meas:.4f}", f"{ratio:.4f}",
                  *[f"{v:.5f}" for v in r["mean"]], *[f"{v:.5f}" for v in r["std"]]])

def test_relative(base, r, log):
    try:
        dz_real = float(input("Desplazamiento REAL en Z respecto a baseline (cm, con signo): ")) / 100.0
    except ValueError:
        print("Entrada inválida."); return
    dz_meas = r["mean"][2] - base["mean"][2]
    dxy = (r["mean"] - base["mean"])[:2] * 100
    ratio = dz_meas / dz_real if abs(dz_real) > 1e-6 else np.nan
    print(f"\n[RELATIVA] ΔZ medido={dz_meas*100:.2f} cm | ΔZ real={dz_real*100:.2f} cm | "
          f"error={(dz_meas-dz_real)*100:.2f} cm | escala={ratio:.4f}")
    print(f"Deriva lateral ΔX,ΔY (cm): [{dxy[0]:.2f}, {dxy[1]:.2f}] (debería ser ~0 si moviste recto)")
    if abs(ratio - 1) < 0.02:
        print("✔ Escala correcta (<2%): la calibración está bien; el problema es tu referencia.")
    else:
        print("✗ Escala incorrecta: revisa calibración (resolución, foco, tamaño real del tablero) "
              "y MARKER_SIZE.")
    log.writerow(["relativa", f"{dz_real:.4f}", f"{dz_meas:.4f}", f"{ratio:.4f}",
                  *[f"{v:.5f}" for v in (r["mean"] - base["mean"])], "", "", ""])

# ==========================================
# 7. MAIN (MODO VALIDACIÓN)
# ==========================================
def main():
    data, K, D = load_calibration(CALIB_FILE)
    cap, w, h = open_camera()
    diagnose_calibration(data, K, D, w, h)
    detector = make_detector()

    f = open(LOG_FILE, "a", newline="")
    log = csv.writer(f)
    if f.tell() == 0:
        log.writerow(["tipo", "ref_real_m", "medido_m", "escala", "x", "y", "z", "sx", "sy", "sz"])

    baseline = None
    print("Teclas: [b] baseline | [m] medición relativa | [a] medición absoluta | [q] salir")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error al acceder a la cámara."); break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detector.detectMarkers(gray)
        k = pick_marker(corners, ids)

        if k is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)
            res = estimate_pose(corners[k], K, D)
            if res is not None:
                rvec, tvec, reproj, amb = res
                cv2.drawFrameAxes(frame, K, D, rvec, tvec, MARKER_SIZE * 0.5)
                t = tvec.flatten()
                pitch, yaw, d = xyz_to_angles(t)
                col = (0, 255, 0)
                lines = [f"XYZ (cm): {t[0]*100:.1f}, {t[1]*100:.1f}, {t[2]*100:.1f}",
                         f"Azimut={yaw:.2f}  Elevacion={pitch:.2f}  D={d*100:.1f} cm",
                         f"Reproj={reproj:.2f}px Tilt={tilt_deg(rvec):.0f} Amb={amb:.1f}"]
                for i, ln in enumerate(lines):
                    put_text_bg(frame, ln, (30, 40 + 32 * i), 0.6, col, 2)

        # Retículo central y marco de visor (se dibuja siempre, haya o no marcador)
        draw_reticle(frame)

        cv2.imshow("Estimacion de Posicion ArUco", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('b'):
            r = capture_average(cap, detector, K, D, window="Estimacion de Posicion ArUco")
            if r:
                baseline = r; print_measurement(r, "BASELINE")
        elif key == ord('m'):
            if baseline is None:
                print("Primero fija un baseline con 'b'."); continue
            r = capture_average(cap, detector, K, D, window="Estimacion de Posicion ArUco")
            if r:
                print_measurement(r); test_relative(baseline, r, log); f.flush()
        elif key == ord('a'):
            r = capture_average(cap, detector, K, D, window="Estimacion de Posicion ArUco")
            if r:
                print_measurement(r); test_absolute(r, log); f.flush()

    f.close()
    cap.release()
    cv2.destroyAllWindows()

# ==========================================
# 8. ALINEACIÓN: NORTE / OESTE / SUR
# ==========================================
SEQUENCE = [(1, "NORTE"), (2, "OESTE"), (3, "SUR")]
TOL_AZ_DEG = 0.2        # error máximo aceptable en azimut para dar por alineado
TOL_EL_DEG = 0.2        # error máximo aceptable en elevación
SMOOTH_N = 8            # mediana móvil sobre las últimas N mediciones (reduce ruido)
INVERT_AZ = False       # pon True si las instrucciones de izq/der salen al revés
INVERT_EL = False       # pon True si las instrucciones de subir/bajar salen al revés
COORD_LOG_CSV = "coordenadas_log.csv"

# --- Corrección de montaje (boresight) ---
# Si la cámara está inclinada respecto al eje REAL del plato: apunta el plato exactamente
# al marcador, anota el yaw/pitch que muestra el programa y ponlos aquí.
BORE_AZ_DEG = 0.0
BORE_EL_DEG = 0.0

# --- Cómo se obtiene el "arriba" real (independiente del giro del papel) ---
# "gravity": usa la normal del marcador (supone marcador en superficie VERTICAL y cámara
#            con roll = CAMERA_ROLL_DEG). NO depende de cómo esté girado el papel.
# "marker" : usa el eje Y del marcador, corregido con MARKER_ROT_DEG
#            (para marcadores que NO están en una superficie vertical).
UP_MODE = "gravity"

# Solo para UP_MODE="marker": giro del papel visto de frente, en grados,
# positivo = sentido horario (0 = derecho, -90 = girado 90° antihorario).
MARKER_ROT_DEG = {1: -90.0, 2: 0.0, 3: 0.0}

# --- Desplazamiento cámara -> centro del plato (PARALAJE) ---
# Posición del CENTRO DEL PLATO medida desde el centro del lente de la cámara (pie de metro),
# en los ejes PROPIOS de la cámara, en metros. La cámara va fija al plato, así que este vector
# no cambia al mover la montura.
#   x: + derecha | y: + ARRIBA | z: + adelante (hacia los marcadores)
# Cámara 11 cm DEBAJO y 3 cm a la DERECHA del centro del plato
#   => el plato está 3 cm a la IZQUIERDA y 11 cm ARRIBA de la cámara.
USE_CENTER_OFFSET = True
CENTER_OFFSET_M = (-0.11, -0.05, 0.0)


def dish_offset_cam():
    """Posición del centro del plato en el marco OpenCV de la cámara (x der, y ABAJO, z adelante)."""
    if not USE_CENTER_OFFSET:
        return np.zeros(3)
    ox, oup, oz = CENTER_OFFSET_M
    return np.array([ox, -oup, oz], dtype=np.float64)


def parallax_deg(dist_m):
    """Paralaje total esperado (grados) para un marcador centrado en la cámara a dist_m metros."""
    c = dish_offset_cam()
    return float(np.degrees(np.arctan2(np.hypot(c[0], c[1]), dist_m)))


# --- Coordenadas celestes ---
# Ubicación del radiotelescopio (grados). Longitud ESTE positiva, latitud SUR negativa.
# Valores aproximados de las condes AJÚSTALOS a las coordenadas reales del ARTE.
SITE_LAT_DEG = -33.3961
SITE_LON_DEG = -70.537

# Equinoccio de salida para RA/Dec: "J2000" (catálogos) o "date" (equinoccio de la fecha)
RADEC_EQUINOX = "J2000"

# Az/El REALES de cada marcador visto desde el plato (Az desde el Norte hacia el Este).
# Pon la elevación real de cada marcador si no están al nivel del horizonte.
MARKER_AZEL = {
    1: (0.0,   0.0),   # NORTE
    2: (270.0, 0.0),   # OESTE
    3: (180.0, 0.0),   # SUR
}


# ------------------------------------------
# 8a. Tiempo y transformaciones celestes
# ------------------------------------------
def julian_date(dt=None):
    dt = dt or datetime.now(timezone.utc)
    return dt.timestamp() / 86400.0 + 2440587.5


def local_sidereal_deg(lon_deg, dt=None):
    """Tiempo sideral local (aprox.) en grados."""
    d = julian_date(dt) - 2451545.0
    gmst = 280.46061837 + 360.98564736629 * d
    return (gmst + lon_deg) % 360.0


def azel_to_radec(az_deg, el_deg, lat_deg=SITE_LAT_DEG, lon_deg=SITE_LON_DEG, dt=None):
    """Az (0=N, 90=E), El -> (RA_deg, Dec_deg) en el equinoccio de la fecha."""
    A, h, phi = np.radians(az_deg), np.radians(el_deg), np.radians(lat_deg)
    sin_dec = np.sin(h) * np.sin(phi) + np.cos(h) * np.cos(phi) * np.cos(A)
    dec = np.arcsin(np.clip(sin_dec, -1, 1))
    H = np.arctan2(-np.sin(A) * np.cos(h),
                   np.sin(h) * np.cos(phi) - np.cos(h) * np.sin(phi) * np.cos(A))
    ra = (local_sidereal_deg(lon_deg, dt) - np.degrees(H)) % 360.0
    return float(ra), float(np.degrees(dec))


def radec_to_azel(ra_deg, dec_deg, lat_deg=SITE_LAT_DEG, lon_deg=SITE_LON_DEG, dt=None):
    """Inversa (RA/Dec de la fecha -> Az/El): útil para saber a dónde apuntar."""
    H = np.radians(local_sidereal_deg(lon_deg, dt) - ra_deg)
    d, phi = np.radians(dec_deg), np.radians(lat_deg)
    sin_el = np.sin(d) * np.sin(phi) + np.cos(d) * np.cos(phi) * np.cos(H)
    el = np.arcsin(np.clip(sin_el, -1, 1))
    az = np.arctan2(-np.sin(H) * np.cos(d),
                    np.sin(d) * np.cos(phi) - np.cos(d) * np.sin(phi) * np.cos(H))
    return float(np.degrees(az) % 360.0), float(np.degrees(el))


def precession_matrix(dt=None):
    """Matriz de precesión IAU 1976: vector J2000 -> vector del equinoccio de la fecha."""
    T = (julian_date(dt) - 2451545.0) / 36525.0
    as2rad = np.radians(1.0 / 3600.0)
    zeta = (2306.2181 * T + 0.30188 * T**2 + 0.017998 * T**3) * as2rad
    z = (2306.2181 * T + 1.09468 * T**2 + 0.018203 * T**3) * as2rad
    th = (2004.3109 * T - 0.42665 * T**2 - 0.041833 * T**3) * as2rad
    cz, sz = np.cos(zeta), np.sin(zeta)
    cZ, sZ = np.cos(z), np.sin(z)
    ct, st = np.cos(th), np.sin(th)
    return np.array([
        [cz * cZ * ct - sz * sZ, -sz * cZ * ct - cz * sZ, -cZ * st],
        [cz * sZ * ct + sz * cZ, -sz * sZ * ct + cz * cZ, -sZ * st],
        [cz * st,                -sz * st,                 ct],
    ])


def date_to_j2000(ra_deg, dec_deg, dt=None):
    """RA/Dec del equinoccio de la fecha -> RA/Dec J2000."""
    r, d = np.radians(ra_deg), np.radians(dec_deg)
    v = np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])
    v0 = precession_matrix(dt).T @ v
    ra0 = np.degrees(np.arctan2(v0[1], v0[0])) % 360.0
    dec0 = np.degrees(np.arcsin(np.clip(v0[2], -1, 1)))
    return float(ra0), float(dec0)


def azel_to_radec_out(az_deg, el_deg, dt=None):
    """Az/El -> RA/Dec en el equinoccio elegido en RADEC_EQUINOX."""
    ra, dec = azel_to_radec(az_deg, el_deg, dt=dt)
    if RADEC_EQUINOX.upper() == "J2000":
        ra, dec = date_to_j2000(ra, dec, dt)
    return ra, dec


def dish_azel_from_marker(marker_id, yaw, pitch):
    """Az/El absolutos hacia donde apunta el plato, a partir del error medido al marcador."""
    if marker_id not in MARKER_AZEL:
        return None, None
    az_m, el_m = MARKER_AZEL[marker_id]
    # marcador a la derecha (yaw>0) => el plato apunta más a la izquierda que el marcador
    az = (az_m - yaw) % 360.0
    el = el_m - pitch
    return az, el


def fmt_ra(ra_deg):
    h = ra_deg / 15.0
    hh = int(h); mm = int((h - hh) * 60); ss = ((h - hh) * 60 - mm) * 60
    return f"{hh:02d}h {mm:02d}m {ss:04.1f}s"


def fmt_dec(dec_deg):
    sign = "-" if dec_deg < 0 else "+"
    a = abs(dec_deg)
    dd = int(a); mm = int((a - dd) * 60); ss = ((a - dd) * 60 - mm) * 60
    return f"{sign}{dd:02d}° {mm:02d}' {ss:04.1f}\""


def save_coord_snapshot(snap, path=COORD_LOG_CSV):
    """Guarda una fila con Az/El del plato y RA/Dec (tecla 's')."""
    new = not os.path.exists(path)
    with open(path, "a", newline="") as fp:
        wr = csv.writer(fp)
        if new:
            wr.writerow(["utc", "marcador_id", "err_az_deg", "err_el_deg",
                         "plato_az_deg", "plato_el_deg",
                         "ra_deg", "dec_deg", "ra_hms", "dec_dms", "equinoccio"])
        wr.writerow([snap["utc"], snap["id"],
                     f"{snap['yaw']:.4f}", f"{snap['pitch']:.4f}",
                     f"{snap['az']:.4f}", f"{snap['el']:.4f}",
                     f"{snap['ra']:.5f}", f"{snap['dec']:.5f}",
                     fmt_ra(snap["ra"]), fmt_dec(snap["dec"]), RADEC_EQUINOX])
    print(f"✔ Coordenadas guardadas en {path}: Az={snap['az']:.2f} El={snap['el']:.2f} | "
          f"RA={fmt_ra(snap['ra'])} Dec={fmt_dec(snap['dec'])} ({RADEC_EQUINOX})")


# ------------------------------------------
# 8b. Marco nivelado (robusto a roll, inclinación de la cámara y giro del papel)
# ------------------------------------------
def world_up_from_pose(rvec, marker_id):
    """Vector 'arriba' real expresado en el marco de la cámara (OpenCV: x der, y abajo, z adelante).
    No depende de cómo esté girado el papel del marcador (modo 'gravity')."""
    R, _ = cv2.Rodrigues(rvec)

    if UP_MODE == "marker":
        # Eje Y del marcador corregido por el giro real del papel (horario positivo)
        th = np.radians(MARKER_ROT_DEG.get(marker_id, 0.0))
        up = np.cos(th) * R[:, 1] - np.sin(th) * R[:, 0]
        return up / np.linalg.norm(up)

    # --- modo gravity: la normal del marcador es horizontal ---
    n = R[:, 2].copy()
    if n[2] < 0:                      # el signo de la normal es arbitrario; el cociente no cambia
        n = -n
    if n[2] < 0.1:                    # marcador casi de canto: la normal no sirve
        return None
    phi = np.radians(CAMERA_ROLL_DEG)
    # elevación del eje óptico, de n · up = 0 con up = (cos e sinφ, -cos e cosφ, sin e)
    e = np.arctan2(n[1] * np.cos(phi) - n[0] * np.sin(phi), n[2])
    return np.array([np.cos(e) * np.sin(phi), -np.cos(e) * np.cos(phi), np.sin(e)])


def level_basis(up):
    """
    Base nivelada (derecha, arriba, adelante-horizontal) en el marco de la cámara.
    up: vector 'arriba' real expresado en el marco de la cámara (OpenCV: x der, y abajo, z adelante).
    """
    up = up / np.linalg.norm(up)
    ez = np.array([0.0, 0.0, 1.0])
    h = ez - np.dot(ez, up) * up            # eje óptico proyectado al plano horizontal
    n = np.linalg.norm(h)
    if n < 1e-3:                            # cámara apuntando casi vertical: base indefinida
        return None
    h /= n
    right = np.cross(h, up)
    return right, up, h


def level_errors(t, up):
    """
    Error angular del marcador respecto al eje del plato, medido en az/el reales.
    Devuelve (yaw, pitch, dist_al_plato, c_cam) o None.
      yaw   > 0 : marcador a la derecha  -> girar a la derecha
      pitch > 0 : marcador arriba        -> subir
      c_cam     : posición del centro del plato en el marco de la cámara
    """
    basis = level_basis(up)
    if basis is None:
        return None
    right, up, h = basis

    # El desplazamiento es fijo en el marco de la CÁMARA (la cámara va solidaria al plato)
    c_cam = dish_offset_cam()

    d = t - c_cam                            # vector centro del plato -> marcador
    dr, du, dh = d @ right, d @ up, d @ h

    yaw = np.degrees(np.arctan2(dr, dh))                         # azimut relativo al eje
    el_marker = np.degrees(np.arctan2(du, np.hypot(dr, dh)))     # elevación del marcador
    el_axis = np.degrees(np.arcsin(np.clip(up[2], -1, 1)))       # elevación del eje óptico
    pitch = el_marker - el_axis
    return float(yaw), float(pitch), float(np.linalg.norm(d)), c_cam


def dish_aim_pixel(K, D, z, c_cam):
    """
    Píxel donde debe caer el marcador para estar en el eje del plato.
    Error cero <=> (t - c_cam) paralelo al eje Z de la cámara => t = (c_x, c_y, z).
    """
    pt = np.array([[c_cam[0], c_cam[1], z]], dtype=np.float64)
    px, _ = cv2.projectPoints(pt, np.zeros(3), np.zeros(3), K, D)
    return px.ravel()


def draw_dish_aim(img, p, color=(0, 165, 255)):
    """Mira del centro del plato: círculo + cruz naranja. Si cae fuera de la imagen, la limita al borde."""
    h, w = img.shape[:2]
    x, y = float(p[0]), float(p[1])
    inside = 0 <= x < w and 0 <= y < h
    xi = int(np.clip(x, 15, w - 15))
    yi = int(np.clip(y, 15, h - 15))
    cv2.circle(img, (xi, yi), 18, color, 2, cv2.LINE_AA)
    cv2.line(img, (xi - 28, yi), (xi + 28, yi), color, 2, cv2.LINE_AA)
    cv2.line(img, (xi, yi - 28), (xi, yi + 28), color, 2, cv2.LINE_AA)
    put_text_bg(img, "CENTRO PLATO" + ("" if inside else " (fuera de imagen)"),
                (min(xi + 24, w - 260), max(yi - 24, 20)), 0.5, color, 1)
    return xi, yi


def find_marker(ids, target_id):
    if ids is None:
        return None
    idx = np.where(ids.flatten() == target_id)[0]
    return int(idx[0]) if len(idx) else None


def build_instructions(yaw, pitch):
    """
    yaw > 0   -> marcador a la DERECHA del centro -> girar a la derecha
    pitch > 0 -> marcador ARRIBA del centro       -> subir
    Devuelve (texto_az, texto_el, dentro_de_tolerancia)
    """
    a = -yaw if INVERT_AZ else yaw
    e = -pitch if INVERT_EL else pitch

    az_ok = abs(yaw) <= TOL_AZ_DEG
    el_ok = abs(pitch) <= TOL_EL_DEG

    if az_ok:
        az_msg = f"Azimut OK ({yaw:+.2f} deg)"
    elif a > 0:
        az_msg = f"Gira a la DERECHA  {abs(yaw):.2f} deg  >>>"
    else:
        az_msg = f"<<<  Gira a la IZQUIERDA  {abs(yaw):.2f} deg"

    if el_ok:
        el_msg = f"Elevacion OK ({pitch:+.2f} deg)"
    elif e > 0:
        el_msg = f"SUBE  {abs(pitch):.2f} deg  ^^^"
    else:
        el_msg = f"BAJA  {abs(pitch):.2f} deg  vvv"

    return az_msg, el_msg, (az_ok and el_ok)


# ------------------------------------------
# 8b'. Roll y desplazamiento al centro del plato
#      (usados por calibracion_montura.py)
# ------------------------------------------
ROLL_MODE = "pose"        # "pose": roll desde la pose 3D | "auto": desde las esquinas 2D | "fixed": CAMERA_ROLL_DEG
AUTO_ROLL_SNAP = False    # True solo si los marcadores están montados girados en múltiplos de 90°
CAMERA_ROLL_DEG = 0.0     # roll de la cámara respecto a la vertical real (usado por UP_MODE="gravity")

# Convención: roll = ángulo del "arriba" en la imagen, medido desde la
# vertical de la imagen (positivo = hacia la derecha). 0° = cámara nivelada.

def roll_from_pose(rvec):
    """Roll a partir del eje Y del marcador (su 'arriba') expresado en el marco de la cámara."""
    R, _ = cv2.Rodrigues(rvec)
    up = R[:, 1]
    return float(np.degrees(np.arctan2(up[0], -up[1])))


def marker_roll_deg(corner):
    """Roll a partir de las esquinas 2D (orden ArUco: TL, TR, BR, BL)."""
    c = corner.reshape(4, 2)
    up = ((c[0] - c[3]) + (c[1] - c[2])) / 2.0      # vector BL->TL y BR->TR promediados
    return float(np.degrees(np.arctan2(up[0], -up[1])))


def apply_roll(t, roll_deg):
    """Gira el vector t (marco OpenCV) alrededor del eje óptico para anular el roll."""
    p = np.radians(-roll_deg)
    c, s = np.cos(p), np.sin(p)
    x, y, z = t
    return np.array([x * c - y * s, x * s + y * c, z])


def shift_to_dish_center(t):
    """Vector cámara->marcador => vector centro del plato->marcador (marco OpenCV)."""
    return np.asarray(t, dtype=np.float64) - dish_offset_cam()


# ------------------------------------------
# 8c. Bucle principal de alineación
# ------------------------------------------
def run_alignment_sequence(cap, detector, K, D, w, h, window="Alineacion"):
    """Modo medición con corrección en marco nivelado (robusto a roll, inclinación y giro del papel).
    Teclas 1/2/3 cambian de marcador. [s] guarda coordenadas. [q] sale."""
    mid, name = SEQUENCE[0]
    hist = deque(maxlen=SMOOTH_N)       # (yaw, pitch)
    up_hist = deque(maxlen=SMOOTH_N)    # vector 'arriba' (suaviza el ruido de la rotación)
    last_c = None
    last_z = None
    last_snap = None

    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detector.detectMarkers(gray)
        if ids is not None:
            cv2.aruco.drawDetectedMarkers(frame, corners, ids)

        draw_reticle(frame)
        put_text_bg(frame, f"Marcador ID {mid} ({name})  [1/2/3 cambia]",
                    (30, 40), 0.7, (0, 255, 255), 2)

        k = find_marker(ids, mid)
        if k is None:
            hist.clear(); up_hist.clear()
            last_snap = None
            put_text_bg(frame, f"Busca el marcador ID {mid} ({name})",
                        (30, 80), 0.6, (0, 0, 255), 2)
            if last_c is not None and last_z is not None:
                draw_dish_aim(frame, dish_aim_pixel(K, D, last_z, last_c))
        else:
            res = estimate_pose(corners[k], K, D)
            reliable = (res is not None and res[2] < MAX_REPROJ_PX
                        and side_px(corners[k]) > MIN_SIDE_PX)

            if not reliable:
                hist.clear(); up_hist.clear()
                last_snap = None
                put_text_bg(frame, "Pose poco fiable (acercate / mejora luz / foco)",
                            (30, 80), 0.6, (0, 165, 255), 2)
            else:
                rvec, tvec, reproj, amb = res
                t = tvec.flatten()

                # 'Arriba' real independiente del giro del marcador, suavizado
                up_now = world_up_from_pose(rvec, mid)
                if up_now is not None:
                    up_hist.append(up_now)
                up = np.mean(up_hist, axis=0) if len(up_hist) else None

                out = level_errors(t, up) if up is not None else None
                if out is None:
                    put_text_bg(frame, "No se pudo determinar la vertical (marcador de canto / camara vertical)",
                                (30, 80), 0.6, (0, 165, 255), 2)
                else:
                    yaw, pitch, dist, c_cam = out
                    yaw -= BORE_AZ_DEG
                    pitch -= BORE_EL_DEG
                    last_c = c_cam
                    last_z = float(t[2])
                    dist_cam = float(np.linalg.norm(t))

                    hist.append((yaw, pitch))
                    yaw_s, pitch_s = np.median(np.array(hist), axis=0)

                    az_msg, el_msg, in_tol = build_instructions(yaw_s, pitch_s)
                    col = (0, 255, 0) if in_tol else (0, 200, 255)
                    put_text_bg(frame, az_msg, (30, 80), 0.7, col, 2)
                    put_text_bg(frame, el_msg, (30, 115), 0.7, col, 2)
                    put_text_bg(frame, f"Distancia centro plato -> marcador: {dist*100:.1f} cm",
                                (30, 150), 0.6, (255, 255, 255), 2)
                    put_text_bg(frame, f"Distancia camara -> marcador: {dist_cam*100:.1f} cm",
                                (30, 185), 0.6, (255, 255, 255), 2)

                    # Coordenadas absolutas del plato (Az/El) y celestes (RA/Dec)
                    az_dish, el_dish = dish_azel_from_marker(mid, yaw_s, pitch_s)
                    if az_dish is not None:
                        now = datetime.now(timezone.utc)
                        ra, dec = azel_to_radec_out(az_dish, el_dish, dt=now)
                        put_text_bg(frame, f"Plato  Az={az_dish:.2f}  El={el_dish:.2f}",
                                    (30, 220), 0.6, (255, 255, 0), 2)
                        put_text_bg(frame, f"RA={fmt_ra(ra)}  Dec={fmt_dec(dec)} ({RADEC_EQUINOX})",
                                    (30, 255), 0.6, (255, 255, 0), 2)
                        last_snap = dict(utc=now.isoformat(timespec="seconds"), id=mid,
                                         yaw=float(yaw_s), pitch=float(pitch_s),
                                         az=az_dish, el=el_dish, ra=ra, dec=dec)

                    # Mira del centro del plato y flecha hasta el marcador
                    aim = dish_aim_pixel(K, D, last_z, c_cam)
                    ax, ay = draw_dish_aim(frame, aim)
                    mc = corners[k].reshape(4, 2).mean(axis=0)
                    cv2.arrowedLine(frame, (ax, ay), (int(mc[0]), int(mc[1])),
                                    (0, 255, 255), 2, cv2.LINE_AA, tipLength=0.1)

        cv2.imshow(window, frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            return None
        for sid, sname in SEQUENCE:
            if key == ord(str(sid)):
                mid, name = sid, sname
                hist.clear(); up_hist.clear()
                last_c = None; last_z = None; last_snap = None
        if key == ord('s'):
            if last_snap is not None:
                save_coord_snapshot(last_snap)
            else:
                print("No hay una medición fiable para guardar.")


def main_alineacion():
    data, K, D = load_calibration(CALIB_FILE)
    cap, w, h = open_camera()
    diagnose_calibration(data, K, D, w, h)
    detector = make_detector()

    print(f"Modo medición simple (marco nivelado) | RA/Dec en {RADEC_EQUINOX} | UP_MODE={UP_MODE}")
    print(f"Sitio: lat={SITE_LAT_DEG:.4f}  lon={SITE_LON_DEG:.4f}")
    if USE_CENTER_OFFSET:
        ox, oy, oz = CENTER_OFFSET_M
        print(f"Centro del plato desde la cámara (m): der={ox:+.3f}  arriba={oy:+.3f}  adelante={oz:+.3f}")
        print("Paralaje esperado: " + "  ".join(f"{d} m -> {parallax_deg(d):.2f}°" for d in (2, 3, 5, 10)))
    print(f"Boresight: az={BORE_AZ_DEG:+.2f}  el={BORE_EL_DEG:+.2f}")
    print("Teclas: [1/2/3] cambiar marcador | [s] guardar coordenadas | [q] salir")
    run_alignment_sequence(cap, detector, K, D, w, h)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main_alineacion()      # cambia a main() para volver al modo de validación