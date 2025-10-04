from dash import Dash, dcc, html
from dash.dependencies import Input, Output
from visits_views import app_layout as app1_layout, update_plot as app1_callback
from Geography import app_layout as app2_layout, update_map as app2_callback
from Treemaps import (
    app_layout as app3_layout,
    update_ivive_treemap,
    update_chemical_treemap,
    update_characterization_treemap,
    update_pbpk_treemap,
    update_curve_surfer_treemap
)
from Browser_event_action import (
    app_layout as app4_layout,
    update_browser_plot as app4_browser_callback,
    update_actions_plot as app4_actions_callback
)
from BounceBrowserVersion import app_layout as app5_layout, update_plot as app5_callback

# Helper function to add prefixes to component IDs
def add_prefix_to_ids(layout, prefix):
    if isinstance(layout, (html.Div, dcc.Tabs, dcc.Tab)):
        children = layout.children
        if isinstance(children, list):
            for i, child in enumerate(children):
                children[i] = add_prefix_to_ids(child, prefix)
        else:
            layout.children = add_prefix_to_ids(children, prefix)
    if isinstance(layout, (dcc.Dropdown, dcc.Graph, dcc.Input)):
        if hasattr(layout, 'id') and layout.id:
            layout.id = f"{prefix}_{layout.id}"
    return layout

# Prefix component IDs to avoid conflicts
app1_layout = add_prefix_to_ids(app1_layout, "app1")
app2_layout = add_prefix_to_ids(app2_layout, "app2")
app3_layout = add_prefix_to_ids(app3_layout, "app3")
app4_layout = add_prefix_to_ids(app4_layout, "app4")
app5_layout = add_prefix_to_ids(app5_layout, "app5")

# Initialize the main Dash app
app = Dash(__name__)

# Define the combined layout with tabs for each app
app.layout = html.Div([
    html.H1("Unified Dashboard"),
    dcc.Tabs([
        dcc.Tab(label="Visits", children=[app1_layout]),
        dcc.Tab(label="Geography", children=[app2_layout]),
        dcc.Tab(label="Tools", children=[app3_layout]),
        dcc.Tab(label="Browsers", children=[app4_layout]),
        dcc.Tab(label="Operating Systems", children=[app5_layout]),
    ])
])

# Define callbacks for each app with exception handling for debugging
# App 1
@app.callback(
    Output("app1_bar-plot", "figure"),
    Input("app1_y-axis-dropdown", "value"),
    Input("app1_x-axis-dropdown", "value"),
    Input("app1_fill-dropdown", "value")
)
def app1_callback_wrapped(y_axis, x_axis, fill_color):
    try:
        return app1_callback(y_axis, x_axis, fill_color)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

# App 2
@app.callback(
    Output("app2_choropleth-map", "figure"),
    Input("app2_value-columns", "value"),
    Input("app2_fig-width", "value"),
    Input("app2_fig-height", "value")
)
def app2_callback_wrapped(selected_columns, fig_width, fig_height):
    try:
        return app2_callback(selected_columns, fig_width, fig_height)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

# App 3
@app.callback(Output("app3_treemap-ivive", "figure"), Input("app3_refresh-ivive", "n_clicks"))
def update_ivive_wrapped(n_clicks):
    try:
        return update_ivive_treemap(n_clicks)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

@app.callback(Output("app3_treemap-chemical", "figure"), Input("app3_refresh-chemical", "n_clicks"))
def update_chemical_wrapped(n_clicks):
    try:
        return update_chemical_treemap(n_clicks)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

@app.callback(Output("app3_treemap-characterization", "figure"), Input("app3_refresh-characterization", "n_clicks"))
def update_characterization_wrapped(n_clicks):
    try:
        return update_characterization_treemap(n_clicks)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

@app.callback(Output("app3_treemap-pbpk", "figure"), Input("app3_refresh-pbpk", "n_clicks"))
def update_pbpk_wrapped(n_clicks):
    try:
        return update_pbpk_treemap(n_clicks)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

@app.callback(Output("app3_treemap-curve-surfer", "figure"), Input("app3_refresh-curve-surfer", "n_clicks"))
def update_curve_surfer_wrapped(n_clicks):
    try:
        return update_curve_surfer_treemap(n_clicks)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

# App 4
@app.callback(
    Output("app4_browser-plot", "figure"),
    Input("app4_browser-y-axis", "value"),
    Input("app4_browser-x-axis", "value"),
    Input("app4_browser-fill", "value")
)
def app4_browser_callback_wrapped(y_axis, x_axis, fill_color):
    try:
        return app4_browser_callback(y_axis, x_axis, fill_color)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

@app.callback(
    Output("app4_actions-plot", "figure"),
    Input("app4_actions-y-axis", "value"),
    Input("app4_actions-x-axis", "value"),
    Input("app4_actions-fill", "value")
)
def app4_actions_callback_wrapped(y_axis, x_axis, fill_color):
    try:
        return app4_actions_callback(y_axis, x_axis, fill_color)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

# App 5
@app.callback(
    Output("app5_bar-plot", "figure"),
    Input("app5_y-axis-dropdown", "value"),
    Input("app5_x-axis-dropdown", "value"),
    Input("app5_fill-dropdown", "value")
)
def app5_callback_wrapped(y_axis, x_axis, fill_color):
    try:
        return app5_callback(y_axis, x_axis, fill_color)
    except Exception as e:
        return {"data": [], "layout": {"title": f"Error: {str(e)}"}}

# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)
