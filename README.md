# PAM_spatiotemporal_sampling_effort
Scripts and data supporting the paper ["Impact of spatial and temporal sampling effort on bird indicators estimated from passive acoustic monitoring"]().

Authors: Corentin Bernard, Ben McEwen, Benjamin Cretois, Cristian Pérez-Granados, Eva Serrano-Davies, Lluìs Brotons, Dani Villero, W. Daniel Kissling and Ricard Marxer.


re-check SCCT calculation (low condidence annotations and data transformation)



This work is part of the [TABMON](https://tabmon-eu.nina.no/) project.

The data can be download on [ZENODO](https://zenodo.org/records/21103360). 



### Getting Started

Create virtual environment and specify python version 3.13.2: `conda create --name revcor python=3.13.2`.\
Install dependencies: `pip install -r requirements.txt`

### Data pre-processing 

From the zenodo repository, download and unzip:
+ [Deployment_metadata.zip](https://zenodo.org/records/21103360/files/Deployment_metadata.ZIP?download=1)  in the main folder

+ [tabmon_detections.zip](https://zenodo.org/records/21103360/files/tabmon_detections.zip?download=1)  in the "tabmon_data" folder.

+ [files_index.parquet](https://zenodo.org/records/21103360/files/files_index.parquet?download=1)  in the "tabmon_data" folder.

To filter and preprocess the data, run :
```
python prepare_dataset_richness.py
```
and

```
python prepare_dataset_phenology.py
```

### Species richness analysis :

Visualize analysis and figures on the Jupyter Notebook: 

```
rihness_yearly.ipynb
```
