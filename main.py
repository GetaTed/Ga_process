from dash import Dash, dcc, html
# Import the layouts of each app
from dash.dependencies import Input, Output

from BounceBrowserVersion import app_layout as browser_layout, update_browser_plot  # Import callback function
from Geography import app_layout as geography_layout, update_geography_plot  # Import callback function
from Treemaps import app_layout as treemap_layout, update_treemap_plot  # Import callback function
from ActionBounce import app_layout as additional_layout, update_additional_plot  # Import callback function



def add_prefix_to_ids(layout, prefix):
    if isinstance(layout, html.Div) or isinstance(layout, dcc.Tabs) or isinstance(layout, dcc.Tab):
        children = layout.children
        if isinstance(children, list):
            for i, child in enumerate(children):
                children[i] = add_prefix_to_ids(child, prefix)
        else:
            layout.children = add_prefix_to_ids(children, prefix)
    
    if isinstance(layout, (dcc.Dropdown, dcc.Graph)):
        if hasattr(layout, 'id') and layout.id:
            layout.id = f"{prefix}_{layout.id}"
    
    return layout




# Initialize the main Dash app
app = Dash(__name__)

browser_layout = add_prefix_to_ids(browser_layout, "browser")
Geography_layout = add_prefix_to_ids(geography_layout, "geography")
treemap_layout = add_prefix_to_ids(treemap_layout, "treemap")
additional_layout = add_prefix_to_ids(additional_layout, "additional")





# Define the combined layout with tabs for each app
app.layout = html.Div([
    html.H1("Combined Data Visualization Dashboard"),
    dcc.Tabs([
        dcc.Tab(label="Bounce Browser", children=[browser_layout]),
        dcc.Tab(label="Geography", children=[Geography_layout]),
        dcc.Tab(label="Treemap", children=[treemap_layout]),
        dcc.Tab(label="Additional Plot", children=[additional_layout])
    ])
])

@app.callback(
    Output("browser_bar_plot", "figure"),
    [Input("browser_y_axis_dropdown", "value"),
     Input("browser_x_axis_dropdown", "value"),
     Input("browser_fill_dropdown", "value")]
)
def update_browser_plot(y_axis, x_axis, fill_color):
    # Code to generate the figure for the browser tab
    # For example, a stacked bar plot or other figure
    fig = update_browser_plot_logic(y_axis, x_axis, fill_color)
    return fig





# Run the combined app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
