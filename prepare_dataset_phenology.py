#!/usr/bin/env python3
"""
Filter the tabmon prediction dataset from the Zenodo repository for the analaysis on species phenology.
Select the 10 common passerine species from the selected sites, detections with confidence >0.01 (See "Species-specific calibration")


Usage:
    python prepare_predictions.py

"""

import pandas as pd
import os
from utils import load_predictions_by_country
import yaml



def main() :

    with open('config.yaml', 'r') as file: # load yaml config
        CONFIG = yaml.safe_load(file)

    sites_dict = CONFIG["sites_dict"]
    site_list = [site for sublist in sites_dict.values() for site in sublist]

    date_limits = [CONFIG["date_start"], CONFIG["date_end"]]

    site_info = pd.read_csv(CONFIG['site_info_path']) 

    predictions_df = load_predictions_by_country(site_list, site_info, CONFIG["tabmon_database_path"], date_limits, species_list = CONFIG["species_list"],  confidence_threshold=0) 

    predictions_df = predictions_df.drop(columns=["filename", "month"])

    predictions_df.to_parquet(CONFIG["preprocessed_database_phenology_path"], index=False)


if __name__ == "__main__":
        main()