# PAM_spatiotemporal_sampling_effort
Scripts and data supporting the paper ["Impact of spatial and temporal sampling effort on bird indicators estimated from passive acoustic monitoring"]().

Authors: Corentin Bernard, Ben McEwen, Benjamin Cretois, Cristian Pérez-Granados, Eva Serrano-Davies, Lluìs Brotons, Dani Villero, W. Daniel Kissling and Ricard Marxer.


re-check SCCT calculation (low condidence annotations and data transformation)



This work is part of the [TABMON](https://tabmon-eu.nina.no/) project.


The data can be download on [ZENODO](https://zenodo.org/records/21103360). 


Please  [tabmon_detections.zip][https://zenodo.org/records/21103360/files/tabmon_detections.zip?download=1] and place it the "tabmon_data" folder.

+ site_info
+ index

### Getting Started

Create virtual environment and specify python version 3.13.2: `conda create --name revcor python=3.13.2`.\
Install dependencies: `pip install -r requirements.txt`

### Run reverse correlation on the WABAD dataset

Set parameters for reverse correlation in `config.yaml` : number of samples and number of iterations.\
Then, run :
```
python run_reverse_correlation.py
```

### Analyze reverse correlation results

Vizualize results on the Jupyter Notebook: 
```
analyze_reverse_correlation.ipynb
```

### Run evaluation of diverse sampling strategies on the WABAD dataset

Set parameters for reverse correlation in `config.yaml`: choice of sampling parameters (acoustic indices, birdNET confidence or uncertainty) and the number of iteration per condition.\
\
Then, run :
```
python run_sampling_evaluation.py
```

### Analyze sampling strategies evaluation

Vizualize results on the Jupyter Notebook: 
```
analyze_sampling_evaluation.ipynb
```