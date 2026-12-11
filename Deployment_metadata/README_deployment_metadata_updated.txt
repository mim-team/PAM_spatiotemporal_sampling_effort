README -- TABMON deployment metadata

OVERVIEW
========

This README documents the TABMON deployment metadata distributed in:

Deployment_metadata.ZIP

The archive contains:

- site_info_public.csv
- README_deployment_metadata.txt

The deployment metadata are one of the standardized data products comprising
the TABMON EBV-useable datasets. They provide the spatial, temporal,
technical, and environmental context for the acoustic sensor deployments and
link to the BirdNET prediction datasets through the deployment identifier.

The metadata collection and deployment protocol are described in:

Cretois, B. et al. (2026). TABMON: Design and deployment of a transnational
passive acoustic monitoring network for European birds. Methods in Ecology
and Evolution 17, 1867-1879.
https://doi.org/10.1111/2041-210x.70308

See especially the Supporting Information describing TABMON site metadata,
the deployment form, and site-selection information.


DATA FILE
=========

File: site_info_public.csv

The public-release file contains 141 deployment records from Spain, the
Netherlands, France, and Norway.

Each row represents a deployment, not necessarily a unique physical site or
device. A site or device can occur in more than one row when equipment was
replaced, redeployed, or a new deployment record was created. Consequently,
the number of rows is larger than the number of monitoring sites described
for the TABMON network.

The unique field `DeploymentID` should be used as the primary identifier for
linking deployment metadata to TABMON BirdNET prediction datasets.


PUBLIC-RELEASE MODIFICATIONS
============================

The public-release version was created from the internal TABMON deployment
metadata table. The following sensitive or site-specific fields were excluded
from the public-release file:

- Coordinates_uncertainty
- GPS_device
- Adresse e-mail
- Comments

In addition, `Latitude` and `Longitude` were rounded to three decimal places.
This provides an approximate spatial precision of about 100 m in latitude,
while avoiding publication of the original high-precision device coordinates.

The original high-precision coordinates and the excluded fields listed above
are retained in the internal TABMON project data but are not included in this
public-release file.


COLUMN DESCRIPTIONS
===================

Country
    Country in which the sensor was deployed.

DeploymentID
    Unique identifier for an individual sensor deployment. This is the
    principal field for linking the deployment metadata to BirdNET prediction
    datasets.

Cluster
    Name of the TABMON monitoring cluster. A cluster is a geographical unit
    containing multiple monitoring sites/devices within the same broader
    landscape, protected area, island, peninsula, or other monitoring region.

Site
    Name or label of the individual monitoring site at which the acoustic
    sensor was deployed.

deploymentBeginDate
    Date on which the deployment began.

deploymentBeginTime
    UTC time at which the deployment began.

deploymentEndDate
    Date on which the deployment ended. Empty for deployments without a
    recorded end date.

deploymentEndTime
    UTC time at which the deployment ended. Empty for deployments without a
    recorded end time.

Latitude
    Latitude of the acoustic sensor deployment in decimal degrees. For the
    public-release dataset, coordinates are rounded to three decimal places.

Longitude
    Longitude of the acoustic sensor deployment in decimal degrees. For the
    public-release dataset, coordinates are rounded to three decimal places.

DeviceID
    Identifier of the individual Bugg acoustic recording device. A device can
    occur in multiple deployment records if it was redeployed.

Microphone_height
    Height of the microphone above ground, in centimetres.

Microphone_direction
    Direction in which the microphone was oriented, generally represented by
    cardinal or intercardinal directions.

Habitat
    Broad habitat category assigned to the deployment site.


RELATION TO BIRDNET PREDICTION DATA
==================================

The deployment metadata provide the contextual information required to
interpret the TABMON BirdNET predictions.

`DeploymentID` in site_info_public.csv corresponds to the deployment
identifier used in the prediction datasets (represented there as
`deployment_id`). It enables individual BirdNET predictions to be associated
with the relevant monitoring cluster, site, sensor device, deployment period,
generalized geographic location, habitat, and other deployment information.

Users should account for deployment start/end dates and changes or replacement
of devices when combining prediction records through time.


DEPLOYMENT PROTOCOL
===================

TABMON uses autonomous Bugg acoustic sensors deployed across Norway, the
Netherlands, France, and Spain. According to Cretois et al. (2026), field
teams recorded standardized metadata for each deployment, including GPS
coordinates, deployment date/time, microphone height and direction, and site
information.

Sites are organized into monitoring clusters. The larger number of records in
site_info_public.csv relative to unique monitoring sites reflects
deployment-level records, including replacements and redeployments.


MISSING VALUES
==============

Empty values indicate that information was not recorded, was not applicable,
or that a field is not available for that deployment. In particular, some
deployment end dates and end times are empty for deployments without a
recorded end date.


ROLE WITHIN THE TABMON EBV WORKFLOW
===================================

The deployment metadata form part of the TABMON EBV-useable datasets together
with:

- standardized BirdNET prediction datasets;
- the TABMON taxonomic reference table; and
- accompanying documentation (e.g. README files).

The deployment table supplies the spatial, temporal, environmental, and
technical context needed to interpret the AI-derived acoustic observations.
Subsequent TABMON EBV-ready datasets additionally incorporate taxonomic
interoperability, expert validation, and calibration of BirdNET classifier
performance.


REFERENCE
=========

Cretois, B., Rosten, C.M., Wiel, J., Barile, C., McEwen, B., Bernard, C.,
Boom, M.P., Bota, G., Brotons, L., Serrano-Davies, E., Glotin, H., Kissling,
W.D., Marxer, R., Pérez-Granados, C., Stowell, D., Villero, D., van Zweden,
J.S., & Sethi, S. (2026). TABMON: Design and deployment of a transnational
passive acoustic monitoring network for European birds. Methods in Ecology
and Evolution 17, 1867-1879.
https://doi.org/10.1111/2041-210x.70308
