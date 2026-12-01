"""Migration 16 : tarifs de droit distincts selon le type d'inscription."""
MIGRATION_16 = """
ALTER TABLE class_tuition_fees
    ADD COLUMN droit_returning_amount INTEGER NOT NULL DEFAULT 0
    CHECK(droit_returning_amount >= 0);
UPDATE class_tuition_fees
SET droit_returning_amount = droit_amount;

ALTER TABLE student_enrollments
    ADD COLUMN enrollment_type TEXT NOT NULL DEFAULT 'new'
    CHECK(enrollment_type IN ('new', 'returning'));
UPDATE student_enrollments
SET enrollment_type = CASE
    WHEN school_year = (
        SELECT MIN(previous.school_year)
        FROM student_enrollments previous
        WHERE previous.student_id = student_enrollments.student_id
    ) THEN 'new'
    ELSE 'returning'
END;
"""
