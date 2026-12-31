"""Indirect manure N2O (Holos V4 Section 4.3).

Equations are the printed ones in Pogue et al. 2026, pages 173-188
(PDF commit 913bc8c). Coefficients were read from page images. This is not a
translation of the GPL sources. File:line notes record where the opened C#
at commit 16c0fa7146b3 departs from that print.

Housing and storage emission factors (Tables 43 and 44), climate
volatilization and leaching factors (Table 36), dairy barn temperature
(Table 63), crude protein, excretion, bedding, temperature, and animal
counts are inputs. Those tables were not opened as value tables.

Default path follows the print. The named fork is the daily TAN stock,
which the opened C# accumulates without the printed removal.
"""

from __future__ import annotations

from ghgsim.modules.holos.forks import resolve_option

FORK_TAN_REMOVAL = "HOLOS.N2OIND.tan_removal"

# Printed temperature base. Page 176 writes 1.041, the printed form of Q10 = 1.5.
ATA_BASE = 1.041
ATA_REFERENCE_C = 15.0
BEEF_BARN_DELTA_C = 2.0
SOLID_STORAGE_DELTA_C = 2.0

# Boxed poultry defaults, page 181. The footnote arithmetic for broilers is
# 0.18/273 = 0.00066; the boxed default used here is 0.0007, which is also
# the value in DefaultDailyTanExcretionRatesForPoultry.cs.
POULTRY_TAN_RATE = {"broilers": 0.0007, "layers": 0.0011, "turkeys": 0.0026}
POULTRY_EF_HOUSING = {"broilers": 0.26, "layers": 0.25, "turkeys": 0.25}
POULTRY_EF_STORAGE = {"broilers": 0.087, "layers": 0.087, "turkeys": 0.087}

# Page 178 printed defaults.
F_IMMOBILIZED_DEFAULT = 0.0
F_MINERALIZED_COMPOST = 0.46
F_MINERALIZED_STOCKPILE = 0.28
F_MINERALIZED_LIQUID_DAIRY = 0.10


def _clamp01(value: float) -> float:
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return value


def frac_urinary_n_beef(crude_protein: float) -> float:
    """Beef cattle FracurinaryN, page 175 box. Sheep use the same box (Eq 4.3.4-1)."""
    cp = float(crude_protein)
    if cp < 0.09:
        return 0.4
    if cp < 0.15:
        return 0.57
    return 0.61


def frac_urinary_n_dairy_lactating(crude_protein: float) -> float:
    """Eq 4.3.1-1, page 175. Clamped to [0, 1]."""
    return _clamp01(3.296 * float(crude_protein) + 0.0084)


def frac_urinary_n_dairy_nonlactating(crude_protein: float) -> float:
    """Eq 4.3.1-2, page 175. Clamped to [0, 1]."""
    cp = float(crude_protein)
    return _clamp01(-19.26 * cp * cp + 6.62 * cp + 0.022)


def tan_excretion_rate(nitrogen_excretion_rate: float, frac_urinary_n: float) -> float:
    """Eq 4.3.1-3 and Eq 4.3.4-1."""
    return float(nitrogen_excretion_rate) * float(frac_urinary_n)


def tan_excretion(tan_rate: float, n_animals: float) -> float:
    """Eq 4.3.1-4, Eq 4.3.3-1, Eq 4.3.4-2."""
    return float(tan_rate) * float(n_animals)


def faecal_n_rate(nitrogen_excretion_rate: float, tan_rate: float) -> float:
    """Eq 4.3.1-5, Eq 4.3.3-2, Eq 4.3.4-3."""
    return float(nitrogen_excretion_rate) - float(tan_rate)


def faecal_n(faecal_rate: float, n_animals: float) -> float:
    """Eq 4.3.1-6, Eq 4.3.3-3, Eq 4.3.4-4."""
    return float(faecal_rate) * float(n_animals)


def organic_n(faecal_n_kg: float, bedding_n_kg: float) -> float:
    """Eq 4.3.1-7, Eq 4.3.3-4, Eq 4.3.4-5."""
    return float(faecal_n_kg) + float(bedding_n_kg)


def ata_feedlot(temperature_c: float) -> float:
    """Eq 4.3.1-8. Print: 1.041^T / 1.041^15."""
    return (ATA_BASE ** float(temperature_c)) / (ATA_BASE ** ATA_REFERENCE_C)


def ata_beef_barn(outdoor_temperature_c: float) -> float:
    """Eq 4.3.1-12. Beef barn indoor temperature is outdoor + 2 C."""
    indoor = float(outdoor_temperature_c) + BEEF_BARN_DELTA_C
    return (ATA_BASE ** indoor) / (ATA_BASE ** ATA_REFERENCE_C)


def ata_beef_solid_storage(outdoor_temperature_c: float) -> float:
    """Eq 4.3.2-3. Same +2 C form as the beef barn."""
    return ata_beef_barn(outdoor_temperature_c)


def ata_dairy_solid_storage(temperature_c: float) -> float:
    """Eq 4.3.2-4. 1 - 0.058 x (17 - T)."""
    return 1.0 - 0.058 * (17.0 - float(temperature_c))


def ata_dairy_liquid_storage(temperature_c: float) -> float:
    """Eq 4.3.2-5. 1 - 0.058 x (15 - T)."""
    return 1.0 - 0.058 * (15.0 - float(temperature_c))


def ata_poultry_storage(temperature_c: float) -> float:
    """Eq 4.3.3-8, page 183. 1 - 0.058 x (17 - T)."""
    return 1.0 - 0.058 * (17.0 - float(temperature_c))


def adjusted_ef(default_ef: float, ata: float) -> float:
    """Eq 4.3.1-9, 4.3.1-13, 4.3.2-6, 4.3.3-9. Clamped to [0, 1]."""
    return _clamp01(float(default_ef) * float(ata))


def ammonia_rate(tan_rate: float, emission_factor: float) -> float:
    """Eq 4.3.1-10, 4.3.1-14, 4.3.3-5."""
    return float(tan_rate) * float(emission_factor)


def ammonia_amount(rate: float, n_animals: float) -> float:
    """Eq 4.3.1-11, 4.3.1-15, 4.3.3-6."""
    return float(rate) * float(n_animals)


def tan_flow_storage(tan_excreted: float, ammonia_housing: float) -> float:
    """Eq 4.3.2-1 and Eq 4.3.3-7."""
    return float(tan_excreted) - float(ammonia_housing)


def tan_flow_adjusted(
    tan_flow: float,
    faecal_n_kg: float,
    bedding_n_kg: float,
    *,
    f_immobilized: float = F_IMMOBILIZED_DEFAULT,
    f_nitrified: float,
    f_mineralized: float,
) -> float:
    """Eq 4.3.2-2. f_nitrified and f_mineralized are Table 44 inputs."""
    retained = float(tan_flow) * (1.0 - float(f_immobilized)) * (1.0 - float(f_nitrified))
    mineralized = (float(faecal_n_kg) + float(bedding_n_kg)) * float(f_mineralized)
    return retained + mineralized


def ammonia_storage(tan_flow_for_storage: float, adjusted_storage_ef: float) -> float:
    """Eq 4.3.2-7 and Eq 4.3.3-10."""
    return float(tan_flow_for_storage) * float(adjusted_storage_ef)


def tan_after_storage_loss(tan_flow_for_storage: float, ammonia_storage_kg: float) -> float:
    """Eq 4.3.2-8 and Eq 4.3.3-11."""
    return float(tan_flow_for_storage) - float(ammonia_storage_kg)


def tan_stock(previous_stock: float, flow_today: float) -> float:
    """Eq 4.3.2-9 and Eq 4.3.3-12."""
    return float(previous_stock) + float(flow_today)


def tan_stock_after_removal(
    stock_before: float,
    volume_removed: float,
    volume_available: float,
    *,
    fork_settings: dict | None = None,
) -> float:
    """Eq 4.3.2-11 and Eq 4.3.3-14.

    Print multiplies the volume ratio by 1000 because available volume is in
    thousands of kg or litres and removed volume is in kg. The opened daily
    TAN accumulation (BeefAndDairyResultsServiceBase.cs:138-140 and
    PoultryResultsService.cs:249-251) adds the day's flow and does not apply
    this removal. holos_as_coded returns the stock unchanged.
    """
    choice = resolve_option(FORK_TAN_REMOVAL, fork_settings)
    if choice == "holos_as_coded":
        return float(stock_before)
    if float(volume_available) == 0.0:
        return float(stock_before)
    fraction = float(volume_removed) / (float(volume_available) * 1000.0)
    return float(stock_before) * (1.0 - fraction)


def other_livestock_ammonia_rate(
    nitrogen_excretion_rate: float,
    bedding_n_rate: float,
    frac_volatilization: float,
) -> float:
    """Eq 4.3.4-6. Fracvolatilization is a Table 36 input."""
    return (float(nitrogen_excretion_rate) + float(bedding_n_rate)) * float(frac_volatilization)


def frac_volatilization_from_ammonia(
    ammonia_housing: float,
    ammonia_storage: float,
    nitrogen_excreted: float,
    bedding_n: float,
) -> float:
    """Eq 4.3.5-1. Zero denominator returns 0, matching the opened C# guard."""
    denominator = float(nitrogen_excreted) + float(bedding_n)
    if denominator == 0.0:
        return 0.0
    return (float(ammonia_housing) + float(ammonia_storage)) / denominator


def indirect_n2o_volatilization_rate(
    nitrogen_excretion_rate: float,
    bedding_n_rate: float,
    frac_volatilization: float,
    ef_volatilization: float,
) -> float:
    """Eq 4.3.5-2. EF is a Table 36 input."""
    return (
        (float(nitrogen_excretion_rate) + float(bedding_n_rate))
        * float(frac_volatilization)
        * float(ef_volatilization)
    )


def indirect_n2o_leaching_rate(
    nitrogen_excretion_rate: float,
    bedding_n_rate: float,
    frac_leach: float,
    ef_leach: float,
) -> float:
    """Eq 4.3.6-1."""
    return (
        (float(nitrogen_excretion_rate) + float(bedding_n_rate))
        * float(frac_leach)
        * float(ef_leach)
    )


def nitrate_leached(
    nitrogen_excreted: float,
    bedding_n: float,
    frac_leach: float,
    ef_leach: float,
) -> float:
    """Eq 4.3.6-3. Print uses group amounts, not rates."""
    return (float(nitrogen_excreted) + float(bedding_n)) * float(frac_leach) * (1.0 - float(ef_leach))


def ammonia_adjusted_for_indirect_n2o(ammonia_n: float, indirect_n2o_n: float) -> float:
    """Eq 4.3.5-6, 4.3.5-9, and 4.3.5-10."""
    return float(ammonia_n) - float(indirect_n2o_n)


def indirect_n2o_n(volatilization_n2o_n: float, leaching_n2o_n: float) -> float:
    """Eq 4.3.7-1."""
    return float(volatilization_n2o_n) + float(leaching_n2o_n)


def total_manure_n2o_n(direct_n2o_n: float, indirect_n2o_n_kg: float) -> float:
    """Eq 4.3.8-1. The page labels the result kg N2O; the symbols are N2O-N. No 44/28 conversion is printed."""
    return float(direct_n2o_n) + float(indirect_n2o_n_kg)
