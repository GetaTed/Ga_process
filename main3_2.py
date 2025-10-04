import dash
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output, dash_table
from dash.dash_table.Format import Group

from visits_views import app_layout as app1_layout, update_plot as app1_callback
from Geography import app_layout as app2_layout, update_map as app2_callback
from Browser_event_action import app_layout as app4_layout, update_browser_plot as app4_browser_callback, update_actions_plot as app4_actions_callback
from BounceBrowserVersion import app_layout as app5_layout, update_plot as app5_callback
from downloads import app_layout as app6_layout, update_tables as app6_callback, load_and_process_data
# Treemaps module import
from Treemaps import (
    app_layout as app3_layout,
    update_ivive_treemap,
    update_chemical_treemap,
    update_characterization_treemap,
    update_pbpk_treemap,
    update_curve_surfer_treemap,
)

# Helper function to add prefixes to component IDs
def add_prefix_to_ids(layout, prefix):
    if hasattr(layout, "children") and isinstance(layout.children, list):
        # Recursively process all children
        layout.children = [add_prefix_to_ids(child, prefix) for child in layout.children]
    elif hasattr(layout, "id") and layout.id:
        # Add prefix to the ID if it exists
        layout.id = f"{prefix}_{layout.id}"
    return layout

# Prefix component IDs for all apps
app1_layout = add_prefix_to_ids(app1_layout, "app1")
app2_layout = add_prefix_to_ids(app2_layout, "app2")
app3_layout = add_prefix_to_ids(app3_layout, "app3")
app4_layout = add_prefix_to_ids(app4_layout, "app4")
app5_layout = add_prefix_to_ids(app5_layout, "app5")
app6_layout = add_prefix_to_ids(app6_layout, "app6")
# Initialize the main Dash app
app = Dash(__name__)

# Define the combined layout with tabs for each app
app.layout = html.Div([
    html.H1("Google Analytics Summary"),
    dcc.Tabs([
        dcc.Tab(label="Visits", children=[app1_layout]),
        dcc.Tab(label="Geography", children=[app2_layout]),
        dcc.Tab(label="Tools", children=[app3_layout]),
        dcc.Tab(label="Browser", children=[app4_layout]),
        dcc.Tab(label="Operating Systems", children=[app5_layout]),
        dcc.Tab(label="Downloads", children=[app6_layout])
    ])
])

""" def app1_callback_wrapped(y_axis, x_axis, fill_color):
    return app1_callback(y_axis, x_axis, fill_color) """

@app.callback(
    Output('app1_bar-plot', 'figure'),
    Input('app1_update-button', 'n_clicks'),
    Input('app1_x-axis-dropdown', 'value'),
    Input('app1_y-axis-dropdown', 'value')
)
def app1_callback_wrapped(y_axis, x_axis, fill_color):
    return app1_callback(y_axis, x_axis, fill_color)


# App 2
@app.callback(
    Output("app2_choropleth-map", "figure"),
    Input("app2_value-columns", "value"),
    Input("app2_fig-width", "value"),
    Input("app2_fig-height", "value")
)
def app2_callback_wrapped(selected_columns, fig_width, fig_height):
    return app2_callback(selected_columns, fig_width, fig_height)

# App 3 (Treemaps)
@app.callback(Output("app3_treemap-ivive", "figure"), Input("app3_refresh-ivive", "n_clicks"))
def update_ivive_wrapped(n_clicks):
    return update_ivive_treemap(n_clicks)

@app.callback(Output("app3_treemap-chemical", "figure"), Input("app3_refresh-chemical", "n_clicks"))
def update_chemical_wrapped(n_clicks):
    return update_chemical_treemap(n_clicks)

@app.callback(Output("app3_treemap-characterization", "figure"), Input("app3_refresh-characterization", "n_clicks"))
def update_characterization_wrapped(n_clicks):
    return update_characterization_treemap(n_clicks)

@app.callback(Output("app3_treemap-pbpk", "figure"), Input("app3_refresh-pbpk", "n_clicks"))
def update_pbpk_wrapped(n_clicks):
    return update_pbpk_treemap(n_clicks)

@app.callback(Output("app3_treemap-curve-surfer", "figure"), Input("app3_refresh-curve-surfer", "n_clicks"))
def update_curve_surfer_wrapped(n_clicks):
    return update_curve_surfer_treemap(n_clicks)

# App 4
@app.callback(
    Output("app4_browser-plot", "figure"),
    Input("app4_browser-y-axis", "value"),
    Input("app4_browser-x-axis", "value"),
    Input("app4_browser-fill", "value")
)
def app4_browser_callback_wrapped(y_axis, x_axis, fill_color):
    return app4_browser_callback(y_axis, x_axis, fill_color)

@app.callback(
    Output("app4_actions-plot", "figure"),
    Input("app4_actions-y-axis", "value"),
    Input("app4_actions-x-axis", "value"),
    Input("app4_actions-fill", "value")
)
def app4_actions_callback_wrapped(y_axis, x_axis, fill_color):
    return app4_actions_callback(y_axis, x_axis, fill_color)

# App 5
@app.callback(
    Output("app5_bar-plot", "figure"),
    Input("app5_y-axis-dropdown", "value"),
    Input("app5_x-axis-dropdown", "value"),
    Input("app5_fill-dropdown", "value")
)
def app5_callback_wrapped(y_axis, x_axis, fill_color):
    return app5_callback(y_axis, x_axis, fill_color)

#App6

@app.callback(
    [Output('summary-table', 'data'),
     Output('grouped-data', 'data'),
     Output('other-grouped-data', 'data')],
     Input('update-button', 'n_clicks')  # Add a button in the layout to trigger the update
)

def app6_callback_wrapped(n_clicks):
    if not n_clicks:
        raise dash.exceptions.PreventUpdate  # Avoid updating on initial load

    # Call the data processing function from app6
    summary_table, grouped_data, other_files_grouped = load_and_process_data()

    # Convert DataFrames to records for the DataTables
    summary_data = summary_table.reset_index().to_dict('records')
    grouped_data_records = grouped_data.reset_index().to_dict('records')
    other_files_grouped_records = other_files_grouped.reset_index().to_dict('records')

    return summary_data, grouped_data_records, other_files_grouped_records

# Run the app
if __name__ == "__main__":
    app.run_server(debug=True)
