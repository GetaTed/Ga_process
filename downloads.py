import pandas as pd
import numpy as np
import dash
from dash import Dash, dcc, html, Input, Output
from dash import dash_table
from dash.dash_table.Format import Group
import re

# Initialize the Dash app
app = Dash(__name__)

# Data Processing
def load_and_process_data():
    # Load the dataset
    #df_events = pd.read_csv(r'Events_Oct2.csv')
    df_events = pd.read_csv(r'Events_unsampled_Nov2.csv') 
    df_events = df_events[~df_events["Event Category"].isin(["FALSE", " "])]
    
    # Filter the data based on 'global_download' Event Action
    df_event_dl = df_events[df_events["Event Action"] == "global_download"]
    
    # Clean the 'Event Label' column
    df_event_dl['Event Label'] = df_event_dl['Event Label'].str.replace('https://ice.ntp.niehs.nih.gov/downloads/', '', regex=False)

    # Define conditions and corresponding choices
    conditions = [
        df_event_dl['Event Label'].str.contains('DataonICE', na=False),
        df_event_dl['Event Label'].str.contains('MOA', na=False),
        df_event_dl['Event Label'].str.contains('UserGuides', na=False),
        df_event_dl['Event Label'].str.contains('casreferencelists', na=False),
        df_event_dl['Event Label'].str.contains('Template', na=False),
        df_event_dl['Event Label'].str.contains('example', na=False)
    ]
    
    choices = ['Data Sets', 'MOA', 'UserGuides', 'References', "Template", "example"]
    
    # Create the new column 'Source' based on conditions
    df_event_dl['Source'] = np.select(conditions, choices, default='Other')

    # Process 'Event count' by 'Source'
    summary_table = df_event_dl[["Source", "Event count"]].groupby("Source").sum("Event count")
    
    # Extract file names from 'Event Label'
    df_event_dl['files'] = df_event_dl['Event Label'].str.extract(r'([^/\\]+)$')

    # Function to process URL only if source is 'other'
    def process_url(value, source, existing_file):
        if source == 'other':
            if 'https://test.com/VAADIN/dynamic/resource/' in value:
                match = re.search(r'[^/\\]+$', value)
                file_name = match.group(0) if match else existing_file
                return pd.Series(['results', file_name])
            else:
                return pd.Series(['other', existing_file])
        else:
            return pd.Series([source, existing_file])

    # Apply the function to create 'y' and 'files' columns
    df_event_dl[['y', 'files']] = df_event_dl.apply(lambda row: process_url(row['Page location'], row['Source'], row['files']), axis=1)

    # Filter and group data where Source is not 'Other'
    grouped_data = df_event_dl[df_event_dl["Source"] != "Other"].groupby(["files"]).sum("Event count")
    
    # Extract filenames and apply it to 'files' column
    def extract_filename(value):
        match = re.match(r'(.+?)(\d{14}-[A-Z0-9]+)?(\.[a-z]+)', value)
        if match:
            return match.group(1) + match.group(3)  # Combine base name and extension
        return value
    
    # Apply the function to clean filenames
    df_event_dl['files'] = df_event_dl['files'].apply(extract_filename)
    
    # Filter and group data where Source is 'Other'
    other_files_grouped = df_event_dl[df_event_dl["Source"] == "Other"].groupby(["files"]).sum("Event count")

    return summary_table, grouped_data, other_files_grouped

# Layout and Table Display
app.layout = html.Div([
    html.H1("Event Data Tables"),
    #html.Button('Update Tables', id='update-button', n_clicks=0),
    html.Button(id='update-button', n_clicks=0, children="Update Tables"),
       # Summary Table for Sources
    html.H2("Event Summary by Source"),
    dash_table.DataTable(
        id='summary-table',
        columns=[{"name": col, "id": col} for col in ['Source', 'Event count']],
        data=[],
        style_cell=dict(textAlign='right'),
        style_header=dict(backgroundColor="paleturquoise"),
        style_data=dict(backgroundColor="lavender")
    ),
    
    # Grouped Data (Non-'Other' Source)
    html.H2("Grouped Event Data (Non-'Other' Source)"),
    dash_table.DataTable(
        id='grouped-data',
        columns=[{"name": col, "id": col} for col in ['files', 'Event count']],
        data=[],
        style_cell=dict(textAlign='right'),
        style_header=dict(backgroundColor="paleturquoise"),
        style_data=dict(backgroundColor="lavender")
    ),
    
    # Grouped Data for 'Other' Source
    html.H2("Grouped Event Data for 'Other' Source"),
    dash_table.DataTable(
        id='other-grouped-data',
        columns=[{"name": col, "id": col} for col in ['files', 'Event count']],
        data=[],
        style_cell=dict(textAlign='right'),
        style_header=dict(backgroundColor="paleturquoise"),
        style_data=dict(backgroundColor="lavender")
    ),
])

# Callback to update tables
@app.callback(
    [Output('summary-table', 'data'),
     Output('grouped-data', 'data'),
     Output('other-grouped-data', 'data')],
    Input('summary-table', 'id')  # Placeholder input to trigger the callback
)
def update_tables(_):
    # Load and process data
    summary_table, grouped_data, other_files_grouped = load_and_process_data()
    
    # Convert DataFrame to dictionary for DataTable
    summary_data = summary_table.reset_index().to_dict('records')
    grouped_data = grouped_data.reset_index().to_dict('records')
    other_files_grouped = other_files_grouped.reset_index().to_dict('records')
    return summary_data, grouped_data, other_files_grouped




app_layout = app.layout
# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)
