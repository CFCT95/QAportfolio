"""
Utilidad para limpiar archivos huérfanos (screenshots sueltos) antes de ejecutar pruebas
"""
import os
from pathlib import Path


def clean_orphan_screenshots(reports_base_dir: str = "reports"):
    """
    Elimina todos los archivos .png que estén fuera de la estructura jerárquica correcta
    
    Estructura válida: reports/ejecuciones/[prueba]/screenshots/[usuario]/[calendario|sistema]/[archivo].png
    Cualquier .png fuera de esta estructura se considera huérfano y se elimina
    
    Args:
        reports_base_dir: Directorio base de reports (por defecto "reports")
    """
    reports_path = Path(reports_base_dir)
    if not reports_path.exists():
        return
    
    orphan_count = 0
    orphan_files = []
    
    # Buscar todos los archivos .png en reports
    for png_file in reports_path.rglob("*.png"):
        # Verificar si está en estructura válida
        parts = png_file.parts
        
        # Estructura válida debe tener al menos:
        # reports/ejecuciones/[prueba]/screenshots/[usuario]/[calendario|sistema]/[archivo].png
        # Eso son al menos 6 niveles de profundidad desde reports/
        depth_from_reports = len(parts) - 1  # -1 porque reports es el índice 0
        
        # Verificar estructura
        is_valid = False
        
        if depth_from_reports >= 5:
            # Verificar que tenga la estructura correcta
            try:
                # Debe estar en ejecuciones/[prueba]/screenshots/[usuario]/[calendario|sistema]/
                if "ejecuciones" in parts and "screenshots" in parts:
                    ejecuciones_idx = parts.index("ejecuciones")
                    screenshots_idx = parts.index("screenshots")
                    
                    # Debe haber al menos: ejecuciones/[prueba]/screenshots/[usuario]/[calendario|sistema]
                    if screenshots_idx > ejecuciones_idx + 1:
                        # Verificar que después de screenshots haya usuario y luego calendario/sistema
                        if screenshots_idx + 2 < len(parts):
                            is_valid = True
            except (ValueError, IndexError):
                pass
        
        # Si no es válido, es huérfano
        if not is_valid:
            orphan_files.append(png_file)
            orphan_count += 1
    
    # Eliminar archivos huérfanos
    for orphan_file in orphan_files:
        try:
            orphan_file.unlink()
            print(f"   🗑️  Eliminado: {orphan_file.relative_to(reports_path)}")
        except Exception as e:
            print(f"   ⚠️  No se pudo eliminar {orphan_file}: {str(e)}")
    
    if orphan_count > 0:
        print(f"✅ {orphan_count} archivo(s) huérfano(s) eliminado(s)")
    else:
        print(f"✅ No se encontraron archivos huérfanos")
    
    return orphan_count


def clean_execution_directory(ejecucion_name: str, reports_base_dir: str = "reports"):
    """
    Limpia completamente una carpeta de ejecución antes de iniciar una nueva prueba
    
    Args:
        ejecucion_name: Nombre de la ejecución (ej: "prueba#2")
        reports_base_dir: Directorio base de reports
    """
    ejecucion_path = Path(reports_base_dir) / "ejecuciones" / ejecucion_name
    
    if ejecucion_path.exists():
        import shutil
        try:
            shutil.rmtree(ejecucion_path)
            print(f"✅ Carpeta de ejecución limpiada: {ejecucion_name}")
            return True
        except Exception as e:
            print(f"⚠️  Error al limpiar carpeta {ejecucion_name}: {str(e)}")
            return False
    else:
        print(f"ℹ️  Carpeta de ejecución no existe: {ejecucion_name}")
        return True


def clean_all_orphans_and_execution(ejecucion_name: str = None, reports_base_dir: str = "reports"):
    """
    Limpia archivos huérfanos y opcionalmente una carpeta de ejecución específica
    
    Args:
        ejecucion_name: Nombre de la ejecución a limpiar (opcional)
        reports_base_dir: Directorio base de reports
    """
    print("🧹 Limpiando archivos huérfanos y ejecuciones anteriores...")
    print("")
    
    # Limpiar archivos huérfanos
    print("1. Eliminando screenshots huérfanos...")
    clean_orphan_screenshots(reports_base_dir)
    print("")
    
    # Limpiar ejecución específica si se proporciona
    if ejecucion_name:
        print(f"2. Limpiando ejecución: {ejecucion_name}...")
        clean_execution_directory(ejecucion_name, reports_base_dir)
        print("")
    
    print("✅ Limpieza completada")
    return True

