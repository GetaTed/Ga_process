import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load and preprocess the data
df_events = pd.read_csv(r'Events_Oct2.csv')

# Filter data for each category
df_ivive = df_events[(df_events["Event Category"] == 'ivive_workflow') &
                     (df_events["Page title"] != "Integrated Chemical Environment (ICE)") &
                     (~df_events["Event Label"].isin(["nolabel", "FALSE"]))]

df_chemical = df_events[(df_events["Event Category"] == 'chemical_search') &
                        (df_events["Page title"] != "Integrated Chemical Environment (ICE)") &
                        (~df_events["Event Label"].isin(["nolabel", "FALSE"]))]

df_characterization = df_events[(df_events["Event Category"] == 'chemical_characterization') &
                                (df_events["Page title"] != "Integrated Chemical Environment (ICE)") &
                                (~df_events["Event Label"].isin(["nolabel", "FALSE"]))]

df_pbpk = df_events[(df_events["Event Category"] == 'pbpk_workflow') &
                    (df_events["Page title"] != "Integrated Chemical Environment (ICE)") &
                    (~df_events["Event Label"].isin(["nolabel", "FALSE"]))]

df_curve_surfer = df_events[(df_events["Event Category"] == 'curve_surfer_workflow') &
                            (df_events["Page title"] != "Integrated Chemical Environment (ICE)") &
                            (~df_events["Event Label"].isin(["nolabel", "FALSE", "TRUE"]))]

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Treemap Visualizations"),

    # Treemaps for each category
    html.Div([
        html.H2("ivive_workflow Treemap"),
        html.Button("Refresh ivive Treemap", id="refresh-ivive", n_clicks=0),
        dcc.Graph(id='treemap-ivive')
    ]),
    
    html.Div([
        html.H2("chemical_search Treemap"),
        html.Button("Refresh Chemical Treemap", id="refresh-chemical", n_clicks=0),
        dcc.Graph(id='treemap-chemical')
    ]),

    html.Div([
        html.H2("chemical_characterization Treemap"),
        html.Button("Refresh Characterization Treemap", id="refresh-characterization", n_clicks=0),
        dcc.Graph(id='treemap-characterization')
    ]),

    html.Div([
        html.H2("pbpk_workflow Treemap"),
        html.Button("Refresh PBPK Treemap", id="refresh-pbpk", n_clicks=0),
        dcc.Graph(id='treemap-pbpk')
    ]),

    html.Div([
        html.H2("curve_surfer_workflow Treemap"),
        html.Button("Refresh Curve Surfer Treemap", id="refresh-curve-surfer", n_clicks=0),
        dcc.Graph(id='treemap-curve-surfer')
    ])
])

# Function to create a treemap figure based on DataFrame and title
def create_treemap(df, title):
    grouped_df = df.groupby(["Event Action", "Event Label"]).agg(sum=('Event count', "sum")).reset_index()
    grouped_df['Label'] = grouped_df['Event Action'] + ' - ' + grouped_df['Event Label']
    
    fig = px.treemap(
        grouped_df, 
        path=['Event Action', 'Event Label'],  # Hierarchical structure
        values='sum',                          # Size of each rectangle
        color='sum',                           # Color by sum values
        color_continuous_scale='Spectral',     # Color scale
        title=title
    )
    return fig

# Callbacks for each treemap plot
@app.callback(
    Output('treemap-ivive', 'figure'),
    Input('refresh-ivive', 'n_clicks')
)
def update_ivive_treemap(n_clicks):
    return create_treemap(df_ivive, 'ivive_workflow - Treemap Visualization')

@app.callback(
    Output('treemap-chemical', 'figure'),
    Input('refresh-chemical', 'n_clicks')
)
def update_chemical_treemap(n_clicks):
    return create_treemap(df_chemical, 'chemical_search - Treemap Visualization')

@app.callback(
    Output('treemap-characterization', 'figure'),
    Input('refresh-characterization', 'n_clicks')
)
def update_characterization_treemap(n_clicks):
    return create_treemap(df_characterization, 'chemical_characterization - Treemap Visualization')

@app.callback(
    Output('treemap-pbpk', 'figure'),
    Input('refresh-pbpk', 'n_clicks')
)
def update_pbpk_treemap(n_clicks):
    return create_treemap(df_pbpk, 'pbpk_workflow - Treemap Visualization')

@app.callback(
    Output('treemap-curve-surfer', 'figure'),
    Input('refresh-curve-surfer', 'n_clicks')
)
def update_curve_surfer_treemap(n_clicks):
    return create_treemap(df_curve_surfer, 'curve_surfer_workflow - Treemap Visualization')

app_layout = app.layout

""" def update_browser_plot_logic(y_axis, x_axis, fill_color):
    # Sample logic to generate the plot (replace with your actual logic)
    df_events = pd.read_csv(r'Events_Oct2.csv')  # Your actual DataFrame
    fig = px.bar( df_events , x=x_axis, y=y_axis, color=fill_color, barmode='stack')
    fig.update_layout(title='BEvents')
    return fig

# Export the function to be used in the main file
update_treemap_plot = update_browser_plot_logic """
# Run the app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
