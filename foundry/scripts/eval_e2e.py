"""Suite E2E determinista (cero costo de tokens): verifica la cadena quarry -> assay -> hallmark -> foreman
sobre una carpeta fixture sintética, y comprueba que un número huérfano falle como corresponde.

Uso:
    python foundry/scripts/eval_e2e.py
"""
import json
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FICHA = RAIZ / "quarry" / "scripts" / "ficha.py"
CORRIDA = RAIZ / "assay" / "scripts" / "corrida.py"
CIFRAS = RAIZ / "hallmark" / "scripts" / "cifras.py"
PULSO = RAIZ / "foreman" / "scripts" / "pulso.py"
GUARDIA = RAIZ / "adaptadores" / "ejemplos" / "hooks" / "guardia_secretos.py"


def _correr(cmd, debe_andar=True, entrada=None):
    r = subprocess.run(cmd, input=entrada, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if debe_andar and r.returncode != 0:
        raise AssertionError(f"Falló {cmd}: rc={r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    hoy = date.today().isoformat()
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        foto = t / "foto"
        foto.mkdir()
        (foto / "ventas.csv").write_text("zona,monto\nnorte,1000\nsur,500\n", encoding="utf-8")

        # 1. Quarry: generar y verificar FICHA.json
        _correr([sys.executable, str(FICHA), str(foto), "--origen", "fixture.ventas", "--consulta", "SELECT *", "--periodo", "2026-12"])
        _correr([sys.executable, str(FICHA), str(foto), "--verificar"])
        assert (foto / "FICHA.json").is_file()

        # 2. Assay: corrida reproducible leyendo entrada verificada
        script_calc = t / "calc.py"
        script_calc.write_text(
            "import csv, json, os\n"
            "from pathlib import Path\n"
            "rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))\n" if False else
            "import csv, json, os, sys\n"
            "from pathlib import Path\n"
            "with open(sys.argv[1], encoding='utf-8') as f:\n"
            "    rows = list(csv.DictReader(f))\n"
            "total = sum(int(r['monto']) for r in rows)\n"
            "cuota_norte = int(rows[0]['monto']) / total\n"
            "out = Path(os.environ['CORRIDA_DIR']) / 'resumen.json'\n"
            "out.write_text(json.dumps({'total': total, 'cuota_norte': round(cuota_norte, 4)}), encoding='utf-8')\n",
            encoding="utf-8",
        )
        salidas = t / "salidas"
        _correr([
            sys.executable, str(CORRIDA),
            "--nombre", "resumen",
            "--entrada", str(foto),
            "--salidas", str(salidas),
            "--semilla", "42",
            "--", sys.executable, str(script_calc), str(foto / "ventas.csv"),
        ])
        corr_dirs = list(salidas.glob("*_resumen"))
        assert len(corr_dirs) == 1
        assert (corr_dirs[0] / "CORRIDA.json").is_file()
        _correr([sys.executable, str(CORRIDA), "--verificar", str(corr_dirs[0])])

        # 3. Hallmark: entregable limpio (0 huérfanas) vs huérfana inyectada (rc != 0)
        informe_ok = t / "informe_ok.md"
        informe_ok.write_text("El total vendido fue de 1.500 pesos y el norte concentró el 66,7 %.\n", encoding="utf-8")
        _correr([sys.executable, str(CIFRAS), str(informe_ok), "--fuentes", str(corr_dirs[0]), "--decimal", ","])

        informe_mal = t / "informe_mal.md"
        informe_mal.write_text("El total vendido fue de 1.500 pesos y hubo un extra inventado de 9.999 pesos.\n", encoding="utf-8")
        r_mal = _correr([sys.executable, str(CIFRAS), str(informe_mal), "--fuentes", str(corr_dirs[0]), "--decimal", ","], debe_andar=False)
        assert r_mal.returncode != 0, "cifras.py debía fallar ante la cifra huérfana 9.999"

        # 4. Foreman: verificación de cierre con ESTADO.md y DELEGACIONES.md
        reg = t / ".foreman"
        reg.mkdir()
        (reg / "IDEAS.md").write_text("| Fecha | Área | Idea | Por qué importa | Estado |\n|---|---|---|---|---|\n", encoding="utf-8")
        (reg / "AUTOMATIZACIONES.md").write_text("| Fecha | Automatización | Escalón | Tarea | Predicción (fechada) | Lentes | Medición |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
        (reg / "DELEGACIONES.md").write_text(
            f"| Fecha | Proyecto | Oficio | Equipo | Para qué | Comprobación | Costo (est. / real / cuota %) | ¿Se usó? | Qué faltó |\n"
            f"|---|---|---|---|---|---|---|---|---|\n"
            f"| {hoy} | Demo | assay | 1 local | cálculo | cifras.py 0 huérfanas | bajo | Sí | |\n",
            encoding="utf-8",
        )
        proj = t / "ProyectoDemo"
        proj.mkdir()
        (proj / "ESTADO.md").write_text(f"# Estado\n\n## Tramos\n- {hoy} · corrida limpia · cerrado\n", encoding="utf-8")
        _correr([sys.executable, str(PULSO), "--cierre", "--estricto", "--registros", str(reg), "--proyecto", str(proj), "--hoy", hoy])

        # 5. Trayectoria 1: alterar dato tras FICHA.json debe bloquear corrida.py
        (foto / "ventas.csv").write_text("zona,monto\nnorte,9999\nsur,500\n", encoding="utf-8")
        r_tamper = _correr([
            sys.executable, str(CORRIDA),
            "--nombre", "resumen-tamper",
            "--entrada", str(foto),
            "--salidas", str(salidas),
            "--semilla", "42",
            "--", sys.executable, str(script_calc), str(foto / "ventas.csv"),
        ], debe_andar=False)
        assert r_tamper.returncode != 0, "corrida.py debía rechazar datos alterados tras FICHA.json"

        # 6. Trayectoria 2: pulso.py --cierre --estricto debe fallar si falta el tramo de hoy
        proj_incompleto = t / "ProyectoSinTramo"
        proj_incompleto.mkdir()
        (proj_incompleto / "ESTADO.md").write_text("# Estado\n\n## Tramos\n- 2020-01-01 · viejo · ok\n", encoding="utf-8")
        r_cierre_mal = _correr([
            sys.executable, str(PULSO), "--cierre", "--estricto",
            "--registros", str(reg), "--proyecto", str(proj_incompleto), "--hoy", hoy,
        ], debe_andar=False)
        assert r_cierre_mal.returncode != 0, "pulso.py --cierre --estricto debía fallar sin tramo de hoy"

        # 7. Guardrail 3: guardia_secretos bloquea .env y permite script normal
        r_sec_ok = _correr(
            [sys.executable, str(GUARDIA)],
            entrada=json.dumps({"tool_input": {"path": str(t / "analisis.py")}}),
        )
        assert r_sec_ok.returncode == 0
        r_sec_mal = _correr(
            [sys.executable, str(GUARDIA)],
            debe_andar=False,
            entrada=json.dumps({"tool_input": {"path": str(t / ".env")}}),
        )
        assert r_sec_mal.returncode == 2, f"guardia_secretos debía devolver rc=2 ante .env, dio {r_sec_mal.returncode}"

        # 8. Zero-work guards en cifras.py: 0 cifras verificables o fuentes vacías deben fallar salvo --permitir-vacio
        informe_sin_cifras = t / "informe_sin_cifras.md"
        informe_sin_cifras.write_text("Resumen sin cifras en 2026 con 3 puntos.\n", encoding="utf-8")
        r_zw_ent = _correr(
            [sys.executable, str(CIFRAS), str(informe_sin_cifras), "--fuentes", str(corr_dirs[0]), "--decimal", ","],
            debe_andar=False,
        )
        assert r_zw_ent.returncode != 0, "cifras.py debía fallar con 0 cifras verificables sin --permitir-vacio"
        _correr([
            sys.executable, str(CIFRAS), str(informe_sin_cifras),
            "--fuentes", str(corr_dirs[0]), "--decimal", ",", "--permitir-vacio",
        ])

        fuentes_vacias = t / "fuentes_vacias"
        fuentes_vacias.mkdir()
        r_zw_src = _correr(
            [sys.executable, str(CIFRAS), str(informe_ok), "--fuentes", str(fuentes_vacias), "--decimal", ","],
            debe_andar=False,
        )
        assert r_zw_src.returncode != 0, "cifras.py debía fallar con fuentes vacías sin --permitir-vacio"

    print("EVAL_E2E_OK: quarry -> assay -> hallmark (0 huérfanas + rechazo 9.999 + zero-work) -> foreman cierre + trayectoria + guardrails")


if __name__ == "__main__":
    main()
