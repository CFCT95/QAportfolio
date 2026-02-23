#!/usr/bin/env python3
"""
Script temporal de salud del framework para entrega QA Platform.
Valida: (a) SCREENSHOTS_DIR escribible, (b) dependencias de requirements.txt instaladas,
(c) ausencia de screenshots huérfanos tras limpieza.

Uso: python check_health.py [--run-cleanup]
  --run-cleanup  Ejecuta limpieza antes de comprobar huérfanos (recomendado para validación).
"""
import os
import sys
import subprocess
from pathlib import Path


def _project_root():
    root = Path(__file__).resolve().parent
    if (root / "config" / "settings.py").exists():
        return root
    # Si se ejecuta desde otro dir
    for p in [Path.cwd(), Path.cwd().parent]:
        if (p / "config" / "settings.py").exists():
            return p
    return root


def check_screenshots_dir_writable():
    """a) Verifica que config.settings.SCREENSHOTS_DIR exista y sea escribible."""
    sys.path.insert(0, str(_project_root()))
    from config.settings import SCREENSHOTS_DIR
    path = Path(SCREENSHOTS_DIR)
    try:
        path.mkdir(parents=True, exist_ok=True)
        test_file = path / ".health_write_test"
        test_file.write_text("ok")
        test_file.unlink()
        print(f"  ✅ SCREENSHOTS_DIR escribible: {SCREENSHOTS_DIR}")
        return True
    except Exception as e:
        print(f"  ❌ SCREENSHOTS_DIR no escribible: {SCREENSHOTS_DIR} — {e}")
        return False


def check_requirements_installed():
    """b) Verifica que las dependencias de requirements.txt estén instaladas."""
    root = _project_root()
    req_file = root / "requirements.txt"
    if not req_file.exists():
        print("  ⚠️  requirements.txt no encontrado")
        return True
    try:
        with open(req_file, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        pkgs = []
        for line in lines:
            # Ignorar opcionales o líneas que no son paquetes
            if "==" in line:
                name = line.split("==")[0].strip()
            else:
                name = line.split("[")[0].strip() if "[" in line else line.strip()
            if name and not name.startswith("-"):
                pkgs.append(name)
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show"] + pkgs,
            capture_output=True,
            text=True,
            cwd=str(root),
        )
        missing = []
        for p in pkgs:
            out = subprocess.run(
                [sys.executable, "-m", "pip", "show", p],
                capture_output=True,
                text=True,
                cwd=str(root),
            )
            if out.returncode != 0 or "Name:" not in (out.stdout or ""):
                missing.append(p)
        if missing:
            print(f"  ❌ Dependencias no instaladas: {', '.join(missing)}")
            print("     Ejecuta: pip install -r requirements.txt")
            return False
        print(f"  ✅ Dependencias de requirements.txt instaladas ({len(pkgs)} paquetes)")
        return True
    except Exception as e:
        print(f"  ❌ Error al comprobar dependencias: {e}")
        return False


def check_platform_users_configured():
    """d) Verifica que los 4 usuarios de Platform estén configurados (profesor, rector, coordinador, alumno)."""
    sys.path.insert(0, str(_project_root()))
    try:
        from config.settings import QA_USERS_PLATFORM, USER_KEY_TO_FOLDER_NAME
        expected_keys = {"cristian", "rector_torres", "coordinador_torres", "cristian_alumno"}
        missing = expected_keys - set(QA_USERS_PLATFORM.keys())
        if missing:
            print(f"  ❌ Usuarios no configurados en QA_USERS_PLATFORM: {', '.join(sorted(missing))}")
            return False
        folders = [USER_KEY_TO_FOLDER_NAME.get(k, k) for k in expected_keys]
        print(f"  ✅ 4 usuarios configurados: {', '.join(sorted(QA_USERS_PLATFORM.keys()))} → carpetas: {', '.join(sorted(set(folders)))}")
        return True
    except Exception as e:
        print(f"  ❌ Error al comprobar usuarios: {e}")
        return False


def check_no_orphan_screenshots(run_cleanup: bool):
    """c) Tras opcional limpieza, verifica que no queden .png fuera de la jerarquía válida."""
    root = _project_root()
    sys.path.insert(0, str(root))
    if run_cleanup:
        try:
            from utils.cleanup_orphans import clean_all_orphans_and_execution
            from config.settings import EJECUCION_NAME
            clean_all_orphans_and_execution(ejecucion_name=os.environ.get("EJECUCION_NAME") or EJECUCION_NAME)
        except Exception as e:
            print(f"  ⚠️  Limpieza previa falló: {e}")
    from config.settings import SCREENSHOTS_DIR
    base = Path(SCREENSHOTS_DIR).resolve()
    orphans_final = []
    # Dentro de SCREENSHOTS_DIR: válido solo user_key / modulo / archivo.png (3 niveles)
    if base.exists():
        for png in base.rglob("*.png"):
            try:
                if len(png.relative_to(base).parts) < 3:
                    orphans_final.append(str(png))
            except ValueError:
                orphans_final.append(str(png))
    # Aviso (no fallo): .png en reports/ son rutas legacy
    reports_dir = root / "reports"
    legacy_count = 0
    if reports_dir.exists():
        legacy_count = len(list(reports_dir.rglob("*.png")))
    if legacy_count > 0:
        print(f"  ⚠️  Screenshots legacy en reports/ (no afectan salud): {legacy_count}")
    if orphans_final:
        print(f"  ❌ Screenshots huérfanos bajo SCREENSHOTS_DIR (fuera de user/modulo/archivo): {len(orphans_final)}")
        for o in orphans_final[:10]:
            print(f"     {o}")
        if len(orphans_final) > 10:
            print(f"     ... y {len(orphans_final) - 10} más")
        return False
    print("  ✅ No hay screenshots huérfanos bajo SCREENSHOTS_DIR tras limpieza")
    return True


def main():
    run_cleanup = "--run-cleanup" in sys.argv
    root = _project_root()
    os.chdir(root)
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("  Check de salud - Framework QA Platform")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("")
    ok = True
    print("a) SCREENSHOTS_DIR escribible")
    ok = check_screenshots_dir_writable() and ok
    print("")
    print("b) Dependencias requirements.txt")
    ok = check_requirements_installed() and ok
    print("")
    print("c) Sin screenshots huérfanos" + (" (tras limpieza)" if run_cleanup else ""))
    ok = check_no_orphan_screenshots(run_cleanup) and ok
    print("")
    print("d) Usuarios Platform (4 perfiles)")
    ok = check_platform_users_configured() and ok
    print("")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    if ok:
        print("  ✅ Salud OK")
    else:
        print("  ❌ Hay incidencias; revisar arriba.")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
