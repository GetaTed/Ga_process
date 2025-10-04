import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load the data
df_events = pd.read_csv(r'Events_Oct2.csv')
tag_tree = pd.read_excel(r"Mapping_file_070324.xlsx", sheet_name = 1)
# Filter data for PBPK workflow
df_pbpk = df_events[(df_events["Event Category"] == 'pbpk_workflow') & 
                    (df_events["Page title"] != "Integrated Chemical Environment (ICE)") & 
                    (~df_events["Event Label"].isin(["nolabel", "FALSE"]))]

# Initialize the Dash app
app = Dash(__name__)

# App layout
app.layout = html.Div([
    html.H1("PBPK Workflow Visualization"),
    
    # Treemap Section
    html.Div([
        html.H2("PBPK Workflow Treemap"),
        html.Button("Refresh Treemap", id="refresh-treemap", n_clicks=0),
        dcc.Graph(id='treemap-pbpk')
    ]),

    # Bar Chart Section
    html.Div([
        html.H2("PBPK Workflow Bar Chart"),
        html.Button("Refresh Bar Chart", id="refresh-bar", n_clicks=0),
        dcc.Graph(id='bar-chart-pbpk')
    ])
])

# Function to create a treemap figure
def create_treemap(df, title):
    grouped_df = df.groupby(["Event Action", "Event Label"]).agg(sum=('Event count', "sum")).reset_index()
    grouped_df['Label'] = grouped_df['Event Action'] + ' - ' + grouped_df['Event Label']
    
    fig = px.treemap(
        grouped_df,
        path=['Event Action', 'Event Label'],
        values='sum',
        color='sum',
        color_continuous_scale='Spectral',
        title=title
    )
    return fig

# Function to create a bar chart
def create_bar_chart(df):
    # Define a custom color palette
    unique_categories = df["Event Category"].unique()
    color_palette = px.colors.qualitative.Dark24[:len(unique_categories)]
    category_colors = dict(zip(unique_categories, color_palette))
    
    fig = px.bar(
        df,
        x="Event Action",
        y="Event count",
        color="Event Category",
        color_discrete_map=category_colors,
        title="PBPK Workflow - Bar Chart"
    )
    fig.update_layout(
        xaxis_title="Event Action",
        yaxis_title="Event Count",
        showlegend=False
    )
    fig.update_traces(marker_line_width=0.5, marker_line_color="black")
    fig.update_yaxes(title=None)  # Remove title for flipped axes
    return fig

# Callback for updating the treemap
@app.callback(
    Output('treemap-pbpk', 'figure'),
    Input('refresh-treemap', 'n_clicks')
)
def update_pbpk_treemap(n_clicks):
    return create_treemap(df_pbpk, "PBPK Workflow - Treemap Visualization")

# Callback for updating the bar chart
@app.callback(
    Output('bar-chart-pbpk', 'figure'),
    Input('refresh-bar', 'n_clicks')
)
def update_pbpk_bar_chart(n_clicks):
    return create_bar_chart(df_pbpk)


import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Load data
df_events = pd.read_csv(r'Events_Oct2.csv')
#tag_tree = pd.read_csv(r'Tag_Tree.csv')  # Assuming the tag tree data is in a CSV file

# Add Category column by matching Event Labels with the tag tree
df_events['Category'] = tag_tree['Assay_Top_Level'].map(
    dict(zip(tag_tree['Event.Label'], tag_tree['Assay_Top_Level']))
)

# Replace missing values in 'Category' with 'Event.Label'
df_events['Category'] = df_events['Category'].fillna(df_events['Event Label'])

# Convert Event.Label to string
df_events['Event Label'] = df_events['Event Label'].astype(str)

# Summarize total event counts
df_summary = (
    df_events.groupby(['Event Category', 'Event Action'], as_index=False)
    .agg(Total_Events=('Event count', 'sum'))
)

# Initialize Dash app
app = Dash(__name__)

# App layout
app.layout = html.Div([
    html.H1("IVIVE Workflow Visualization"),
    
    # Bar Chart Section
    html.Div([
        html.H2("IVIVE Workflow Bar Chart"),
        html.Button("Refresh Bar Chart", id="refresh-bar-ivive", n_clicks=0),
        dcc.Graph(id='bar-chart-ivive')
    ])
])

# Function to create bar chart
def create_ivive_bar_chart(df):
    # Define a custom color palette
    unique_categories = df['Event Category'].unique()
    color_palette = px.colors.qualitative.Dark24[:len(unique_categories)]
    category_colors = dict(zip(unique_categories, color_palette))
    
    fig = px.bar(
        df,
        x="Event Action",
        y="Total_Events",
        color="Event Category",
        color_discrete_map=category_colors,
        title="IVIVE Workflow - Bar Chart"
    )
    fig.update_layout(
        xaxis_title="Event Action",
        yaxis_title="Total Events",
        showlegend=False,
        barmode="stack"
    )
    fig.update_yaxes(title=None)  # For flipped axes
    return fig

# Callback for updating the bar chart
@app.callback(
    Output('bar-chart-ivive', 'figure'),
    Input('refresh-bar-ivive', 'n_clicks')
)
def update_ivive_bar_chart(n_clicks):
    return create_ivive_bar_chart(df_summary)

# Run the app
if __name__ == "__main__":
    app.run_server(debug=True)

