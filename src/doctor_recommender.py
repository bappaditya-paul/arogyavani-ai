import pandas as pd
from pathlib import Path

# Load doctors data (CSV located in dataset folder)
DOCTORS_CSV = Path(r"e:/Coding/ArogyaVani (आरोग्यवाणी)/dataset/doctors.csv")

# Lazy load to avoid re-reading on every request
_doctors_df = None

def _load_doctors() -> pd.DataFrame:
    global _doctors_df
    if _doctors_df is None:
        _doctors_df = pd.read_csv(DOCTORS_CSV)
        # Normalise columns to lower‑case strings for easier comparison
        _doctors_df["Specialty"] = _doctors_df["Specialty"].astype(str).str.lower()
        _doctors_df["City"] = _doctors_df["City"].astype(str).str.lower()
        # Convert rating to float and open flag to boolean
        _doctors_df["Rating"] = pd.to_numeric(_doctors_df["Rating"], errors="coerce").fillna(0)
        _doctors_df["IsOpen"] = _doctors_df["IsOpen"].astype(str).str.lower().map({"yes": True, "no": False})
    return _doctors_df


def recommend_doctors(specialty: str, city: str, top_n: int = 3) -> pd.DataFrame:
    """Return the top *top_n* doctors for a given *specialty* in *city*.

    The recommendation criteria are:
    1️⃣  Doctor must be open (IsOpen == True) – open doctors are prioritized.
    2️⃣  Higher rating first.
    3️⃣  If fewer than *top_n* open doctors exist, fall back to closed ones.
    """
    df = _load_doctors()
    # Filter by specialty and city (case‑insensitive)
    filtered = df[(df["Specialty"] == specialty.lower()) & (df["City"] == city.lower())]
    if filtered.empty:
        return pd.DataFrame()  # Caller can handle "no matches"

    # Sort – open doctors first, then rating descending
    sorted_df = filtered.sort_values(["IsOpen", "Rating"], ascending=[False, False])
    return sorted_df.head(top_n)


def get_available_cities() -> list[str]:
    """Return a sorted list of distinct cities present in the doctors dataset."""
    df = _load_doctors()
    return sorted(df["City"].str.title().unique())
