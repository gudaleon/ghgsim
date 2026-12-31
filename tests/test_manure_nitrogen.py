"""Holos V4 Section 4.2 manure nitrogen (Pogue et al. 2026 Eq 4.2.1-1..34, 4.2.2-1..2)."""

import pytest

from ghgsim.modules.holos.manure_nitrogen import (
    bedding_nitrogen,
    broiler_protein_retained,
    calf_nitrogen_excretion_rate,
    calf_protein_intake,
    calf_protein_intake_milk,
    calf_protein_intake_solid,
    calf_protein_retained,
    calf_protein_retained_milk,
    calf_protein_retained_solid,
    cattle_day,
    cattle_nitrogen_excretion_rate,
    cattle_protein_intake,
    dairy_calf_nitrogen_excretion_rate,
    direct_n2o_n,
    direct_n2o_n_rate,
    empty_body_gain,
    empty_body_weight,
    layer_protein_retained,
    manure_nitrogen,
    nitrogen_excreted,
    poultry_nitrogen_excretion_rate,
    poultry_protein_intake,
    protein_retained_gain,
    protein_retained_lactation,
    protein_retained_pregnancy,
    retained_energy,
    sheep_nitrogen_excretion_rate,
    sheep_protein_intake,
    sheep_protein_retained,
    swine_nitrogen_excretion_rate,
    swine_protein_intake,
    swine_protein_retained_breeding_sow,
    swine_protein_retained_growing,
    swine_protein_retained_nursing_piglets,
    swine_protein_retained_sow_gain,
    swine_table40_n_gain,
    total_manure_nitrogen,
    total_nitrogen_excreted,
)


def test_cattle_protein_intake_and_pregnancy():
    assert cattle_protein_intake(184.5, 0.16) == pytest.approx(1.6)
    assert protein_retained_pregnancy() == pytest.approx(5.0 / 365.0)


def test_lactation_uses_calf_ratio_except_dairy():
    beef = protein_retained_lactation(10.0, 0.0338, 8.0, 10.0)
    assert beef == pytest.approx(10.0 * 0.0338 * 8.0 / 10.0)
    dairy = protein_retained_lactation(
        10.0, 0.035, 0.0, 10.0, dairy_always_lactating=True
    )
    assert dairy == pytest.approx(0.35)
    assert protein_retained_lactation(10.0, 0.0338, 8.0, 0.0) == 0.0


def test_growing_cattle_hand_case():
    ebw = empty_body_weight(400.0)
    ebg = empty_body_gain(1.0)
    assert ebw == pytest.approx(356.4)
    assert ebg == pytest.approx(0.956)
    energy = retained_energy(ebw, ebg)
    expected_energy = 0.0635 * (356.4 ** 0.75) * (0.956 ** 1.097)
    assert energy == pytest.approx(expected_energy)
    gain = protein_retained_gain(1.0, energy)
    expected_gain = 1.0 * ((268.0 - (29.4 * expected_energy / 1.0)) / 1000.0)
    assert gain == pytest.approx(expected_gain)
    assert retained_energy(ebw, 0.0) == 0.0
    assert protein_retained_gain(0.0, energy) == 0.0


def test_cattle_excretion_does_not_floor_a_negative_rate():
    rate = cattle_nitrogen_excretion_rate(0.1, 0.2, 0.0, 0.0)
    assert rate == pytest.approx(0.1 / 6.25 - 0.2 / 6.25)
    assert rate < 0.0


def test_beef_calf_and_dairy_calf_rates():
    solid = calf_protein_intake_solid(2.0, 0.18)
    milk = calf_protein_intake_milk(4.0, 0.0338)
    intake = calf_protein_intake(milk, solid, milk_fed_only=False)
    retained = calf_protein_retained(
        calf_protein_retained_milk(milk),
        calf_protein_retained_solid(solid),
    )
    assert intake == pytest.approx(solid + milk)
    assert calf_protein_intake(milk, solid, milk_fed_only=True) == pytest.approx(milk)
    assert calf_nitrogen_excretion_rate(intake, retained) == pytest.approx(
        intake / 6.25 - retained / 6.25
    )
    assert dairy_calf_nitrogen_excretion_rate() == pytest.approx(0.078)


def test_sheep_hand_case():
    intake = sheep_protein_intake(18.45, 0.12)
    assert intake == pytest.approx(0.12)
    assert sheep_protein_retained() == pytest.approx(0.10)
    assert sheep_nitrogen_excretion_rate(intake, 0.10) == pytest.approx(0.01728)


def test_swine_sow_and_growing_hand_cases():
    assert swine_protein_intake(2.0, 16.0) == pytest.approx(0.32)
    sow = swine_protein_retained_sow_gain(2.2, 20.0)
    assert sow == pytest.approx(0.025 * 6.25 * 2.2 * 20.0 / 350.0)
    piglets = swine_protein_retained_nursing_piglets(12.0, 2.2, 7.0, 1.4)
    assert piglets == pytest.approx(
        0.025 * 6.25 * 12.0 * 2.2 * ((7.0 - 1.4) / 0.98) / 350.0
    )
    assert swine_protein_retained_breeding_sow(sow, piglets) == pytest.approx(sow + piglets)
    # Final weight 40 kg is the printed lookup. Median of 20 and 40 is 30 kg.
    assert swine_table40_n_gain(40.0) == pytest.approx(0.024)
    assert swine_table40_n_gain(30.0) == pytest.approx(0.025)
    printed = swine_protein_retained_growing(20.0, 40.0, 20.0)
    coded = swine_protein_retained_growing(
        20.0, 40.0, 20.0, fork_settings={"HOLOS.NEX.swine_prgain_weight": "holos_as_coded"}
    )
    assert printed == pytest.approx((40.0 - 20.0) * (0.024 * 6.25) / 20.0)
    assert coded == pytest.approx((40.0 - 20.0) * (0.025 * 6.25) / 20.0)
    assert swine_nitrogen_excretion_rate(0.32, 0.15) == pytest.approx(
        (0.32 / 6.25 - 0.15 / 6.25) * 1.0
    )


def test_poultry_printed_layer_defaults_and_broiler():
    assert poultry_protein_intake(0.11, 17.0) == pytest.approx(0.11 * 17.0 / 100.0)
    retained = layer_protein_retained()
    assert retained == pytest.approx(0.175 * 0.0015 + 0.12 * 48.50 / 1000.0)
    broiler = broiler_protein_retained(1.0, 2.0, 10.0)
    assert broiler == pytest.approx((2.0 - 1.0) * 0.175 / 10.0)
    assert poultry_nitrogen_excretion_rate(0.02, retained) == pytest.approx(
        0.02 / 6.25 - retained / 6.25
    )


def test_bedding_forks_and_manure_sum():
    rate_n = 2.0 * 0.01 * (1.0 - 20.0 / 100.0)
    assert rate_n == pytest.approx(0.016)
    adult = bedding_nitrogen(2.0, 0.01, 20.0, 10.0)
    assert adult == pytest.approx(0.16)
    printed_young = bedding_nitrogen(2.0, 0.01, 20.0, 10.0, preweaned=True)
    coded_young = bedding_nitrogen(
        2.0,
        0.01,
        20.0,
        10.0,
        preweaned=True,
        fork_settings={"HOLOS.NEX.preweaned_bedding": "holos_as_coded"},
    )
    assert printed_young == pytest.approx(0.16)
    assert coded_young == 0.0
    printed_calf = bedding_nitrogen(2.0, 0.01, 20.0, 10.0, dairy_calf=True)
    coded_calf = bedding_nitrogen(
        2.0,
        0.01,
        20.0,
        10.0,
        dairy_calf=True,
        fork_settings={"HOLOS.NEX.dairy_calf_bedding": "holos_as_coded"},
    )
    assert printed_calf == pytest.approx(0.16)
    assert coded_calf == pytest.approx(0.016)
    excreted = nitrogen_excreted(0.2, 10.0)
    assert excreted == pytest.approx(2.0)
    assert total_nitrogen_excreted([2.0, 1.0]) == pytest.approx(3.0)
    manure = manure_nitrogen(excreted, adult)
    assert manure == pytest.approx(2.16)
    assert total_manure_nitrogen([manure, 1.0]) == pytest.approx(3.16)


def test_direct_n2o_uses_excretion_not_bedding():
    rate = direct_n2o_n_rate(0.2, 0.01)
    assert rate == pytest.approx(0.002)
    assert direct_n2o_n(rate, 10.0) == pytest.approx(0.02)
    day = cattle_day(
        gross_energy_mj=184.5,
        crude_protein=0.16,
        pregnant=True,
        lactating=True,
        milk_kg=10.0,
        milk_protein=0.0338,
        n_calves=8.0,
        n_cows=10.0,
        growing=True,
        weight_kg=400.0,
        average_daily_gain=1.0,
        n_animals=10.0,
        ef_direct=0.01,
        bedding_rate=2.0,
        bedding_n=0.01,
        moisture_percent=20.0,
    )
    assert day["protein_intake"] == pytest.approx(1.6)
    assert day["direct_n2o_n"] == pytest.approx(day["nitrogen_excretion_rate"] * 0.01 * 10.0)
    assert day["manure_nitrogen"] == pytest.approx(
        day["nitrogen_excreted"] + day["bedding_nitrogen"]
    )
    assert day["bedding_nitrogen"] == pytest.approx(0.16)
