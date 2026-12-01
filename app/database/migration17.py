"""Migration 17 : dates limites des frais par classe et année scolaire."""
from app.core.school import FEE_DUE_DATE_FIELDS

MIGRATION_17 = "\n".join(
    f"ALTER TABLE class_tuition_fees ADD COLUMN {column} TEXT;"
    for column in FEE_DUE_DATE_FIELDS.values()
)
