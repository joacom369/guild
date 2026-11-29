"""Auditoría rápida de video renderizado (`reel`): sonda `ffprobe`, tira completa (`contacto.png`)
y muestreo a ancho móvil 360 px (`celular_360.png`).

Uso:
    python hoja_contacto.py salida.mp4 revision/
    python hoja_contacto.py salida.mp4 revision/ --fps-contacto 2 --intervalo-celu 2
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


def _exigir_binario(nombre):
    ruta = shutil.which(nombre)
    if not ruta:
        sys.exit(f"Falta '{nombre}' en el PATH. Instalalo antes de auditar el video.")
    return ruta


def _correr_ffprobe(ffprobe, video):
    cmd = [
        ffprobe, "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", str(video),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"ffprobe falló ({res.returncode}): {res.stderr.strip()}")
    datos = json.loads(res.stdout or "{}")
    streams = datos.get("streams") or []
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    if not v_streams:
        sys.exit(f"{video}: no tiene pista de video.")
    return datos, v_streams[0], [s for s in streams if s.get("codec_type") == "audio"]


def _fps_float(raw):
    if not raw:
        return 0.0
    num, _, den = str(raw).partition("/")
    try:
        n = float(num)
        d = float(den) if den else 1.0
        return round(n / d, 3) if d else 0.0
    except ValueError:
        return 0.0


def _armar_tira(ffmpeg, video, salida, fps_expr, escala_w, total_cuadros, max_cols):
    cols = max(1, min(max_cols, total_cuadros))
    rows = max(1, math.ceil(total_cuadros / cols))
    vf = f"fps={fps_expr},scale={escala_w}:-2:flags=lanczos,tile={cols}x{rows}"
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(video), "-frames:v", "1", "-vf", vf, str(salida)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not salida.exists():
        sys.exit(f"ffmpeg falló al generar {salida.name}: {res.stderr.strip()}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Genera probe.json, contacto.png y celular_360.png de un video.")
    p.add_argument("video", help="Ruta al archivo MP4/MOV/WebM a revisar")
    p.add_argument("salida", help="Carpeta destino donde guardar la auditoría")
    p.add_argument("--fps-contacto", type=float, default=1.0, help="Cuadros por segundo para contacto.png (default: 1)")
    p.add_argument("--intervalo-celu", type=float, default=3.0, help="Cada cuántos segundos muestrear celular_360.png (default: 3)")
    args = p.parse_args(argv)

    video = Path(args.video)
    if not video.is_file():
        sys.exit(f"No existe el archivo de video: {video}")
    carpeta = Path(args.salida)
    carpeta.mkdir(parents=True, exist_ok=True)

    ffmpeg = _exigir_binario("ffmpeg")
    ffprobe = _exigir_binario("ffprobe")

    datos, v0, audios = _correr_ffprobe(ffprobe, video)
    duracion = float((datos.get("format") or {}).get("duration") or v0.get("duration") or 1.0)

    resumen = {
        "archivo": str(video.resolve()),
        "ancho": int(v0.get("width") or 0),
        "alto": int(v0.get("height") or 0),
        "fps": _fps_float(v0.get("r_frame_rate") or v0.get("avg_frame_rate")),
        "duracion_s": round(duracion, 2),
        "codec_video": v0.get("codec_name"),
        "pix_fmt": v0.get("pix_fmt"),
        "audio_streams": len(audios),
        "codec_audio": audios[0].get("codec_name") if audios else None,
        "bitrate_kbps": round(float((datos.get("format") or {}).get("bit_rate") or 0) / 1000.0, 1),
    }

    (carpeta / "probe.json").write_text(
        json.dumps({"resumen": resumen, "ffprobe": datos}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    n_contacto = max(1, math.ceil(duracion * max(0.1, args.fps_contacto)))
    _armar_tira(ffmpeg, video, carpeta / "contacto.png", f"{args.fps_contacto}", 240, n_contacto, max_cols=8)

    fps_celu = 1.0 / max(0.5, args.intervalo_celu)
    n_celu = max(1, math.ceil(duracion * fps_celu))
    _armar_tira(ffmpeg, video, carpeta / "celular_360.png", f"1/{args.intervalo_celu}", 360, n_celu, max_cols=6)

    print(
        f"OK probe: {resumen['ancho']}x{resumen['alto']} @ {resumen['fps']} fps · "
        f"{resumen['duracion_s']}s · audio={resumen['codec_audio'] or 'sin audio'}"
    )
    print(f"Generados: {carpeta / 'probe.json'}, {carpeta / 'contacto.png'}, {carpeta / 'celular_360.png'}")


if __name__ == "__main__":
    main()
