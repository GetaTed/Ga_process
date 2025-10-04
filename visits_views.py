import pandas as pd
import re
from dash import Dash, dcc, html, Output, Input
import plotly.graph_objects as go

# Preprocessing function
def process_visits_data(visits):
    # Filter out rows where "Page location" contains "test", "dev", or "dv" (case insensitive)
    visits_production = visits[~visits['Page location'].str.contains('test|dev|dv', case=False)]

    # Round "Average engagement time per session" to 0 decimal places
    visits_production['Average engagement time per session'] = visits_production['Average engagement time per session'].round(0)

    # Rename columns
    visits_production.columns = [
        "Page.path", "Page", "Users", "New Users", "Pageviews", 
        "Avg. Time on Page (s)", "Views per active user", "Bounce Rate (%)", "Engaged sessions per active user"
    ]

    # Dictionary of phrases to replace in "Page" and "Page.path"
    phrases_to_fix_v = {
        "index.html#!search": "Search",
        "updates&section=news": "News",
        "index.html": "Home Page",
        "search": "Search",
        "tools": "Tools",
        "datasetdescription": "Data Sets",
        "Data Sets).": "Data Sets",
        "updates": "Updates",
        "about": "About",
        "userguides": "User Guides",
        "USERGUIDES": "User Guides",
        "/USERGUIDES": "User Guides",
        "chemicalquicklists": "Chemical Quick Lists",
        "ChemicalQuickLists": "Chemical Quick Lists",
        "index.php": "Home Page",
        "faq": "FAQ",
        "contactus": "Contact ICE",
        "pubandpres": "Publications and Presentations",
        "api": "Rest API",
        "icevideos": "ICE Videos",
        "ICEVIDEOS": "ICE Videos",
        "troubleshooting": "Troubleshooting",
        "index.html#!refchemlist": "Chemical Quick Lists",
        "DATASETDESCRIPTION": "Data Sets",
        "News?section=News": "News",
        "#!Help Contents": "User Guides",
        "news": "News"
    }

    # Escape special characters in dictionary keys
    phrases_to_fix_v_escaped = {re.escape(k): v for k, v in phrases_to_fix_v.items()}

    # Replace phrases in "Page" and "Page.path" columns
    for col in ['Page', 'Page.path']:
        visits_production[col] = visits_production[col].replace(phrases_to_fix_v_escaped, regex=True)

    # Remove parentheses from "Page"
    visits_production['Page'] = visits_production['Page'].astype(str)
    visits_production['Page'] = visits_production['Page'].str.replace(r"[()]", "", regex=True)

    # Convert "Avg. Time on Page (s)" to float (seconds)
    visits_production['Avg. Time on Page (s)'] = visits_production['Avg. Time on Page (s)'].astype(float)

    # Remove unwanted pages
    unwanted_pages = ["hudson", "dsid_database", "logon.htm", "offline-stub.html"]
    visits_production = visits_production[~visits_production['Page'].isin(unwanted_pages)]

    # Clean up "Page.path" by removing trailing and leading slashes
    visits_production['Page.path'] = visits_production['Page.path'].str.replace(r"/$", "Home Page", regex=True)
    visits_production['Page.path'] = visits_production['Page.path'].str.replace(r"^/", "", regex=True)

    # Round numeric columns
    visits_production['Bounce Rate (%)'] = visits_production['Bounce Rate (%)'].round(2)
    visits_production['Views per active user'] = visits_production['Views per active user'].round(0)

    # Summarize numeric columns by "Page.path"
    visits_production2 = visits_production.groupby('Page.path').agg({col: 'sum' for col in visits_production.select_dtypes(include='number').columns})

    # Modify "Page.path" column to clean URLs
    visits_production2['Page.path'] = visits_production2.index.to_series().apply(
        lambda x: re.search(r'(?<=https://ice.ntp.niehs.nih.gov/)[^?]*', x).group(0) 
        if re.search(r'https://ice.ntp.niehs.nih.gov/', x) else "Home Page"
    )

    # Replace patterns in "Page.path"
    visits_production2['Page.path'] = visits_production2['Page.path'].replace({
        "tool=curvesurfer": "Tools",
        "#!Help Contents": "User Guides",
        "news": "News"
    }, regex=True)

    # Remove unnecessary rows and sort by "Users"
    unwanted_pages2 = ["robots.txt", "sitemap.xml", "offline-stub.html", "w_5n6wlpcvxr.html", "#!help contents"]
    visits_production2 = visits_production2[~visits_production2['Page.path'].isin(unwanted_pages2)]
    visits_production2 = visits_production2.sort_values(by='Users', ascending=False)

    # Reset index and finalize the result
    visits_production3 = visits_production2.reset_index(drop=True)
    visits_production3 = visits_production3.groupby("Page.path").sum().reset_index().sort_values(by="Users", ascending=False)
    
    return visits_production3

# Load data and preprocess
# visits = pd.read_csv(r"Visits_Oct2.csv")
visits = pd.read_csv(r"Visits_unsampled_Nov2.csv")
df = process_visits_data(visits)

# Initialize the Dash app
app = Dash(__name__)

# Define the layout
app.layout = html.Div([
    html.Label("X-axis:"),
    dcc.Dropdown(
        id='x-axis-dropdown',
        options=[{'label': col, 'value': col} for col in df.columns],
        value='Page.path'  # Default value
    ),
    html.Label("Y-axis:"),
    dcc.Dropdown(
        id='y-axis-dropdown',
        options=[{'label': col, 'value': col} for col in df.columns if col != 'Category'],
        value=['Users', 'Pageviews'],  # Default values
        multi=True
    ),
    html.Button('Update Plot', id='update-button', n_clicks=0),
    dcc.Graph(id='bar-plot')
])

# Define the callback to update the plot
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
app_layout = app.layout
# Run the app
if __name__ == '__main__':
    app.run_server(debug=True)
