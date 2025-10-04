import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load the data
df_browser = pd.read_csv(r"Browsers1_Oct2.csv")

# Get the columns of the DataFrame dynamically
numerical_columns = df_browser.select_dtypes(include='number').columns.tolist()
categorical_columns = df_browser.select_dtypes(exclude='number').columns.tolist()

# Initialize the Dash app
app = Dash(__name__)

app.layout = html.Div([
    html.H1("Interactive Bar Plot - Browsers and Operating Systems"),
    
    html.Label("Select Y-axis (Numerical):"),
    dcc.Dropdown(
        id='y-axis-dropdown',
        options=[{'label': col, 'value': col} for col in numerical_columns],
        value=numerical_columns[0],  # Default value
        clearable=False
    ),
    
    html.Label("Select X-axis (Categorical):"),
    dcc.Dropdown(
        id='x-axis-dropdown',
        options=[{'label': col, 'value': col} for col in categorical_columns],
        value=categorical_columns[0],  # Default value
        clearable=False
    ),
    
    html.Label("Select Fill Color (Categorical):"),
    dcc.Dropdown(
        id='fill-dropdown',
        options=[{'label': col, 'value': col} for col in categorical_columns],
        value=categorical_columns[0],  # Default value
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
    # Create stacked bar plot
    fig = px.bar(df_browser, x=x_axis, y=y_axis, color=fill_color, barmode='stack')
    fig.update_layout(title='Browsers and Operating Systems')
    return fig

# Run the app on a local server
if __name__ == '__main__':
    app.run_server(debug=True)
