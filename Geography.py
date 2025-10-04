import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load and preprocess the data
# df_Geography = pd.read_csv(r"Geog_Oct2.csv")
df_Geography = pd.read_csv(r"Geog_Nov2.csv")
df = df_Geography.rename(columns={"Country": "country"})

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Users Count by Country"),
    
    # Dropdown for selecting value columns
    html.Label("Select columns to aggregate:"),
    dcc.Dropdown(
        id='value-columns',
        options=[{'label': col, 'value': col} for col in df.columns if col != 'country'],
        value=['Total users', 'New users'],
        multi=True
    ),
    
    # Sliders for selecting figure size
    html.Label("Select figure width:"),
    dcc.Slider(
        id='fig-width',
        min=400, max=1600, step=50, value=800,
        marks={i: str(i) for i in range(400, 1601, 400)}
    ),
    html.Label("Select figure height:"),
    dcc.Slider(
        id='fig-height',
        min=300, max=1200, step=50, value=600,
        marks={i: str(i) for i in range(300, 1201, 300)}
    ),
    
    # Graph to display the map
    dcc.Graph(id='choropleth-map')
])

# Callback to update the map based on user input
@app.callback(
    Output('choropleth-map', 'figure'),
    [Input('value-columns', 'value'),
     Input('fig-width', 'value'),
     Input('fig-height', 'value')]
)
def update_map(selected_columns, fig_width, fig_height):
    # Step 1: Aggregate the data by country for the selected columns
    agg_df = df.groupby('country')[selected_columns].sum().reset_index()

    # Step 2: Sum the selected value columns
    agg_df['aggregated_value'] = agg_df[selected_columns].sum(axis=1)

    # Step 3: Create a choropleth map with Plotly
    fig = px.choropleth(
        agg_df,
        locations='country',
        locationmode='country names',
        color='aggregated_value',
        hover_name='country',
        color_continuous_scale=px.colors.sequential.Plasma,
        title='Users count by Country'
    )

    # Step 4: Update figure size
    fig.update_layout(
        width=fig_width,
        height=fig_height,
        geo=dict(projection_type='natural earth')
    )
    
    return fig
app_layout = app.layout

""" def update_browser_plot_logic(y_axis, x_axis, fill_color):
    # Sample logic to generate the plot (replace with your actual logic)
    df_Geography = pd.read_csv(r"Geog_Oct2.csv")
    #df_browser = pd.read_csv("Browsers1_Oct2.csv")  # Your actual DataFrame
    fig = px.bar(df_Geography, x=x_axis, y=y_axis, color=fill_color, barmode='stack')
    fig.update_layout(title='Geography')
    return fig

# Export the function to be used in the main file
update_geography_plot = update_browser_plot_logic """


# Run the app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)