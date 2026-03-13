"""
Pandera DataFrameModel for the Berlin Einwohnerregisterstatistik — Datenmatrix EWR_E.

Source: Abgestimmter Datenpool Berlin, Amt für Statistik Berlin-Brandenburg (04/2018)
Matrix: EWR_E — Melderechtlich registrierte Einwohner mit Hauptwohnsitz (insgesamt)

Usage:
    from ewr_e_model import EwrEMatrix

    df = EwrEMatrix.load_and_validate("EWR201812E_Matrix.csv")
"""

import re
import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series
from pandera.pandas import DataFrameModel, Field, dataframe_check

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------

class EwrEMatrix(DataFrameModel):
    """
    Validates the EWR_E data matrix from the Berlin resident-register statistics.

    Validations applied:
      - All required columns are present (enforced by pandera's strict mode)
      - Correct dtypes (integers for counts, strings for identifiers)
      - No null values in any column
      - ZEIT matches the yyyymm format (6-digit year-month string)
      - RAUMID is exactly 8 digits
      - BEZ is in the valid range for Berlin's 12 districts (01–12)
      - STADTRAUM is one of the two valid LOR city-space codes (1 or 2)
      - All population counts are non-negative integers
      - Sex split: E_E == E_EM + E_EW
      - Granular age bands sum to E_E (full population)
      - Aggregated age-class columns equal the sum of their constituent bands
      - RAUMID encodes BEZ, PGR, BZR, PLR consistently
    """

    # ------------------------------------------------------------------
    # Identifier / metadata columns
    # ------------------------------------------------------------------

    ZEIT: Series[str] = Field(
        nullable=False,
        description="Reporting period in yyyymm format, e.g. '201812'.",
    )
    RAUMID: Series[str] = Field(
        nullable=False,
        description="8-digit spatial identifier: BEZ(2) + PGR(2) + BZR(2) + PLR(2).",
    )
    BEZ: Series[int] = Field(
        ge=1, le=12,
        nullable=False,
        description="Berlin district code (Bezirk), 1–12.",
    )
    PGR: Series[int] = Field(
        ge=1,
        nullable=False,
        description="Prognoseraum code.",
    )
    BZR: Series[int] = Field(
        ge=1,
        nullable=False,
        description="Bezirksregion code.",
    )
    PLR: Series[int] = Field(
        ge=1,
        nullable=False,
        description="Planungsraum code.",
    )
    STADTRAUM: Series[int] = Field(
        isin=[1, 2],
        nullable=False,
        description="LOR city-space type: 1 = innere Stadt, 2 = äußere Stadt.",
    )

    # ------------------------------------------------------------------
    # Total / sex-split population
    # ------------------------------------------------------------------

    E_E: Series[int] = Field(ge=0, nullable=False, description="Total residents.")
    E_EM: Series[int] = Field(ge=0, nullable=False, description="Male residents.")
    E_EW: Series[int] = Field(ge=0, nullable=False, description="Female residents.")

    # ------------------------------------------------------------------
    # Granular age bands
    # ------------------------------------------------------------------

    E_E00_01: Series[int] = Field(ge=0, nullable=False)
    E_E01_02: Series[int] = Field(ge=0, nullable=False)
    E_E02_03: Series[int] = Field(ge=0, nullable=False)
    E_E03_05: Series[int] = Field(ge=0, nullable=False)
    E_E05_06: Series[int] = Field(ge=0, nullable=False)
    E_E06_07: Series[int] = Field(ge=0, nullable=False)
    E_E07_08: Series[int] = Field(ge=0, nullable=False)
    E_E08_10: Series[int] = Field(ge=0, nullable=False)
    E_E10_12: Series[int] = Field(ge=0, nullable=False)
    E_E12_14: Series[int] = Field(ge=0, nullable=False)
    E_E14_15: Series[int] = Field(ge=0, nullable=False)
    E_E15_18: Series[int] = Field(ge=0, nullable=False)
    E_E18_21: Series[int] = Field(ge=0, nullable=False)
    E_E21_25: Series[int] = Field(ge=0, nullable=False)
    E_E25_27: Series[int] = Field(ge=0, nullable=False)
    E_E27_30: Series[int] = Field(ge=0, nullable=False)
    E_E30_35: Series[int] = Field(ge=0, nullable=False)
    E_E35_40: Series[int] = Field(ge=0, nullable=False)
    E_E40_45: Series[int] = Field(ge=0, nullable=False)
    E_E45_50: Series[int] = Field(ge=0, nullable=False)
    E_E50_55: Series[int] = Field(ge=0, nullable=False)
    E_E55_60: Series[int] = Field(ge=0, nullable=False)
    E_E60_63: Series[int] = Field(ge=0, nullable=False)
    E_E63_65: Series[int] = Field(ge=0, nullable=False)
    E_E65_67: Series[int] = Field(ge=0, nullable=False)
    E_E67_70: Series[int] = Field(ge=0, nullable=False)
    E_E70_75: Series[int] = Field(ge=0, nullable=False)
    E_E75_80: Series[int] = Field(ge=0, nullable=False)
    E_E80_85: Series[int] = Field(ge=0, nullable=False)
    E_E85_90: Series[int] = Field(ge=0, nullable=False)
    E_E90_95: Series[int] = Field(ge=0, nullable=False)
    E_E95_110: Series[int] = Field(ge=0, nullable=False)

    # ------------------------------------------------------------------
    # Aggregated age classes  ("abgestimmte Altersklassen")
    # ------------------------------------------------------------------

    E_EU1: Series[int] = Field(ge=0, nullable=False, description="< 1 yr — Säuglinge.")
    E_E1U6: Series[int] = Field(ge=0, nullable=False, description="1–<6 yrs — Kindergartenalter.")
    E_E6U15: Series[int] = Field(ge=0, nullable=False, description="6–<15 yrs — Kinder/jüngere Jugendliche.")
    E_E15U18: Series[int] = Field(ge=0, nullable=False, description="15–<18 yrs — Jugendliche.")
    E_E18U25: Series[int] = Field(ge=0, nullable=False, description="18–<25 yrs — junge Erwachsene.")
    E_E25U55: Series[int] = Field(ge=0, nullable=False, description="25–<55 yrs — Erwachsene.")
    E_E55U65: Series[int] = Field(ge=0, nullable=False, description="55–<65 yrs — ältere Erwachsene.")
    E_E65U80: Series[int] = Field(ge=0, nullable=False, description="65–<80 yrs — Senioren.")
    E_E80U110: Series[int] = Field(ge=0, nullable=False, description="80+ yrs — Hochbetagte.")



    # ------------------------------------------------------------------
    # Cross-column / dataframe-level checks
    # ------------------------------------------------------------------

    @dataframe_check(name="ZEIT_format_yyyymm")
    def check_zeit_format(cls, df: pd.DataFrame) -> Series[bool]:
        """ZEIT must be a 6-digit string in yyyymm format (month 01–12)."""
        pattern = re.compile(r"^\d{4}(0[1-9]|1[0-2])$")
        return df["ZEIT"].astype(str).map(lambda v: bool(pattern.match(v)))

    @dataframe_check(name="RAUMID_is_8_digits")
    def check_raumid_format(cls, df: pd.DataFrame) -> Series[bool]:
        """RAUMID must be exactly 8 numeric digits (leading zeros preserved)."""
        return df["RAUMID"].astype(str).str.fullmatch(r"\d{8}")

    @dataframe_check(name="RAUMID_encodes_BEZ_PGR_BZR_PLR")
    def check_raumid_components(cls, df: pd.DataFrame) -> Series[bool]:
        """
        RAUMID is the concatenation of zero-padded BEZ(2)+PGR(2)+BZR(2)+PLR(2).
        This catches any mismatch between the composite key and its parts.
        """
        rid = df["RAUMID"].astype(str).str.zfill(8)
        expected = (
            df["BEZ"].astype(str).str.zfill(2)
            + df["PGR"].astype(str).str.zfill(2)
            + df["BZR"].astype(str).str.zfill(2)
            + df["PLR"].astype(str).str.zfill(2)
        )
        return rid == expected

    @dataframe_check(name="RAUMID_is_unique")
    def check_raumid_unique(cls, df: pd.DataFrame) -> bool:
        """Each planning area (Planungsraum) must appear exactly once per file."""
        return df["RAUMID"].is_unique

    @dataframe_check(name="sex_split_sums_to_total")
    def check_sex_split(cls, df: pd.DataFrame) -> Series[bool]:
        """E_EM + E_EW must equal E_E for every row."""
        return df["E_EM"] + df["E_EW"] == df["E_E"]

    @dataframe_check(name="granular_age_bands_sum_to_total")
    def check_age_bands_sum_to_total(cls, df: pd.DataFrame) -> Series[bool]:
        """All 32 fine-grained age bands must sum to E_E for every row."""
        fine_bands = [
            "E_E00_01", "E_E01_02", "E_E02_03", "E_E03_05", "E_E05_06",
            "E_E06_07", "E_E07_08", "E_E08_10", "E_E10_12", "E_E12_14",
            "E_E14_15", "E_E15_18", "E_E18_21", "E_E21_25", "E_E25_27",
            "E_E27_30", "E_E30_35", "E_E35_40", "E_E40_45", "E_E45_50",
            "E_E50_55", "E_E55_60", "E_E60_63", "E_E63_65", "E_E65_67",
            "E_E67_70", "E_E70_75", "E_E75_80", "E_E80_85", "E_E85_90",
            "E_E90_95", "E_E95_110",
        ]
        return df[fine_bands].sum(axis=1) == df["E_E"]

    # --- Aggregated class checks (each mirrors the PDF definition) -------

    @dataframe_check(name="agg_EU1_equals_E00_01")
    def check_agg_eu1(cls, df: pd.DataFrame) -> Series[bool]:
        """E_EU1 (Säuglinge) == E_E00_01."""
        return df["E_EU1"] == df["E_E00_01"]

    @dataframe_check(name="agg_E1U6_equals_01_to_06")
    def check_agg_e1u6(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E1U6 (Kindergartenalter) == sum of 1–<6 yr bands."""
        return df["E_E1U6"] == (
            df["E_E01_02"] + df["E_E02_03"] + df["E_E03_05"] + df["E_E05_06"]
        )

    @dataframe_check(name="agg_E6U15_equals_06_to_15")
    def check_agg_e6u15(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E6U15 (Kinder/jüngere Jugendliche) == sum of 6–<15 yr bands."""
        return df["E_E6U15"] == (
            df["E_E06_07"] + df["E_E07_08"] + df["E_E08_10"]
            + df["E_E10_12"] + df["E_E12_14"] + df["E_E14_15"]
        )

    @dataframe_check(name="agg_E15U18_equals_E15_18")
    def check_agg_e15u18(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E15U18 (Jugendliche) == E_E15_18."""
        return df["E_E15U18"] == df["E_E15_18"]

    @dataframe_check(name="agg_E18U25_equals_18_to_25")
    def check_agg_e18u25(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E18U25 (junge Erwachsene) == E_E18_21 + E_E21_25."""
        return df["E_E18U25"] == df["E_E18_21"] + df["E_E21_25"]

    @dataframe_check(name="agg_E25U55_equals_25_to_55")
    def check_agg_e25u55(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E25U55 (Erwachsene) == sum of 25–<55 yr bands."""
        return df["E_E25U55"] == (
            df["E_E25_27"] + df["E_E27_30"] + df["E_E30_35"]
            + df["E_E35_40"] + df["E_E40_45"] + df["E_E45_50"] + df["E_E50_55"]
        )

    @dataframe_check(name="agg_E55U65_equals_55_to_65")
    def check_agg_e55u65(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E55U65 (ältere Erwachsene) == E_E55_60 + E_E60_63 + E_E63_65."""
        return df["E_E55U65"] == df["E_E55_60"] + df["E_E60_63"] + df["E_E63_65"]

    @dataframe_check(name="agg_E65U80_equals_65_to_80")
    def check_agg_e65u80(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E65U80 (Senioren) == sum of 65–<80 yr bands."""
        return df["E_E65U80"] == (
            df["E_E65_67"] + df["E_E67_70"] + df["E_E70_75"] + df["E_E75_80"]
        )

    @dataframe_check(name="agg_E80U110_equals_80_to_110")
    def check_agg_e80u110(cls, df: pd.DataFrame) -> Series[bool]:
        """E_E80U110 (Hochbetagte) == sum of 80–110+ yr bands."""
        return df["E_E80U110"] == (
            df["E_E80_85"] + df["E_E85_90"] + df["E_E90_95"] + df["E_E95_110"]
        )

    @dataframe_check(name="agg_classes_sum_to_total")
    def check_agg_classes_sum_to_total(cls, df: pd.DataFrame) -> Series[bool]:
        """
        The 9 aggregated age classes together must also equal E_E.
        This is a higher-level redundancy check that catches any gap or overlap
        in the class definitions.
        """
        agg_cols = [
            "E_EU1", "E_E1U6", "E_E6U15", "E_E15U18",
            "E_E18U25", "E_E25U55", "E_E55U65", "E_E65U80", "E_E80U110",
        ]
        return df[agg_cols].sum(axis=1) == df["E_E"]
    
    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    class Config:
        # Fail if unexpected columns are present — keeps the model strict.
        strict = True
        # Report all failures at once instead of stopping at the first one.
        # lazy = True
        name = "EwrEMatrix"
        coerce = False  # Do not silently coerce types; the caller must supply correct dtypes.


# ---------------------------------------------------------------------------
# Convenience loader
# ---------------------------------------------------------------------------

def load_and_validate(path: str) -> "pa.typing.DataFrame[EwrEMatrix]":
    """
    Load an EWR_E CSV file and validate it against the model.

    The RAUMID column is read as a string to preserve leading zeros.
    ZEIT is also kept as a string so the yyyymm regex check can run.

    Args:
        path: Path to the semicolon-delimited CSV file.

    Returns:
        The validated DataFrame (pandera-typed).

    Raises:
        pandera.errors.SchemaErrors: if any validation rule fails (lazy mode).
    """
    import pandas as pd

    df = pd.read_csv(
        path,
        sep=";",
        dtype={
            "ZEIT": str,
            "RAUMID": str,
        },
    )
    return EwrEMatrix.validate(df, lazy=True)


# ---------------------------------------------------------------------------
# Quick self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    csv_path = sys.argv[1] if len(sys.argv) > 1 else "EWR201812E_Matrix.csv"
    print(f"Validating: {csv_path}")
    try:
        validated = load_and_validate(csv_path)
        print(f"✓ Validation passed — {len(validated)} rows, {len(validated.columns)} columns.")
    except Exception as exc:
        print(f"✗ Validation failed:\n{exc}")
        sys.exit(1)
