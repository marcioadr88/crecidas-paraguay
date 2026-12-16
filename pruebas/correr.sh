#!/bin/sh
# Corre un guion de pruebas con Playwright sin instalar nada en el sistema: ./correr.sh tamanios.py
cd "$(dirname "$0")" && exec uv run --quiet --with playwright==1.66.0 python "$@"
