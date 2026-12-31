"""Holos V4 Section 4.3 hand cases. Inputs that come from unopened tables are stated in the test."""

import pytest

from ghgsim.modules.holos.manure_indirect_n2o import (
    adjusted_ef,
    ammonia_rate,
    ata_beef_barn,
    ata_dairy_liquid_storage,
    ata_dairy_solid_storage,
    ata_feedlot,
    ata_poultry_storage,
    faecal_n_rate,
    frac_urinary_n_beef,
    frac_urinary_n_dairy_lactating,
    frac_urinary_n_dairy_nonlactating,
    frac_volatilization_from_ammonia,
    indirect_n2o_leaching_rate,
    indirect_n2o_n,
    indirect_n2o_volatilization_rate,
    nitrate_leached,
    tan_excretion_rate,
    tan_flow_adjusted,
    tan_stock,
    tan_stock_after_removal,
    total_manure_n2o_n,
)


def test_urinary_fractions_match_page_175():
    # Hand case: lactating dairy CP 0.16. 3.296*0.16 + 0.0084 = 0.53576.
    assert frac_urinary_n_dairy_lactating(0.16) == pytest.approx(0.53576)
    # Non-lactating CP 0.16. -19.26*0.0256 + 6.62*0.16 + 0.022 = 0.588144.
    assert frac_urinary_n_dairy_nonlactating(0.16) == pytest.approx(0.588144)
    assert frac_urinary_n_beef(0.08) == pytest.approx(0.4)
    assert frac_urinary_n_beef(0.09) == pytest.approx(0.57)
    assert frac_urinary_n_beef(0.15) == pytest.approx(0.61)
    # Clamp: a CP that drives the lactating equation above 1.
    assert frac_urinary_n_dairy_lactating(0.40) == pytest.approx(1.0)


def test_tan_and_faecal_split():
    tan_rate = tan_excretion_rate(0.20, 0.50)
    assert tan_rate == pytest.approx(0.10)
    assert faecal_n_rate(0.20, tan_rate) == pytest.approx(0.10)


def test_temperature_adjustments_at_printed_reference_points():
    assert ata_feedlot(15.0) == pytest.approx(1.0)
    # Beef barn at outdoor 13 C uses indoor 15 C.
    assert ata_beef_barn(13.0) == pytest.approx(1.0)
    # Dairy solid and poultry storage equal 1 at 17 C.
    assert ata_dairy_solid_storage(17.0) == pytest.approx(1.0)
    assert ata_poultry_storage(17.0) == pytest.approx(1.0)
    # Dairy liquid equals 1 at 15 C.
    assert ata_dairy_liquid_storage(15.0) == pytest.approx(1.0)
    # Hand case: default EF 0.20, ATA 1, adjusted EF 0.20. NH3 rate = 0.10*0.20.
    assert adjusted_ef(0.20, 1.0) == pytest.approx(0.20)
    assert ammonia_rate(0.10, 0.20) == pytest.approx(0.02)
    # Clamp above 1.
    assert adjusted_ef(0.80, 2.0) == pytest.approx(1.0)


def test_storage_tan_adjustment_and_removal():
    # Hand case: TAN flow 10, f_imm 0, f_nit 0.25, faecal+bedding 8, f_min 0.10.
    # 10*(1-0)*(1-0.25) + 8*0.10 = 8.3.
    adjusted = tan_flow_adjusted(10.0, 5.0, 3.0, f_nitrified=0.25, f_mineralized=0.10)
    assert adjusted == pytest.approx(8.3)
    assert tan_stock(20.0, 8.3) == pytest.approx(28.3)
    # Removal: removed 500 kg, available 1 thousand kg, fraction 0.5, stock 100 -> 50.
    assert tan_stock_after_removal(100.0, 500.0, 1.0) == pytest.approx(50.0)
    coded = tan_stock_after_removal(
        100.0,
        500.0,
        1.0,
        fork_settings={"HOLOS.N2OIND.tan_removal": "holos_as_coded"},
    )
    assert coded == pytest.approx(100.0)


def test_indirect_n2o_hand_case():
    # Housing NH3 2, storage NH3 1, excreted N 8, bedding N 2. Frac = 3/10 = 0.3.
    frac = frac_volatilization_from_ammonia(2.0, 1.0, 8.0, 2.0)
    assert frac == pytest.approx(0.3)
    # Rates 0.20 and 0.05, EF input 0.01. (0.25)*0.3*0.01 = 0.00075.
    vol = indirect_n2o_volatilization_rate(0.20, 0.05, frac, 0.01)
    assert vol == pytest.approx(0.00075)
    # Leaching inputs Frac 0.1, EF 0.0075. 0.25*0.1*0.0075 = 0.0001875.
    leach = indirect_n2o_leaching_rate(0.20, 0.05, 0.1, 0.0075)
    assert leach == pytest.approx(0.0001875)
    assert indirect_n2o_n(vol, leach) == pytest.approx(0.0009375)
    # Nitrate uses group amounts. (8+2)*0.1*(1-0.0075) = 0.9925.
    assert nitrate_leached(8.0, 2.0, 0.1, 0.0075) == pytest.approx(0.9925)
    assert total_manure_n2o_n(0.02, 0.01) == pytest.approx(0.03)
