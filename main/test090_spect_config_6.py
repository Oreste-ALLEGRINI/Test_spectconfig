#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from test090_helpers import *
import opengate.contrib.spect.spect_config as scg
from opengate import g4_units
import json
import opengate.contrib.spect.pytomography_helpers as pt
import SimpleITK

if __name__ == "__main__":
    paths = utility.get_default_test_paths(
        __file__, None, output_folder="test090_spect_config_6"
    )

    data_path = paths.data

    # units
    deg = g4_units.deg
    Bq = g4_units.Bq
    cm = g4_units.cm
    mm = g4_units.mm
    sec = g4_units.s
    keV = g4_units.keV
    
    # simulation mode
    freeflight_mode = False

    sc = SPECTConfig()
    sc.simu_name = "test090"
    sc.output_folder = paths.output
    sc.number_of_threads = 30
    # detectors
    sc.detector_config.model = "nm670"
    sc.detector_config.collimator = "lehr"
    sc.detector_config.number_of_heads = 2
    sc.detector_config.digitizer_channels = nm670.get_default_energy_windows("tc99m")
    # phantom
    sc.phantom_config.image = data_path / "NEMA_jaszczak_geom.mhd"
    sc.phantom_config.labels = data_path / "NEMA_jaszczak_geom_labels.json"
    sc.phantom_config.material_db = data_path / "NEMA_jaszczak_geom.db"
    # source
    sc.source_config.image = data_path / "NEMA_jaszczak_source.mhd"
    sc.source_config.radionuclide = "tc99m"
    sc.source_config.total_activity = 2e7 * Bq
    # acquisition
    sc.acquisition_config.radius = 300 * mm
    sc.acquisition_config.duration = 10 * sec
    sc.acquisition_config.number_of_angles = 120
    # ff
    sc.free_flight_config.primary_activity = 2e6 * Bq
    sc.free_flight_config.scatter_activity = 3e6 * Bq
    sc.free_flight_config.max_rejection = 10000
    sc.free_flight_config.angle_tolerance = 15 * deg
    sc.free_flight_config.forced_direction_flag = True
    
    sc.free_flight_config.max_compton = 5
    sc.free_flight_config.compton_splitting_factor = 300
    sc.free_flight_config.rayleigh_splitting_factor = 300
    
    sc.free_flight_config.primary_unbiased_volumes = "detector"
    sc.free_flight_config.scatter_unbiased_volumes = "detector"
    sc.free_flight_config.scatter_kill_interacting_in_volumes = "detector"

    # create the simulation
    print(sc)
    sim = gate.Simulation()
    if freeflight_mode is False:
        sc.setup_simulation(sim, visu=False)
    else:
        sc.setup_simulation_ff_primary(sim, visu=False)
        sim.run(start_new_process=True)
        
        # run 2: scatter
        sim = gate.Simulation()
        sc.setup_simulation_ff_scatter(sim, visu=False)
        sim.run(start_new_process=True)

        # combine and compute relative uncertainty
        n_prim = sc.free_flight_config.primary_activity / Bq
        n_scatter = sc.free_flight_config.scatter_activity / Bq
        n_ref = 1e9
        scg.spect_freeflight_merge_all_heads(paths.output, n_prim, n_scatter, n_ref, nb_of_heads=2)
    
    # write in a JSON file
    sc.to_json(paths.output / "spect_config.json")
    
    # run it
    #sim.random_seed = "auto"
    sim.run()


