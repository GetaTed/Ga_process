import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display

# Sample dataframes for demonstration (replace these with your actual data)
df1 = pd.DataFrame({
    'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May'],
    'Users': [100, 150, 130, 170, 160]
})

df2 = pd.DataFrame({
    'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May'],
    'Users': [90, 140, 120, 180, 150]
})

# Function to plot data
def plot_line(df1, df2, x_column, y_column, page):
    plt.figure(figsize=(10, 6))

    # Plot for the first dataframe
    plt.plot(df1[x_column], df1[y_column], marker='o', label=f'UA: {y_column}', linestyle='-')

    # Plot for the second dataframe
    plt.plot(df2[x_column], df2[y_column], marker='o', label=f'GA4: {y_column}', linestyle='--')

    # Adding title and labels
    plt.title(f'Monthly Users of {page}')
    plt.xlabel(x_column)
    plt.ylabel(y_column)
    plt.legend()

    # Show grid
    plt.grid(True)

    # Display plot
    plt.show()

# Widgets for interactive input
x_column_widget = widgets.Dropdown(
    options=df1.columns,
    value='Month',
    description='X-axis:'
)

y_column_widget = widgets.Dropdown(
    options=['Users'],
    value='Users',
    description='Y-axis:'
)

page_widget = widgets.Text(
    value='Home',
    description='Page:'
)

# Button to update the plot
plot_button = widgets.Button(description="Plot")

# Function to update the plot when button is clicked
def on_plot_button_clicked(b):
    plot_line(df1, df2, x_column_widget.value, y_column_widget.value, page_widget.value)

plot_button.on_click(on_plot_button_clicked)

# Display widgets and button
display(x_column_widget, y_column_widget, page_widget, plot_button)
