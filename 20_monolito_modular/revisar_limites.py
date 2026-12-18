"""
Python NO impide saltarse la puerta de un módulo: es solo un acuerdo.
Este script lo revisa. (En un proyecto real: la librería import-linter.)

Ejecutar:  python revisar_limites.py
"""

import ast  # lee código Python sin ejecutarlo
import sys
from pathlib import Path

RAIZ = Path(__file__).parent
errores = []

for archivo in sorted((RAIZ / "modulos").glob("*/**/*.py")):
    ruta = archivo.relative_to(RAIZ)
    mi_modulo = ruta.parts[1]  # modulos/pedidos/servicio.py -> "pedidos"

    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        # Junto todo lo que importa este archivo, como "modulos.productos.router"
        if isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
            importados = [f"{nodo.module}.{n.name}" for n in nodo.names]
        elif isinstance(nodo, ast.Import):
            importados = [n.name for n in nodo.names]
        else:
            continue

        for nombre in importados:
            partes = nombre.split(".")
            if partes[0] != "modulos" or len(partes) < 3 or partes[1] == mi_modulo:
                continue
            # ¿Lo que importa es un archivo de adentro de OTRO módulo?
            # (router se permite: está en la puerta con el mismo nombre)
            es_privado = len(partes) > 3 or (
                partes[2] != "router"
                and (RAIZ / "modulos" / partes[1] / f"{partes[2]}.py").exists()
            )
            if es_privado:
                errores.append(f"❌ {ruta}:{nodo.lineno} se salta la puerta: {nombre}")

print("\n".join(errores) or "✅ Todos los módulos usan la puerta")
sys.exit(1 if errores else 0)
