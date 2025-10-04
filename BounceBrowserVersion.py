import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load your DataFrame
#dff = pd.read_csv("Event_Action_Oct2.csv")  # Replace with your actual DataFrame path
#dff=pd.read_csv(r'Browser_Events_actions2.csv')
dff=pd.read_csv(r'Event_Action_Nov2.csv')
# Get the numerical and categorical columns dynamically
numerical_columns = dff.select_dtypes(include='number').columns.tolist()
categorical_columns = dff.select_dtypes(exclude='number').columns.tolist()

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Average Event Actions - Interactive Bar Plot"),
    
    html.Label("Select Y-axis (Numerical):"),
    dcc.Dropdown(
        id='y-axis-dropdown',
        options=[{'label': col, 'value': col} for col in numerical_columns],
        value="Bounce rate",  # Default value
        clearable=False
    ),
    
    html.Label("Select X-axis (Categorical):"),
    dcc.Dropdown(
        id='x-axis-dropdown',
        options=[{'label': col, 'value': col} for col in categorical_columns],
        value="Event Category",  # Default value
        clearable=False
    ),
    
    html.Label("Select Fill Color (Categorical):"),
    dcc.Dropdown(
        id='fill-dropdown',
        options=[{'label': col, 'value': col} for col in categorical_columns],
        value=categorical_columns[1] if len(categorical_columns) > 1 else categorical_columns[0],  # Default value
        clearable=False
    ),
    
    dcc.Graph(id='bar-plot')
])

# Define the callback to update the plot
@app.callback(
    Output('bar-plot', 'figure'),
    Input('y-axis-dropdown', 'value'),
    Input('x-axis-dropdown', 'value'),
    Input('fill-dropdown', 'value')
)
def update_plot(y_axis, x_axis, fill_color):
    # Calculate the mean of the selected numerical column grouped by x-axis and fill color
    dff_avg = dff.groupby([x_axis, fill_color])[y_axis].mean().reset_index(name='average_y')

    # Create stacked bar plot with averaged values
    fig = px.bar(dff_avg, x=x_axis, y='average_y', color=fill_color, barmode='stack')
    fig.update_layout(title='Average Event Actions')
    return fig
app_layout = app.layout
def update_browser_plot_logic(y_axis, x_axis, fill_color):
    # Sample logic to generate the plot (replace with your actual logic)
    df_browser = pd.read_csv("Browsers1_Oct2.csv")  # Your actual DataFrame
    fig = px.bar(df_browser, x=x_axis, y=y_axis, color=fill_color, barmode='stack')
    fig.update_layout(title='Browsers and Operating Systems')
    return fig

# Export the function to be used in the main file
update_browser_plot = update_browser_plot_logic


# Run the app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
