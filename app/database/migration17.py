"""Migration 17 : dates limites des frais par classe et année scolaire."""
from app.core.school import FEE_ITEM_CODES

MIGRATION_17 = "\n".join(
    f"ALTER TABLE class_tuition_fees ADD COLUMN due_date_{code} TEXT;"
    for code in FEE_ITEM_CODES
)
