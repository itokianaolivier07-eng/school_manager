"""Migration 18 : échéance mensuelle unique des écolages."""
from app.core.school import MONTH_FEE_CODES, MONTHLY_DUE_DAY_FIELD

monthly_dates = "\nUNION ALL\n".join(
    f"SELECT due_date_{code} AS due_date"
    for code in MONTH_FEE_CODES.values()
)

MIGRATION_18 = f"""
ALTER TABLE class_tuition_fees ADD COLUMN {MONTHLY_DUE_DAY_FIELD} INTEGER
    CHECK({MONTHLY_DUE_DAY_FIELD} BETWEEN 1 AND 31);

UPDATE class_tuition_fees
SET {MONTHLY_DUE_DAY_FIELD} = (
    SELECT CASE
        WHEN COUNT(DISTINCT substr(due_date, 9, 2)) = 1
        THEN CAST(MAX(substr(due_date, 9, 2)) AS INTEGER)
    END
    FROM ({monthly_dates})
    WHERE due_date IS NOT NULL
);
"""
