import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output
from Treemaps import (
    app_layout as app3_layout,
    update_ivive_treemap,
    update_chemical_treemap,
    update_characterization_treemap,
    update_pbpk_treemap,
    update_curve_surfer_treemap,
)

# Load the data for app1
df = pd.read_csv("Visits_Oct2.csv")  # Replace with the actual file path

# Initialize the main app
app = Dash(__name__)

# Layout for app1
app1_layout = html.Div([
    html.H1("Bar Plot Visualization"),
    html.Div([
        html.Label("Select X-axis:"),
        dcc.Dropdown(
            id='x-axis-dropdown',
            options=[{'label': col, 'value': col} for col in df.columns],
            value=df.columns[0]
        )
    ]),
    html.Div([
        html.Label("Select Y-axis:"),
        dcc.Dropdown(
            id='y-axis-dropdown',
            options=[{'label': col, 'value': col} for col in df.columns],
            value=[df.columns[1]],
            multi=True
        )
    ]),
    html.Button("Update Plot", id='update-button', n_clicks=0),
    dcc.Graph(id='bar-plot')
])

# Combine layouts from app1 and app3
app.layout = html.Div([
    html.H1("Main App with Integrated Applications"),
    html.Div([
        html.H2("App1: Bar Plot"),
        app1_layout
    ]),
    html.Div([
        html.H2("App3: Treemaps"),
        app3_layout
    ])
])

# Callback for app1 (bar plot)
@app.callback(
    Output('bar-plot', 'figure'),
    Input('update-button', 'n_clicks'),
    Input('x-axis-dropdown', 'value'),
    Input('y-axis-dropdown', 'value')
)
def update_plot(n_clicks, x_col, y_cols):
    # Create a copy of the DataFrame to avoid modifying the original data
    df_copy = df.copy()

    # Replace zero values with a very small number (for log scale compatibility)
    df_copy[y_cols] = df_copy[y_cols].replace(0, 1e-9)

    # Create the bar plot figure
    fig = go.Figure()

    # Define the bar width and positions
    total_width = 0.8
    num_bars = len(y_cols)
    bar_width = total_width / num_bars

    # Add bars for each selected column
    for i, y_col in enumerate(y_cols):
        fig.add_trace(go.Bar(
            x=df_copy[x_col],
            y=df_copy[y_col],
            name=y_col,
            offsetgroup=i,
            width=bar_width,
            marker_line=dict(width=1.5)
        ))

    # Update layout for adjustable y-axis range
    fig.update_layout(
        title="Bar plot with adjustable y-axis",
        barmode='group',
        xaxis=dict(title=x_col),
        
        # Linear y-axis with 'normal' range mode
        yaxis=dict(title='Values (linear scale)', rangemode='normal'),
        
        # Logarithmic y-axis with 'nonnegative' range mode
        yaxis2=dict(title='Values (log scale)', overlaying='y', side='right', type='log', rangemode='nonnegative'),
        
        legend_title="Columns",
        height=600,
        
        # Enable dragging to zoom in and out
        dragmode='zoom'
    )
    
    return fig

# Callbacks for app3 (Treemaps)
app.callback(Output('treemap-ivive', 'figure'), Input('refresh-ivive', 'n_clicks'))(update_ivive_treemap)
app.callback(Output('treemap-chemical', 'figure'), Input('refresh-chemical', 'n_clicks'))(update_chemical_treemap)
app.callback(Output('treemap-characterization', 'figure'), Input('refresh-characterization', 'n_clicks'))(update_characterization_treemap)
app.callback(Output('treemap-pbpk', 'figure'), Input('refresh-pbpk', 'n_clicks'))(update_pbpk_treemap)
app.callback(Output('treemap-curve-surfer', 'figure'), Input('refresh-curve-surfer', 'n_clicks'))(update_curve_surfer_treemap)

# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)
