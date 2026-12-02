#!/usr/bin/env python3
"""Script de inicialización de datos (seed) para RetailFlow AI.

Puebla el catálogo de productos con un lote representativo de retail (almacén,
bebidas, lácteos, limpieza y frescos), incluyendo productos con stock saludable,
bajo stock y agotados.

El script es idempotente: comprueba la existencia de cada SKU antes de insertar,
evitando duplicados o sobreescrituras en ejecuciones repetidas.

Uso:
    python scripts/seed_data.py
"""

import sys
from pathlib import Path

# Añadir la raíz del proyecto al sys.path para importar los módulos de app
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from sqlalchemy import select  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models.product import Product  # noqa: E402
from app.data.seed_products import SAMPLE_PRODUCTS  # noqa: E402

def seed_database() -> None:
    """Inserta productos iniciales en la base de datos de manera idempotente."""
    # Asegura que las tablas existan (especialmente útil en bases vacías como PostgreSQL)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    inserted_count = 0
    skipped_count = 0

    try:
        print("[RetailFlow AI] Iniciando carga de datos semilla (seed)...")
        for item in SAMPLE_PRODUCTS:
            stmt = select(Product).where(Product.sku == item["sku"])
            existing = db.execute(stmt).scalar_one_or_none()

            if existing is None:
                new_product = Product(
                    name=item["name"],
                    sku=item["sku"],
                    category=item["category"],
                    price=item["price"],
                    stock=item["stock"],
                    minimum_stock=item["minimum_stock"],
                )
                db.add(new_product)
                inserted_count += 1
                print(f"  + Insertado: {item['sku']} - {item['name']} (Stock: {item['stock']})")
            else:
                skipped_count += 1
                print(f"  = Omitido (ya existe): {item['sku']} - {item['name']}")

        db.commit()
        print(f"\n[RetailFlow AI] Seed completado con éxito.")
        print(f"  - Nuevos insertados: {inserted_count}")
        print(f"  - Ya existentes (sin cambios): {skipped_count}")
        print(f"  - Total procesados: {len(SAMPLE_PRODUCTS)}")

    except Exception as exc:
        db.rollback()
        print(f"[Error] Falló la inserción de datos semilla: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
