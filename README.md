# PAM_spatiotemporal_sampling_effort

Scripts and data supporting the paper **"Impact of spatial and temporal sampling effort on bird indicators estimated from passive acoustic monitoring"** ([preprint]()).

**Authors:** Corentin Bernard, Ben McEwen, Benjamin Cretois, Cristian Pérez-Granados, Eva Serrano-Davies, Lluís Brotons, Dani Villero, W. Daniel Kissling and Ricard Marxer.

This work is part of the [TABMON](https://tabmon-eu.nina.no/) project.


<img width="922" height="831" alt="abstract" src="https://github.com/user-attachments/assets/ad3fa47c-fcd4-457a-855f-908a3a6e7293" />


---

## Table of contents

1. [Overview](#overview)
2. [Repository structure](#repository-structure)
3. [Getting started](#getting-started)
4. [Data](#data)
5. [Data pre-processing](#data-pre-processing)
6. [Model calibration (SSCT)](#model-calibration-ssct)
7. [Phenology analysis](#phenology-analysis)
8. [Species richness analysis](#species-richness-analysis)
9. [Statistical analysis (R) and GLMMs](#statistical-analysis-r-and-glmm-s)
10. [Notes and known issues](#notes-and-known-issues)
11. [Citation](#citation)
12. [License](#license)

---

## Overview

This repository reproduces the analyses of the paper, which quantifies how **spatial** (number of recorders) and **temporal** (frequency and duration of the recordings) sampling effort affect two families of indicators estimated from bird passive acoustic monitoring (PAM) data:

- **Species phenology** — periods of detected presence and date of peak vocal activity for ten migratory passerine species
- **Species richness** — the number of species detected per site at yearly, monthly, weekly and daily resolution.


### Workflow

```
                    ┌───────────────────────────┐
   ZENODO data ───► │ prepare_dataset_*.py      │   filter + aggregate raw detections
                    └───────────────────────────┘
                                  ▼
                    ┌───────────────────────────┐
    validation ───► │ model_calibration_*.ipynb │   derive SSCT / universal thresholds
                    └───────────────────────────┘
                                  ▼
                 ┌────────────────┴────────────────────────┐
                 ▼                                         ▼
  ┌──────────────────────────────┐          ┌──────────────────────────────┐
  │ phenology_*.ipynb            │          │ richness_*.ipynb             │
  │ (daily / weekly / peak)      │          │ (yearly / monthly /          │
  │                              │          │  weekly / daily)             │
  └──────────────┴───────────────┘          └──────────────┴───────────────┘
                 └────────────────┬────────────────────────┘
                                  ▼ indicators + sampling-effort curves
                    ┌───────────────────────────┐
                    │ statistics/stats_*.R      │ GLMMs
                    └───────────────────────────┘
```

Run the scripts in the order of the sections below: each step consumes the outputs of the previous one.

---

## Repository structure

```
.
├── prepare_dataset_richness.py        # filter / aggregate detections for richness
├── prepare_dataset_phenology.py       # filter / aggregate detections for phenology
├── model_calibration_richness.ipynb   # universal calibration (multi-species annotations)
├── model_calibration_phenology.ipynb  # SSCT (site- and species-specific thresholds)
├── phenology_daily.ipynb              # daily phenology curves + figures
├── phenology_weekly.ipynb             # weekly phenology curves + figures
├── phenology_peak.ipynb               # peak-of-phenology metrics + figures
├── richness_yearly.ipynb              # yearly richness + figures
├── richness_monthly.ipynb             # monthly richness + figures
├── richness_weekly.ipynb              # weekly richness + figures
├── richness_daily.ipynb               # daily richness + figures
├── statistics/
│   ├── stats_richess_yearly.R         # sampling-effort analysis + GLMM (yearly richness)
│   └── stats_phenology_daily.R        # sampling-effort analysis + GLMM (daily phenology)
├── requirements.txt                   # Python dependencies
├── Deployment_metadata/               # recorder deployment metadata  (from ZENODO)
└── tabmon_data/                       # detections + file index       (from ZENODO)
```

---

## Getting started

You need **Conda** (or Miniforge/Mamba), **Python 3.13.2**  with the packages required by the statistical scripts.

```bash
# 1. clone the repository
git clone https://github.com/<org>/PAM_spatiotemporal_sampling_effort.git
cd PAM_spatiotemporal_sampling_effort

# 2. create the environment and install the dependencies
conda create --name myenv python=3.13.2
conda activate myenv
pip install -r requirements.txt

# 3. launch the notebooks
jupyter lab
```


---

## Data

All datasets are archived on ZENODO: **[zenodo.org/records/21103360](https://zenodo.org/records/21103360)**.

Download and unpack the three components into the locations given below:

| File | Destination | Contents |
|---|---|---|
| [`Deployment_metadata.ZIP`](https://zenodo.org/records/21103360/files/Deployment_metadata.ZIP?download=1) | repository root | recorder deployment metadata (sites, dates, coordinates) |
| [`tabmon_detections.zip`](https://zenodo.org/records/21103360/files/tabmon_detections.zip?download=1) | `tabmon_data/` | automatic predictions per audio file |
| [`files_index.parquet`](https://zenodo.org/records/21103360/files/files_index.parquet?download=1) | `tabmon_data/` | index of the analysed audio recordings |

```bash
wget -O Deployment_metadata.ZIP "https://zenodo.org/records/21103360/files/Deployment_metadata.ZIP?download=1"
unzip Deployment_metadata.ZIP

mkdir -p tabmon_data
wget -O tabmon_data/tabmon_detections.zip "https://zenodo.org/records/21103360/files/tabmon_detections.zip?download=1"
unzip tabmon_data/tabmon_detections.zip -d tabmon_data/
wget -O tabmon_data/files_index.parquet "https://zenodo.org/records/21103360/files/files_index.parquet?download=1"
```

---

## Data pre-processing

Filtering and reshaping of the raw detections into the analysis tables:

```bash
python prepare_dataset_richness.py    # detection tables aggregated for species richness
python prepare_dataset_phenology.py   # detection series for the 10 passerine species
```

---

## Model calibration (SSCT)

**SSCT = site- and species-specific confidence threshold** — the score cut-off above which a detection is considered reliable.

Site- and species-specific thresholds for the **phenology** analysis of the ten passerine species are computed from the annotated validation data with:

```
model_calibration_phenology.ipynb
```

The **universal calibration** used for **richness** estimation is computed from the multi-species annotated data with:

```
model_calibration_richness.ipynb
```

---

## Phenology analysis

Daily and weekly presence, and peak vocal activity metrics and figures, for the ten passerine species:

```
phenology_daily.ipynb
phenology_weekly.ipynb
phenology_peak.ipynb
```

---

## Species richness analysis

Species richness estimated at decreasing temporal resolution, with the corresponding figures:

```
richness_yearly.ipynb
richness_monthly.ipynb
richness_weekly.ipynb
richness_daily.ipynb
```

---

## Statistical analysis (R) and GLMMs

```bash
Rscript statistics/stats_richess_yearly.R      # yearly species richness
Rscript statistics/stats_phenology_daily.R     # daily phenology indicator
```

---


## Citation

If you use this code or the data, please cite:

> Bernard C., McEwen B., Cretois B., Pérez-Granados C., Serrano-Davies E., Brotons L., Villero D., Kissling W.D. & Marxer R. (2027). Impact of spatial and temporal sampling effort on bird indicators estimated from passive acoustic monitoring. *Journal*. doi:

## License

MIT for the code / CC-BY-4.0 for the data

## Contact

Corentin Bernard — `<corentin.bernard@lis-lab.fr>`
