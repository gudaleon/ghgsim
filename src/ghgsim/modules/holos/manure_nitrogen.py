"""
Manure nitrogen and direct manure N2O (Holos V4 Section 4.2).

Equations are the printed ones in Pogue et al. 2026, pages 165-173
(PDF commit 913bc8c). This is not a translation of the GPL sources.
File:line notes are traceability for the places the opened C# does not
follow that print.

Diet crude protein, dry-matter intake, gross energy, milk yield, body
weights, bedding rate, bedding nitrogen, bedding moisture, direct N2O
emission factors, Table 42 excretion rates, and the swine nitrogen
adjustment are inputs. They are not filled from tables that were not
opened. Printed constants that were read from the page images are used.

Direct N2O (Eq 4.2.2-1) multiplies the excretion rate. Bedding nitrogen
enters manure nitrogen (Eq 4.2.1-33) and does not enter that direct-N2O
equation.

Section 4.3 (indirect N2O) is outside this module.
"""

from __future__ import annotations

from typing import Any

from ghgsim.modules.holos.forks import resolve_option

FORK_SWINE_WEIGHT = "HOLOS.NEX.swine_prgain_weight"
FORK_PREWEANED_BEDDING = "HOLOS.NEX.preweaned_bedding"
FORK_DAIRY_CALF_BEDDING = "HOLOS.NEX.dairy_calf_bedding"

# Printed constants, Pogue et al. 2026 pp. 166-171.
GE_MJ_PER_KG_DM = 18.45
PREGNANCY_PROTEIN_KG = 5.0
DAYS_IN_YEAR = 365.0
MILK_PROTEIN_BEEF = 0.0338
MILK_PROTEIN_DAIRY = 0.035
EMPTY_BODY_WEIGHT_FRACTION = 0.891
EMPTY_BODY_GAIN_FRACTION = 0.956
PROTEIN_TO_N = 6.25
MILK_PROTEIN_TO_N = 6.38
CALF_SOLID_RETENTION = 0.20
CALF_MILK_RETENTION = 0.40
DAIRY_CALF_N_EXCRETION = 0.078
SHEEP_PROTEIN_RETAINED = 0.10
SWINE_N_RETAINED_PER_KG = 0.025
SWINE_SOW_DAYS = 350.0
SWINE_PIGLET_DIGESTIBILITY = 0.98
LAYER_PR_LW = 0.175
LAYER_WG = 0.0015
LAYER_PR_EGG = 0.12
LAYER_EGG_G = 48.50
BROILER_PR_GAIN = 0.175

def cattle_protein_intake(gross_energy_mj: float, crude_protein: float) -> float:
    """Eq 4.2.1-1. Crude protein is kg/kg."""
    return (float(gross_energy_mj) / GE_MJ_PER_KG_DM) * float(crude_protein)


def protein_retained_pregnancy() -> float:
    """Eq 4.2.1-2. Pregnant beef and dairy cows only."""
    return PREGNANCY_PROTEIN_KG / DAYS_IN_YEAR


def protein_retained_lactation(
    milk_kg: float,
    milk_protein: float,
    n_calves: float,
    n_cows: float,
    *,
    dairy_always_lactating: bool = False,
) -> float:
    """Eq 4.2.1-3. Dairy note: calves/cows is 1 while the cow is lactating."""
    if dairy_always_lactating:
        return float(milk_kg) * float(milk_protein)
    if abs(float(n_cows)) == 0.0:
        return 0.0
    return float(milk_kg) * float(milk_protein) * float(n_calves) / float(n_cows)


def empty_body_weight(weight_kg: float) -> float:
    """Eq 4.2.1-4."""
    return float(weight_kg) * EMPTY_BODY_WEIGHT_FRACTION


def empty_body_gain(average_daily_gain: float) -> float:
    """Eq 4.2.1-5."""
    return float(average_daily_gain) * EMPTY_BODY_GAIN_FRACTION


def retained_energy(empty_weight: float, empty_gain: float) -> float:
    """Eq 4.2.1-6.

    The print limits this equation to growing animals. A non-positive empty
    body gain makes the 1.097 power undefined for a negative base, so the
    result is 0 when the animal is not gaining.
    """
    if float(empty_gain) <= 0.0 or float(empty_weight) == 0.0:
        return 0.0
    return 0.0635 * (float(empty_weight) ** 0.75) * (float(empty_gain) ** 1.097)


def protein_retained_gain(average_daily_gain: float, retained: float) -> float:
    """Eq 4.2.1-7. Zero when average daily gain is not positive, because the
    printed ratio divides by ADG.
    """
    gain = float(average_daily_gain)
    if gain <= 0.0:
        return 0.0
    return gain * ((268.0 - (29.4 * (float(retained) / gain))) / 1000.0)


def cattle_nitrogen_excretion_rate(
    protein_intake: float,
    protein_pregnancy: float = 0.0,
    protein_lactation: float = 0.0,
    protein_gain: float = 0.0,
) -> float:
    """Eq 4.2.1-8. Not floored: the print does not floor a negative rate."""
    return (float(protein_intake) / PROTEIN_TO_N) - (
        float(protein_pregnancy) / PROTEIN_TO_N
        + float(protein_lactation) / MILK_PROTEIN_TO_N
        + float(protein_gain) / PROTEIN_TO_N
    )


def calf_protein_intake_solid(dry_matter_intake: float, crude_protein: float) -> float:
    """Eq 4.2.1-9."""
    return float(dry_matter_intake) * float(crude_protein)


def calf_protein_intake_milk(milk_kg: float, milk_protein: float) -> float:
    """Eq 4.2.1-10."""
    return float(milk_kg) * float(milk_protein)


def calf_protein_intake(
    protein_milk: float,
    protein_solid: float,
    *,
    milk_fed_only: bool,
) -> float:
    """Eq 4.2.1-11. Milk-fed calves use milk protein only."""
    if milk_fed_only:
        return float(protein_milk)
    return float(protein_milk) + float(protein_solid)


def calf_protein_retained_solid(protein_solid: float) -> float:
    """Eq 4.2.1-12."""
    return float(protein_solid) * CALF_SOLID_RETENTION


def calf_protein_retained_milk(protein_milk: float) -> float:
    """Eq 4.2.1-13."""
    return float(protein_milk) * CALF_MILK_RETENTION


def calf_protein_retained(protein_milk: float, protein_solid: float) -> float:
    """Eq 4.2.1-14."""
    return float(protein_milk) + float(protein_solid)


def calf_nitrogen_excretion_rate(protein_intake: float, protein_retained: float) -> float:
    """Eq 4.2.1-15. Beef calves. Dairy calves use the printed 0.078 default."""
    return float(protein_intake) / PROTEIN_TO_N - float(protein_retained) / PROTEIN_TO_N


def dairy_calf_nitrogen_excretion_rate() -> float:
    """Printed dairy-calf default, page 168. 0.078 kg N/head/day."""
    return DAIRY_CALF_N_EXCRETION


def sheep_protein_intake(gross_energy_mj: float, crude_protein: float) -> float:
    """Eq 4.2.1-16."""
    return cattle_protein_intake(gross_energy_mj, crude_protein)


def sheep_protein_retained() -> float:
    """Eq 4.2.1-17."""
    return SHEEP_PROTEIN_RETAINED


def sheep_nitrogen_excretion_rate(protein_intake: float, protein_retained: float) -> float:
    """Eq 4.2.1-18."""
    return float(protein_intake) * (1.0 - float(protein_retained)) / PROTEIN_TO_N


def swine_protein_intake(dry_matter_intake: float, crude_protein_percent: float) -> float:
    """Eq 4.2.1-19. Crude protein is the printed percent."""
    return float(dry_matter_intake) * float(crude_protein_percent) / 100.0


def swine_protein_retained_sow_gain(fertility: float, weight_change_kg: float) -> float:
    """Eq 4.2.1-21."""
    return (
        SWINE_N_RETAINED_PER_KG
        * PROTEIN_TO_N
        * float(fertility)
        * float(weight_change_kg)
        / SWINE_SOW_DAYS
    )


def swine_protein_retained_nursing_piglets(
    litter_size: float,
    fertility: float,
    weaning_weight_kg: float,
    birth_weight_kg: float,
) -> float:
    """Eq 4.2.1-22. Counted inside the breeding-sow total, not as its own group."""
    gain = (float(weaning_weight_kg) - float(birth_weight_kg)) / SWINE_PIGLET_DIGESTIBILITY
    return (
        SWINE_N_RETAINED_PER_KG
        * PROTEIN_TO_N
        * float(litter_size)
        * float(fertility)
        * gain
        / SWINE_SOW_DAYS
    )


def swine_protein_retained_breeding_sow(sow_gain: float, piglets: float) -> float:
    """Eq 4.2.1-20."""
    return float(sow_gain) + float(piglets)


def swine_table40_n_gain(weight_kg: float) -> float:
    """N required for gain from the Table 40 provider the print links to.

    Boundaries are the provider's: below 4 kg returns 0; 4 to 7 returns
    0.031; 7 to 20 returns 0.028; 20 to 40 returns 0.025; 40 to 80 returns
    0.024; 80 and above returns 0.021.
    """
    weight = float(weight_kg)
    if weight < 4.0:
        return 0.0
    if weight < 7.0:
        return 0.031
    if weight < 20.0:
        return 0.028
    if weight < 40.0:
        return 0.025
    if weight < 80.0:
        return 0.024
    return 0.021


def swine_protein_retained_growing(
    start_weight_kg: float,
    end_weight_kg: float,
    n_days: float,
    *,
    fork_settings: dict[str, str] | None = None,
) -> float:
    """Eq 4.2.1-23.

    The print says PR_gain is taken at the final body weight of the stage,
    and PR_gain = N_gain * 6.25. holos_as_coded looks the Table 40 value up
    at the median of the start and end weights
    (SwineResultsService.cs:208-215, commit 16c0fa7).
    """
    if float(n_days) == 0.0:
        raise ValueError("management-period days must be non-zero")
    option = resolve_option(FORK_SWINE_WEIGHT, fork_settings)
    if option == "holos_as_coded":
        lookup = (float(start_weight_kg) + float(end_weight_kg)) / 2.0
    else:
        lookup = float(end_weight_kg)
    pr_gain = swine_table40_n_gain(lookup) * PROTEIN_TO_N
    return (float(end_weight_kg) - float(start_weight_kg)) * pr_gain / float(n_days)


def swine_nitrogen_excretion_rate(
    protein_intake: float,
    protein_retained: float,
    nitrogen_adjustment: float = 1.0,
) -> float:
    """Eq 4.2.1-24.

    The print says the adjustment used for all diets is currently 1. The
    default argument is that printed 1. A caller may pass another factor.
    """
    return (
        float(protein_intake) / PROTEIN_TO_N - float(protein_retained) / PROTEIN_TO_N
    ) * float(nitrogen_adjustment)


def poultry_protein_intake(dry_matter_intake: float, crude_protein_percent: float) -> float:
    """Eq 4.2.1-25."""
    return float(dry_matter_intake) * float(crude_protein_percent) / 100.0


def layer_protein_retained(
    protein_live_weight: float = LAYER_PR_LW,
    weight_gain: float = LAYER_WG,
    protein_egg: float = LAYER_PR_EGG,
    egg_g: float = LAYER_EGG_G,
) -> float:
    """Eq 4.2.1-26. Defaults are the printed Table 41 values."""
    return float(protein_live_weight) * float(weight_gain) + (
        float(protein_egg) * float(egg_g) / 1000.0
    )


def broiler_protein_retained(
    start_weight_kg: float,
    end_weight_kg: float,
    production_days: float,
    protein_gain: float = BROILER_PR_GAIN,
) -> float:
    """Eq 4.2.1-27. Default PR_gain 0.175 is the printed 0.028 * 6.25."""
    if float(production_days) == 0.0:
        raise ValueError("production period must be non-zero")
    return (
        (float(end_weight_kg) - float(start_weight_kg))
        * float(protein_gain)
        / float(production_days)
    )


def poultry_nitrogen_excretion_rate(protein_intake: float, protein_retained: float) -> float:
    """Eq 4.2.1-28."""
    return float(protein_intake) / PROTEIN_TO_N - float(protein_retained) / PROTEIN_TO_N


def nitrogen_excreted(rate: float, n_animals: float) -> float:
    """Eq 4.2.1-29."""
    return float(rate) * float(n_animals)


def total_nitrogen_excreted(group_amounts: list[float]) -> float:
    """Eq 4.2.1-30."""
    return float(sum(group_amounts))


def bedding_nitrogen_rate(
    bedding_rate: float,
    bedding_n: float,
    moisture_percent: float,
) -> float:
    """Eq 4.2.1-31. Bedding rate, nitrogen, and moisture are inputs."""
    return (
        float(bedding_rate)
        * float(bedding_n)
        * (1.0 - float(moisture_percent) / 100.0)
    )


def bedding_nitrogen(
    bedding_rate: float,
    bedding_n: float,
    moisture_percent: float,
    n_animals: float,
    *,
    preweaned: bool = False,
    dairy_calf: bool = False,
    fork_settings: dict[str, str] | None = None,
) -> float:
    """Eq 4.2.1-32, with the two bedding departures.

    The print says the default bedding rate for pre-weaned animals is zero,
    and that a user non-zero rate is still counted. source_correct applies
    Eq 4.2.1-31 and Eq 4.2.1-32 to the supplied rate.

    holos_as_coded for beef calves, lambs, and swine piglets that are not
    weaned sets the amount to 0 (BeefCattleResultsService.cs:226,
    SheepResultsService.cs:273-274, SwineResultsService.cs:232-234).

    holos_as_coded for dairy calves stores the per-head rate as the group
    amount and does not multiply by the number of animals
    (DairyCattleResultsService.cs:201-204).
    """
    rate = bedding_nitrogen_rate(bedding_rate, bedding_n, moisture_percent)
    if dairy_calf:
        option = resolve_option(FORK_DAIRY_CALF_BEDDING, fork_settings)
        if option == "holos_as_coded":
            return rate
        return rate * float(n_animals)
    if preweaned:
        option = resolve_option(FORK_PREWEANED_BEDDING, fork_settings)
        if option == "holos_as_coded":
            return 0.0
    return rate * float(n_animals)


def manure_nitrogen(nitrogen_excreted_kg: float, bedding_n_kg: float) -> float:
    """Eq 4.2.1-33."""
    return float(nitrogen_excreted_kg) + float(bedding_n_kg)


def total_manure_nitrogen(group_amounts: list[float]) -> float:
    """Eq 4.2.1-34."""
    return float(sum(group_amounts))


def direct_n2o_n_rate(nitrogen_excretion_rate: float, ef_direct: float) -> float:
    """Eq 4.2.2-1. Uses excretion rate, not manure nitrogen. EF is an input."""
    return float(nitrogen_excretion_rate) * float(ef_direct)


def direct_n2o_n(rate: float, n_animals: float) -> float:
    """Eq 4.2.2-2."""
    return float(rate) * float(n_animals)


def cattle_day(
    *,
    gross_energy_mj: float,
    crude_protein: float,
    pregnant: bool = False,
    lactating: bool = False,
    milk_kg: float = 0.0,
    milk_protein: float = MILK_PROTEIN_BEEF,
    n_calves: float = 0.0,
    n_cows: float = 1.0,
    dairy_always_lactating: bool = False,
    growing: bool = False,
    weight_kg: float = 0.0,
    average_daily_gain: float = 0.0,
    n_animals: float = 1.0,
    ef_direct: float,
    bedding_rate: float = 0.0,
    bedding_n: float = 0.0,
    moisture_percent: float = 0.0,
) -> dict[str, Any]:
    """One adult cattle day through Eq 4.2.1-8, 4.2.1-29, 4.2.1-33, 4.2.2-2."""
    intake = cattle_protein_intake(gross_energy_mj, crude_protein)
    pregnancy = protein_retained_pregnancy() if pregnant else 0.0
    lactation = (
        protein_retained_lactation(
            milk_kg,
            milk_protein,
            n_calves,
            n_cows,
            dairy_always_lactating=dairy_always_lactating,
        )
        if lactating
        else 0.0
    )
    gain = 0.0
    if growing:
        gain = protein_retained_gain(
            average_daily_gain,
            retained_energy(empty_body_weight(weight_kg), empty_body_gain(average_daily_gain)),
        )
    rate = cattle_nitrogen_excretion_rate(intake, pregnancy, lactation, gain)
    excreted = nitrogen_excreted(rate, n_animals)
    bedding = bedding_nitrogen(
        bedding_rate, bedding_n, moisture_percent, n_animals
    )
    n2o_rate = direct_n2o_n_rate(rate, ef_direct)
    return {
        "protein_intake": intake,
        "protein_pregnancy": pregnancy,
        "protein_lactation": lactation,
        "protein_gain": gain,
        "nitrogen_excretion_rate": rate,
        "nitrogen_excreted": excreted,
        "bedding_nitrogen": bedding,
        "manure_nitrogen": manure_nitrogen(excreted, bedding),
        "direct_n2o_n": direct_n2o_n(n2o_rate, n_animals),
    }
