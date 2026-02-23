"""
Limpieza de evidencias según config.settings.
Estructura válida: SCREENSHOTS_DIR / [user_key] / [modulo_o_sistema] / archivo.png
"""
import os
import shutil
from pathlib import Path

# Importar después de que el proyecto esté en el path (tests/scripts lo aseguran)
def _get_config():
    from config.settings import SCREENSHOTS_DIR, EVIDENCIAS_DIR, EJECUCION_NAME, EJECUCION_ACTUAL_DIR
    return SCREENSHOTS_DIR, EVIDENCIAS_DIR, EJECUCION_NAME, EJECUCION_ACTUAL_DIR


def _is_valid_screenshot_path(png_path: Path, screenshots_dir: Path) -> bool:
    """
    True si el .png está bajo SCREENSHOTS_DIR y cumple:
    SCREENSHOTS_DIR / user_key / modulo_o_sistema / archivo.png (al menos 3 niveles bajo screenshots).
    """
    try:
        png_path = png_path.resolve()
        screenshots_dir = screenshots_dir.resolve()
        if screenshots_dir not in png_path.parents and png_path != screenshots_dir:
            return False
        relative = png_path.relative_to(screenshots_dir)
        parts = relative.parts
        # Debe ser user_key / modulo / file.png
        if len(parts) < 3:
            return False
        return True
    except (ValueError, TypeError):
        return False


def clean_orphan_screenshots(screenshots_dir: str = None):
    """
    Elimina .png que no estén en la jerarquía válida bajo config.settings.SCREENSHOTS_DIR.
    Opcionalmente limpia carpetas user_key vacías.

    Estructura válida: SCREENSHOTS_DIR / [user_key] / [modulo_o_sistema] / archivo.png
    """
    SCREENSHOTS_DIR, EVIDENCIAS_DIR, _, _ = _get_config()
    base = Path(screenshots_dir or SCREENSHOTS_DIR)
    if not base.exists():
        return 0

    orphan_count = 0
    # Buscar .png en evidencias (y en base) que no cumplan la estructura
    for png_file in base.rglob("*.png"):
        if not _is_valid_screenshot_path(png_file, base):
            try:
                png_file.unlink()
                print(f"   🗑️  Eliminado (fuera de jerarquía): {png_file.relative_to(base)}")
                orphan_count += 1
            except Exception as e:
                print(f"   ⚠️  No se pudo eliminar {png_file}: {e}")

    # Eliminar carpetas vacías bajo SCREENSHOTS_DIR (user_key o modulo vacíos)
    for dirpath, dirnames, filenames in list(os.walk(base, topdown=False)):
        dirpath = Path(dirpath)
        if dirpath == base:
            continue
        try:
            rel = dirpath.relative_to(base)
            if len(rel.parts) >= 1 and not any(dirpath.iterdir()):
                dirpath.rmdir()
                print(f"   🗑️  Carpeta vacía eliminada: {rel}")
        except (ValueError, OSError):
            pass

    if orphan_count > 0:
        print(f"✅ {orphan_count} archivo(s) huérfano(s) eliminado(s)")
    else:
        print(f"✅ No se encontraron archivos huérfanos bajo {base}")
    return orphan_count


def clean_execution_directory(ejecucion_name: str = None):
    """
    Limpia la carpeta de ejecución (evidencias/EJECUCION_NAME).
    Si no se pasa nombre, usa config.settings.EJECUCION_NAME.
    """
    _, EVIDENCIAS_DIR, default_name, _ = _get_config()
    name = ejecucion_name or default_name
    ejecucion_path = Path(EVIDENCIAS_DIR) / name
    if not ejecucion_path.exists():
        print(f"ℹ️  Carpeta de ejecución no existe: {name}")
        return True
    try:
        shutil.rmtree(ejecucion_path)
        print(f"✅ Carpeta de ejecución limpiada: {name}")
        return True
    except Exception as e:
        print(f"⚠️  Error al limpiar {name}: {e}")
        return False


def clean_all_orphans_and_execution(ejecucion_name: str = None):
    """
    Limpia huérfanos bajo SCREENSHOTS_DIR y opcionalmente la carpeta de ejecución.
    Usa siempre config.settings para rutas y nombre por defecto.
    """
    SCREENSHOTS_DIR, _, EJECUCION_NAME, _ = _get_config()
    print("🧹 Limpiando evidencias (config.settings.SCREENSHOTS_DIR)...")
    print(f"   Base: {SCREENSHOTS_DIR}")
    print("")
    print("1. Eliminando screenshots fuera de jerarquía y carpetas vacías...")
    clean_orphan_screenshots()
    print("")
    name = ejecucion_name or EJECUCION_NAME
    print(f"2. Limpiando ejecución: {name}...")
    clean_execution_directory(name)
    print("")
    print("✅ Limpieza completada")
    return True


# Compatibilidad con llamadas antiguas que pasaban reports_base_dir
def clean_orphan_screenshots_legacy(reports_base_dir: str = "reports"):
    """Redirige a clean_orphan_screenshots usando config (ignora reports_base_dir)."""
    return clean_orphan_screenshots()
