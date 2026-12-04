from datetime import datetime, timedelta
import pandas as pd
import os
import numpy as np
import pickle


def parse_date(date_str):
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%MZ"
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Date format not supported: {date_str}")


def get_file_date(bugg_file_name):
    date = bugg_file_name.replace('.mp3', '')
    date = date.replace('_', ':')
    date = parse_date(date)
    return date.date()

def get_file_hour(bugg_file_name):
    date = bugg_file_name.replace('.mp3', '')
    date = date.replace('_', ':')
    date = parse_date(date)
    return date.hour

def get_detection_minute(row):
    bugg_file_name = row['filename']
    date = bugg_file_name.replace('.mp3', '')
    date = date.replace('_', ':')
    date = parse_date(date)

    start_time = row['start time']

    date = date + timedelta(seconds=start_time)

    return date.minute

def get_file_week(bugg_file_name):
    date = bugg_file_name.replace('.mp3', '')
    date = date.replace('_', ':')
    date = parse_date(date)
    
    week = date.strftime('%G-W%V')

    return week

def get_file_month(bugg_file_name):
    date = bugg_file_name.replace('.mp3', '')
    date = date.replace('_', ':')
    date = parse_date(date)
    
    month = date.strftime('%Y-%m')
    return month


def get_bugg_id(folder_name):
    part = folder_name.split('-', 1)[1]
    part = part[1:]
    part = part.lstrip('0')
    return part


def load_parquet(file_path, confidence_threshold, deploymentBeginDate, deploymentEndDate, species_filter, species_list):  

    predictions_df = pd.read_parquet(file_path, engine='pyarrow') 
    #predictions_df = predictions_df.drop('datetime', axis=1)
    predictions_df = predictions_df[predictions_df["confidence"] >= confidence_threshold]

    if species_filter != []:
        predictions_df = predictions_df[~predictions_df["scientific name"].isin(species_filter)]

    if species_list != []:
        predictions_df = predictions_df[predictions_df["scientific name"].isin(species_list)]

    
    if predictions_df.shape[0] > 0 :
        predictions_df['week'] = predictions_df['filename'].apply(get_file_week)
        predictions_df['date'] = predictions_df['filename'].apply(get_file_date)
        predictions_df['hour'] = predictions_df['filename'].apply(get_file_hour)
        predictions_df['minute'] = predictions_df.apply(get_detection_minute, axis=1)
        predictions_df['month'] = predictions_df['filename'].apply(get_file_month)

        predictions_df = predictions_df[predictions_df['date']>=deploymentBeginDate]
        predictions_df = predictions_df[predictions_df['date']<=deploymentEndDate]

    
    return predictions_df



def load_predictions_by_country(site_list, site_info, database_path, date_limits, species_filter = [], species_list = [], confidence_threshold=0.2) :

    file_list = sorted(os.listdir(database_path))

    start_date = datetime.strptime(date_limits[0], '%Y-%m-%d').date() 
    end_date = datetime.strptime(date_limits[1], '%Y-%m-%d').date()

    site_info_select = site_info[site_info['Site'].isin(site_list)][['DeploymentID', 'Country', 'Cluster', 'Site']]

    predictions_df_total = []


    print(file_list)

    for country_file in file_list:

        if site_info_select[site_info_select["Country"]==country_file.split('=')[1]].empty:
            continue

        print(f"Processing: {country_file}")

        needed_cols = ['filename', 'start time', 'deployment_id', 'confidence', 'scientific name'] 
        predictions_df = pd.read_parquet(os.path.join(database_path,country_file), columns=needed_cols, engine='pyarrow') 

        predictions_df = predictions_df[predictions_df["confidence"] >= confidence_threshold]
    
        if species_filter != []:
            predictions_df = predictions_df[~predictions_df["scientific name"].isin(species_filter)]
    
        if species_list != []:
            predictions_df = predictions_df[predictions_df["scientific name"].isin(species_list)]

        if predictions_df.empty:
            continue
      
        predictions_df = pd.merge(
            predictions_df, 
            site_info_select, 
            left_on='deployment_id', 
            right_on='DeploymentID', 
            how='inner'
        ).drop(columns=['DeploymentID'])
   
        predictions_df['date'] = predictions_df['filename'].apply(get_file_date)

        predictions_df = predictions_df[predictions_df['date']>=start_date]
        predictions_df = predictions_df[predictions_df['date']<=end_date]

        predictions_df['hour'] = predictions_df['filename'].apply(get_file_hour)
        predictions_df['minute'] = predictions_df.apply(get_detection_minute, axis=1)
        predictions_df['week'] = predictions_df['filename'].apply(get_file_week)
        predictions_df['month'] = predictions_df['filename'].apply(get_file_month)

        predictions_df_total.append(predictions_df)

    print("concat")
    return pd.concat(predictions_df_total, ignore_index=True)




def load_predictions(site_list, site_info, database_path, date_limits, species_filter = [], species_list = [], confidence_threshold=0.2) :
    predictions_df = []
    for selected_site in site_list:

        site_info_cluster = site_info[site_info["Site"] == selected_site]
        
        for index, row in site_info_cluster.iterrows():   

            bugg_id = row["DeviceID"]
            country = row["Country"]
            deploymentBeginDate = row["deploymentBeginDate"]
            deploymentEndDate = row["deploymentEndDate"]
            if not isinstance(deploymentEndDate, str)  :
                deploymentEndDate = "01/01/2100"

            deploymentBeginDate = datetime.strptime(deploymentBeginDate, "%d/%m/%Y").date()
            deploymentEndDate = datetime.strptime(deploymentEndDate, "%d/%m/%Y").date()
            start_date = datetime.strptime(date_limits[0], '%Y-%m-%d').date() 
            end_date = datetime.strptime(date_limits[1], '%Y-%m-%d').date()

            start_date = max(deploymentBeginDate, start_date )
            end_date = min(deploymentEndDate,  end_date  )

            bugg_path = os.path.join(database_path, f"country={country}",f"device_id={bugg_id}")

            print(country, row["Cluster"], selected_site, bugg_id ,  start_date, end_date )

            if os.path.exists(bugg_path):
                bugg_files = sorted(os.listdir(bugg_path))

                pred_df = [load_parquet(os.path.join(bugg_path,bugg_file), confidence_threshold, start_date, end_date , species_filter, species_list) for bugg_file in bugg_files]
                pred_df = pd.concat(pred_df, ignore_index=True)
                pred_df["Country"] = row["Country"]
                pred_df["Cluster"] = row["Cluster"]
                pred_df["Site"] = row["Site"]

                predictions_df.append(pred_df)

    predictions_df = pd.concat(predictions_df, ignore_index=True)

    return predictions_df


"""def load_predictions(cluster_list, site_info, database_path, date_limits, species_filter = [], species_list = [], confidence_threshold=0.2) :
    predictions_df = []
    for selected_cluster in cluster_list:

        site_info_cluster = site_info[site_info["Cluster"] == selected_cluster]
        
        for index, row in site_info_cluster.iterrows():   

            bugg_id = row["DeviceID"]
            country = row["Country"]
            deploymentBeginDate = row["deploymentBeginDate"]
            deploymentEndDate = row["deploymentEndDate"]
            if not isinstance(deploymentEndDate, str)  :
                deploymentEndDate = "01/01/2100"

            deploymentBeginDate = datetime.strptime(deploymentBeginDate, "%d/%m/%Y").date()
            deploymentEndDate = datetime.strptime(deploymentEndDate, "%d/%m/%Y").date()
            start_date = datetime.strptime(date_limits[0], '%Y-%m-%d').date() 
            end_date = datetime.strptime(date_limits[1], '%Y-%m-%d').date()

            start_date = max(deploymentBeginDate, start_date )
            end_date = min(deploymentEndDate,  end_date  )

            bugg_path = os.path.join(database_path, f"country={country}",f"device_id={bugg_id}")

            print(country, selected_cluster, row["Site"], bugg_id ,  start_date, end_date )

            if os.path.exists(bugg_path):
                bugg_files = sorted(os.listdir(bugg_path))

                pred_df = [load_parquet(os.path.join(bugg_path,bugg_file), confidence_threshold, start_date, end_date , species_filter, species_list) for bugg_file in bugg_files]
                pred_df = pd.concat(pred_df, ignore_index=True)
                pred_df["Country"] = row["Country"]
                pred_df["Cluster"] = row["Cluster"]
                pred_df["Site"] = row["Site"]

                predictions_df.append(pred_df)

    predictions_df = pd.concat(predictions_df, ignore_index=True)

    return predictions_df"""



## files index

def load_files_index(index_path, site_info,  cluster_list, date_limits):

    index_df = pd.read_parquet(index_path, engine='pyarrow') ## path of the pre-compress index.parquet file

    index_df_filtered = []

    for selected_cluster in cluster_list:

        site_info_cluster = site_info[site_info["Cluster"] == selected_cluster]

        for index, row in site_info_cluster.iterrows():   

            bugg_id = row["DeviceID"]
            country = row["Country"]
            site = row["Site"]
            deploymentBeginDate = row["deploymentBeginDate"]
            deploymentEndDate = row["deploymentEndDate"]
            if not isinstance(deploymentEndDate, str)  :
                deploymentEndDate = "01/01/2100"

            deploymentBeginDate = datetime.strptime(deploymentBeginDate, "%d/%m/%Y").date()
            deploymentEndDate = datetime.strptime(deploymentEndDate, "%d/%m/%Y").date()
            start_date = datetime.strptime(date_limits[0], '%Y-%m-%d').date() 
            end_date = datetime.strptime(date_limits[1], '%Y-%m-%d').date()
            start_date = max(deploymentBeginDate, start_date )
            end_date = min(deploymentEndDate,  end_date  )


            filter = (index_df["bugg_id"]==bugg_id) & (index_df["date"] >= start_date) & (index_df["date"] <= end_date)

            site_index_df = index_df[filter].copy()
            site_index_df["Site"] = site

            index_df_filtered.append(site_index_df)

    index_df_filtered = pd.concat(index_df_filtered,ignore_index=True)

    index_df_filtered['week'] = pd.to_datetime(index_df_filtered['date'])
    index_df_filtered['week'] = index_df_filtered['week'].dt.strftime('%G-W%V')

    index_df_filtered['month'] = pd.to_datetime(index_df_filtered['date'])
    index_df_filtered['month'] = index_df_filtered['month'].dt.strftime('%Y-%m')

    return index_df_filtered



def count_files_per_day(index_df, site_list, date_range):

    date_counts = index_df['date'][index_df["Site"].isin(site_list)].value_counts().sort_index()
    #print(date_counts)
    date_counts = date_counts.reindex(date_range, fill_value=0)

    #date_counts = date_counts.reset_index()
    #date_counts.columns = ['date', "number_of_files"]

    return date_counts 


def count_files_per_week(index_df, site_list, date_range_week):

    date_counts = index_df['week'][index_df["Site"].isin(site_list)].value_counts().sort_index()
    #print(date_counts)
    date_counts = date_counts.reindex(date_range_week, fill_value=0)

    #date_counts = date_counts.reset_index()
    #date_counts.columns = ['date', "number_of_files"]

    return date_counts 


def count_files_per_month(index_df, site_list, date_range_month):

    date_counts = index_df['month'][index_df["Site"].isin(site_list)].value_counts().sort_index()
    #print(date_counts)
    date_counts = date_counts.reindex(date_range_month, fill_value=0)

    #date_counts = date_counts.reset_index()
    #date_counts.columns = ['date', "number_of_files"]

    return date_counts


def compute_proba(clf, confidence, species, counts_df):

    
    occurence_dict = counts_df.set_index("scientific name")['log_count'].to_dict()


    for sp in list(set(species)):
        if sp not in occurence_dict:
            occurence_dict[sp] = -10
            print(sp)


    X = np.column_stack((
        confidence,
        [occurence_dict[sp] for sp in species]
    ))
    proba = clf.predict_proba(X)[:,1]

    return proba



def compute_proba_df(predictions_df, model_path):

    with open(model_path, 'rb') as f:
        clf, counts_df = pickle.load(f)


    predictions_df["proba"] = compute_proba(clf, predictions_df["confidence"], predictions_df["scientific name"] , counts_df)

    return predictions_df



def temporal_sampling(minute, sampling_ratio):
    if sampling_ratio == 1 :
        return True
    elif minute % sampling_ratio == 0:
        return True
    else :
        return False





def compute_positive_from_SSCT_df(predictions_df, SSCT_path, target_probability):

    SSCT_df = pd.read_csv(SSCT_path)
    SSCT_df = SSCT_df[SSCT_df["target_probability"] == target_probability]

    SSCT_dict = SSCT_df.set_index(["scientific name", "Level"])["SSCT"].to_dict()


    predictions_df["presence"] = predictions_df.apply(lambda row: positive_from_SSCT(row, SSCT_dict), axis = 1)
    
    return predictions_df



def positive_from_SSCT(row, SSCT_dict):

    site_key = (row["scientific name"], row["Site"])
    cluster_key = (row["scientific name"], row["Cluster"])
    global_key = (row["scientific name"], "Global")

    if site_key in SSCT_dict:
        threshold_confidence = SSCT_dict[site_key]
    elif cluster_key in SSCT_dict:
        threshold_confidence = SSCT_dict[cluster_key]
    elif global_key in SSCT_dict:
        threshold_confidence = SSCT_dict[global_key]
    else:
        print("Error species" , site_key, global_key)
        return "Error"
    
    return int(row["confidence"] >= threshold_confidence)





"""def load_predictions_parquet(cluster_list, site_info, file_path, species_filter = [], species_list = []) :


    predictions_df = pd.read_parquet(file_path, engine='pyarrow') 
    #predictions_df = predictions_df.drop('datetime', axis=1)
    predictions_df = predictions_df[predictions_df["confidence"] > 0.2]

    if species_filter != []:
        predictions_df = predictions_df[~predictions_df["scientific name"].isin(species_filter)]

    if species_list != []:
        predictions_df = predictions_df[predictions_df["scientific name"].isin(species_list)]

    
    if predictions_df.shape[0] > 0 :
        predictions_df['week'] = predictions_df['filename'].apply(get_file_week)
        predictions_df['date'] = predictions_df['filename'].apply(get_file_date)
        predictions_df['hour'] = predictions_df['filename'].apply(get_file_hour)
        predictions_df['minute'] = predictions_df.apply(get_detection_minute, axis=1)

        predictions_df = predictions_df[predictions_df['date']>deploymentBeginDate]
        predictions_df = predictions_df[predictions_df['date']<deploymentEndDate]



    for selected_cluster in cluster_list:

        site_info_cluster = site_info[site_info["Cluster"] == selected_cluster]
        bugg_id_list = site_info_cluster['DeviceID'].tolist()
        deployment_date_list = site_info_cluster["deploymentBeginDate"].tolist()
        site_list = site_info_cluster['Site'].tolist()

        deployment_date_list = [ datetime.strptime(f"{date}", "%d/%m/%Y") for date in deployment_date_list]

        for index, row in site_info_cluster.iterrows():   

            bugg_id = row["DeviceID"]
            country = row["Country"]
            deploymentBeginDate = row["deploymentBeginDate"]
            deploymentEndDate = row["deploymentEndDate"]
            if not isinstance(deploymentEndDate, str)  :
                deploymentEndDate = "01/01/2100"

            deploymentBeginDate = datetime.strptime(deploymentBeginDate, "%d/%m/%Y").date()
            deploymentEndDate = datetime.strptime(deploymentEndDate, "%d/%m/%Y").date()

            bugg_path = os.path.join(database_path, f"country={country}",f"device_id={bugg_id}")
            if os.path.exists(bugg_path):
                bugg_files = sorted(os.listdir(bugg_path))

                pred_df = [load_parquet(os.path.join(bugg_path,bugg_file), deploymentBeginDate,deploymentEndDate , species_filter, species_list) for bugg_file in bugg_files]
                pred_df = pd.concat(pred_df, ignore_index=True)
                pred_df["Country"] = row["Country"]
                pred_df["Cluster"] = row["Cluster"]
                pred_df["Site"] = row["Site"]

                predictions_df.append(pred_df)

    predictions_df = pd.concat(predictions_df, ignore_index=True)

    return predictions_df
"""

