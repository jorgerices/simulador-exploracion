"""Verificador de prueba de transferencia (Core Bloque 45)."""

from __future__ import annotations

import sys
from transferencia import OBSERVACIONES_TRANSFERENCIA


def main() -> int:
    ok_count = 0
    for obs in OBSERVACIONES_TRANSFERENCIA:
        ok = bool(obs["ok"]())
        print(f"[{'OK' if ok else 'FALLA'}] {obs['id']}: {obs['descripcion']}")
        if ok:
            ok_count += 1
    print(f"{ok_count} de {len(OBSERVACIONES_TRANSFERENCIA)} comprobaciones cumplidas")
    return 0 if ok_count == len(OBSERVACIONES_TRANSFERENCIA) else 1


if __name__ == "__main__":
    sys.exit(main())
