"""Règles de facturation scolaire et année scolaire septembre -> juin."""
from datetime import date

SCHOOL_MONTHS = (9, 10, 11, 12, 1, 2, 3, 4, 5, 6)
MONTH_NAMES = {1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril", 5: "Mai", 6: "Juin", 7: "Juillet",
               8: "Août", 9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"}
MONTH_ABBR = {1: "Jan", 2: "Fév", 3: "Mar", 4: "Avr", 5: "Mai", 6: "Juin", 7: "Juil", 8: "Août",
              9: "Sep", 10: "Oct", 11: "Nov", 12: "Déc"}
EXPENSE_CATEGORIES = {
    "loyer": "Loyer",
    "electricite": "Électricité",
    "eau": "Eau",
    "autre": "Autre charge",
}
METHODS = {"cash": "Espèces", "mobile_money": "Mobile Money", "bank": "Banque / virement"}
KINDS = {"registration": "Inscription", "monthly": "Écolage"}
ENROLLMENT_TYPES = {"new": "Nouvelle inscription", "returning": "Réinscription"}
FIXED_FEE_ITEMS = {
    "droit": "Droit",
    "photocopie": "Photocopie",
    "tenue": "Tenue",
    "activity_1": "Calendrier",
    "activity_2": "Classe verte",
    "activity_3": "Enveloppe",
    "activity_4": "Fête de fin d'année",
    "activity_5": "Autre",
}
CORE_FEE_CODES = ("droit", "photocopie", "tenue")
ACTIVITY_FEE_CODES = (
    "activity_1", "activity_2", "activity_3", "activity_4", "activity_5",
)
MONTH_FEE_CODES = {
    9: "september", 10: "october", 11: "november", 12: "december",
    1: "january", 2: "february", 3: "march", 4: "april", 5: "may", 6: "june",
}
MONTHS_BY_FEE_CODE = {code: month for month, code in MONTH_FEE_CODES.items()}
FEE_ITEM_LABELS = {
    **FIXED_FEE_ITEMS,
    **{code: MONTH_NAMES[month] for month, code in MONTH_FEE_CODES.items()},
}
FEE_ITEM_CODES = CORE_FEE_CODES + tuple(MONTHS_BY_FEE_CODE) + ACTIVITY_FEE_CODES
MONTHLY_DUE_DAY_FIELD = "monthly_due_day"
FEE_DUE_DATE_FIELDS = {
    code: f"due_date_{code}" for code in FEE_ITEM_CODES
    if code not in MONTHS_BY_FEE_CODE
}
FEE_AMOUNT_FIELDS = {
    "droit": "droit_amount",
    "photocopie": "photocopy_amount",
    "tenue": "uniform_amount",
    "activity_1": "activity_1_amount",
    "activity_2": "activity_2_amount",
    "activity_3": "activity_3_amount",
    "activity_4": "activity_4_amount",
    "activity_5": "activity_5_amount",
}
MAX_AMOUNT = 10_000_000
SCHOOL_LEVELS = (
    "Crèche", "Garderie", "PS", "MS", "GS", "CP", "CE1", "CE2", "CM1", "CM2",
    "6è", "5è", "4è", "3è",
)
LEVEL_AGE_RANGES = {
    "Crèche": (1, 3), "Garderie": (3, 5), "MS": (4, 5), "PS": (3, 4), "GS": (5, 6),
    "CP": (6, 7), "CE1": (7, 8), "CE2": (8, 9), "CM1": (9, 10), "CM2": (10, 11),
    "6è": (11, 12), "5è": (12, 13), "4è": (13, 14), "3è": (14, 15),
}
MIN_AGE, MAX_AGE = 1, 19
MIN_AGE_MONTHS = 4
DEFAULT_CAPACITY = 45


def current_school_year(today=None) -> str:
    today = today or date.today()
    start = today.year if today.month >= 9 else today.year - 1
    return f"{start}-{start + 1}"


def school_year_months(school_year) -> list:
    """Mois (année, mois) d'une année scolaire, de septembre à juin."""
    start = int(str(school_year).split("-")[0])
    return [(start, month) if month >= 9 else (start + 1, month) for month in SCHOOL_MONTHS]


def school_year_bounds(school_year) -> tuple:
    """Bornes ISO (début, fin) d'une année scolaire."""
    start = int(str(school_year).split("-")[0])
    return f"{start}-09-01", f"{start + 1}-06-30"


def months_elapsed(today=None) -> int:
    """Nombre de mois d'écolage échus à cette date (septembre = 1 ... juin = 10)."""
    m = (today or date.today()).month
    if m in SCHOOL_MONTHS:
        return SCHOOL_MONTHS.index(m) + 1
    return 10 if m in (7, 8) else 0


def net_monthly(amount: int, discount: int) -> int:
    return amount * (100 - discount) // 100


def fmt_ar(n) -> str:
    return f"{int(n):,}".replace(",", " ") + " Ar"


def mention(avg):
    if avg is None:
        return ""
    return ("Très bien" if avg >= 16 else "Bien" if avg >= 14 else "Assez bien" if avg >= 12
            else "Passable" if avg >= 10 else "Insuffisant")
