import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load and preprocess the data
df_events = pd.read_csv(r'Events_Oct2.csv')
df_filtered = df_events[df_events["Event Category"] == 'ivive_workflow']
df_filtered = df_filtered[df_filtered["Page title"] != "Integrated Chemical Environment (ICE)"]
df_filtered = df_filtered[~df_filtered["Event Label"].isin(["nolabel", "FALSE"])]

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Treemap Visualization - ivive_workflow"),
    
    # Button to refresh the plot (if needed)
    html.Button("Refresh Treemap", id="refresh-button", n_clicks=0),
    
    # Graph to display the treemap
    dcc.Graph(id='treemap')
])

# Callback to update the treemap based on the data
@app.callback(
    Output('treemap', 'figure'),
    Input('refresh-button', 'n_clicks')
)
def update_treemap(n_clicks):
    # Ensure the necessary columns are present
    if not all(col in df_filtered.columns for col in ["Event Action", "Event Label", 'Event count']):
        raise ValueError("DataFrame must contain 'Event Action', 'Event Label', and 'Event count' columns.")

    # Aggregate data
    grouped_df = df_filtered.groupby(["Event Action", "Event Label"]).agg(sum=('Event count', "sum")).reset_index()
    grouped_df['Label'] = grouped_df['Event Action'] + ' - ' + grouped_df['Event Label']
    
    # Plotly treemap generation
    fig = px.treemap(
        grouped_df, 
        path=['Event Action', 'Event Label'],  # Hierarchical structure
        values='sum',                          # Size of each rectangle
        color='sum',                           # Color by sum values
        color_continuous_scale='Spectral',     # Color scale
        title='ivive_workflow - Treemap Visualization'
    )
    
    return fig

# Run the app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
