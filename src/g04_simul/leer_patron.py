# Día 0: lee pattern_sample.json e imprime el tipo de la raíz y sus claves.
# La ruta se calcula desde este archivo, así que el script funciona desde cualquier carpeta.
import json
from pathlib import Path

ruta = Path(__file__).resolve().parents[2] / "data" / "pattern_sample.json"
with open(ruta, encoding="utf-8") as f:
    datos = json.load(f)

print("Tipo de la raíz:", type(datos).__name__)

if isinstance(datos, dict):
    print("Claves:", list(datos.keys()))
    for clave, valor in datos.items():
        print(clave, "->", type(valor).__name__)
