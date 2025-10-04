import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load the datasets once for efficiency
df_browser = pd.read_csv("Browsers1_Oct2.csv")
df_actions = pd.read_csv("Event_Action_Oct2.csv")
df_events = pd.read_csv("Events_Oct2.csv")

# Initialize the app
app = Dash(__name__)

# Define app layouts for each chart

def browser_plot():
    # Numerical and categorical columns for the browser DataFrame
    numerical_columns = df_browser.select_dtypes(include='number').columns.tolist()
    categorical_columns = df_browser.select_dtypes(exclude='number').columns.tolist()

    return html.Div([
        html.H2("Browser Stacked Bar Plot"),
        dcc.Dropdown(
            id='browser-y-axis',
            options=[{'label': col, 'value': col} for col in numerical_columns],
            value=numerical_columns[0],
            clearable=False
        ),
        dcc.Dropdown(
            id='browser-x-axis',
            options=[{'label': col, 'value': col} for col in categorical_columns],
            value=categorical_columns[0],
            clearable=False
        ),
        dcc.Dropdown(
            id='browser-fill',
            options=[{'label': col, 'value': col} for col in categorical_columns],
            value=categorical_columns[1] if len(categorical_columns) > 1 else categorical_columns[0],
            clearable=False
        ),
        dcc.Graph(id='browser-plot')
    ])

def event_actions_plot():
    # Numerical and categorical columns for the actions DataFrame
    numerical_columns = df_actions.select_dtypes(include='number').columns.tolist()
    categorical_columns = df_actions.select_dtypes(exclude='number').columns.tolist()

    return html.Div([
        html.H2("Event Actions Stacked Bar Plot"),
        dcc.Dropdown(
            id='actions-y-axis',
            options=[{'label': col, 'value': col} for col in numerical_columns],
            value="Bounce rate",  # Set a default value as needed
            clearable=False
        ),
        dcc.Dropdown(
            id='actions-x-axis',
            options=[{'label': col, 'value': col} for col in categorical_columns],
            value="Event Category",  # Set a default value as needed
            clearable=False
        ),
        dcc.Dropdown(
            id='actions-fill',
            options=[{'label': col, 'value': col} for col in categorical_columns],
            value=categorical_columns[1] if len(categorical_columns) > 1 else categorical_columns[0],
            clearable=False
        ),
        dcc.Graph(id='actions-plot')
    ])

def treemap_plot():
    return html.Div([
        html.H2("Event Treemap"),
        dcc.Graph(id='treemap-plot', figure=create_treemap())
    ])

# Create the treemap figure
def create_treemap():
    grouped_df = df_events.groupby(["Event Action", "Event Label"]).agg(sum=('Event count', "sum")).reset_index()
    grouped_df['Label'] = grouped_df['Event Action'] + ' - ' + grouped_df['Event Label']
    
    fig = px.treemap(
        grouped_df, 
        path=['Event Action', 'Event Label'],  # Hierarchical structure
        values='sum',                          # Size of each rectangle
        color='sum',                           # Color by sum values
        color_continuous_scale='Spectral',    
        title="Event Treemap Visualization"
    )
    return fig

# App layout with tabs for each visualization
app.layout = html.Div([
    html.H1("Combined Data Visualization Dashboard"),
    dcc.Tabs([
        dcc.Tab(label="Browser Plot", children=[browser_plot()]),
        dcc.Tab(label="Event Actions Plot", children=[event_actions_plot()]),
        dcc.Tab(label="Treemap", children=[treemap_plot()])
    ])
])

# Callbacks for updating the plots dynamically
@app.callback(
    Output('browser-plot', 'figure'),
    Input('browser-y-axis', 'value'),
    Input('browser-x-axis', 'value'),
    Input('browser-fill', 'value')
)
def update_browser_plot(y_axis, x_axis, fill_color):
    fig = px.bar(df_browser, x=x_axis, y=y_axis, color=fill_color, barmode='stack')
    fig.update_layout(title="Browser Stacked Bar Plot")
    return fig

@app.callback(
    Output('actions-plot', 'figure'),
    Input('actions-y-axis', 'value'),
    Input('actions-x-axis', 'value'),
    Input('actions-fill', 'value')
)
def update_actions_plot(y_axis, x_axis, fill_color):
    dff_avg = df_actions.groupby([x_axis, fill_color])[y_axis].mean().reset_index(name='average_y')
    fig = px.bar(dff_avg, x=x_axis, y='average_y', color=fill_color, barmode='stack')
    fig.update_layout(title="Average Event Actions")
    return fig
app_layout = app.layout
# Run the combined app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
