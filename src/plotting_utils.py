"""
BMIF 801 Mini Project
plotting_utils.py

Provides helper functions and plotting utilities to visualize surgical 
tool bounding box dimensions and task durations
- consistent axis limits calculation across different datasets to assist with plot comparisons
- scatter plot generation comparing average bounding box heights and widths
- bar charts generation showing average time spent on various surgical tasks
- main execution function to generate these plots from summarized data files

Sohan Sanjeev
20330937
...
"""

import pandas as pd
import matplotlib.pyplot as plt

# Helper functions for plotting and data analysis
def get_min_max(bbox_df : pd.DataFrame, dimension="width"):
    """
    Helper function to get the minimum and maximum values of a given dimension in the bounding box DataFrame.

    Parameters:
    bbox_df (pd.DataFrame): The DataFrame containing the bounding box data.
    dimension (str): The dimension to get the min and max values for (e.g., 'width', 'height').

    Returns:
    tuple: A tuple containing the minimum and maximum values for the specified dimension/columns

    Notes:
        - This function is useful for setting axis limits.
    """
    values = []
    for col in bbox_df.columns:
        if dimension in col:
            values += [bbox_df[col][i] for i in bbox_df.index]
    xmin = max(0, min(values) - 10)
    xmax = max(values) + 10
    return xmin, xmax


def getClassNames(bbox_df : pd.DataFrame, dimension='width'):
    """
    Helper function to get the unique class names from the bounding box DataFrame.

    Parameters:
    bbox_df (pd.DataFrame): The DataFrame containing the bounding box data.
    dimension (str): The dimension to filter the class names by (e.g., 'width', 'height').

    Example:
        - "width" can be used to find tool names from average_width_toolname columns

    Returns:
    class_names (list): A sorted list of unique class names.
    """
    class_names = bbox_df[dimension].unique()
    return sorted(class_names)

def create_plot(title : str, xlabel : str, ylabel : str, xlim : tuple=None, 
                ylim : tuple=None, legend_location : str=None):
    """
    Helper function to apply common axis configurations and display the plot.


    Args:
        title (str)
        xlabel (str) 
        ylabel (str) 
        xlim (tuple, optional): Defaults to None.
        ylim (tuple, optional): Defaults to None.
        legend_location (str, optional): Location of legend. Defaults to None.
    """
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    
    if xlim is not None:
        plt.xlim(xlim)
    if ylim is not None:
        plt.ylim(ylim)
    if legend_location is not None:
        plt.legend(loc=legend_location)
    
    plt.tight_layout()    
    plt.show()

# Question 5
def plot_height_vs_width(bbox_data : pd.DataFrame, xlim : tuple=None, ylim : tuple=None, title : str=None):
    """
    Create a scatter plot of the height and width of the bounding boxes, color-coded by tool name.

    Parameters:
    bbox_data (pd.DataFrame): The DataFrame containing the bounding box data.
    xlim (tuple, optional): Limits for the x-axis. Default is None.
    ylim (tuple, optional): Limits for the y-axis. Default is None.
        **if no axis limits are provided, compute from bbox_data using helper function**
    title (str, optional): Extra title text to add to the plot. Default is None.

    Returns:
    None
    """
    # clear grid
    plt.clf()
    
    xlim = xlim if xlim is not None else get_min_max(bbox_data, "width")
    ylim = ylim if ylim is not None else get_min_max(bbox_data, "height")
    
    tools = sorted([column.replace("average_width_", "") 
             for column in bbox_data.columns 
             if column.startswith("average_width")])
    
    for tool in tools:
        x_column = f"average_width_{tool}"
        y_column = f"average_height_{tool}"
        
        if x_column in bbox_data.columns and y_column in bbox_data.columns:
            plt.scatter(
                bbox_data[x_column],
                bbox_data[y_column],
                # automatically color codes each tool
                label=tool
                )
            
    title = title if title is not None else "Average bounding box dimensions"
    
    create_plot(
        title=title, 
        xlabel="Average width (pixels)", 
        ylabel="Average height (pixels)", 
        xlim=xlim, 
        ylim=ylim, 
        legend_location="upper left"
    )
    

# Question 6
def plot_task_time_bar(task_data : pd.DataFrame, ylim : tuple=None, title : str=None):
    """
    Create a bar plot of the average amount of time spent on each task.

    Parameters:
    task_data (pd.DataFrame): The DataFrame containing the task data.
    xlim (tuple, optional): Limits for the x-axis. Default is None.
    ylim (tuple, optional): Limits for the y-axis. Default is None.
        **if no axis limits are provided, compute from task_data using helper function**
    title (str, optional): Extra title text to add to the plot. Default is None.

    Returns:
    None
    """
    # clear grid
    plt.clf()
    
    # Isolate only the specific columns that hold task duration averages
    time_cols = [col for col in task_data.columns if col.startswith("average_time_")]
    tools = sorted([col.replace("average_time_", "") for col in time_cols])


    ylim = ylim if ylim is not None else get_min_max(task_data, "average_time")
        
    for tool in tools:
        time_column = f"average_time_{tool}"
        
        if time_column in task_data.columns:
            plt.bar(
                tool,
                task_data[time_column].mean(),
                label=tool
                )
            
    title = title if title is not None else "Average time spent"
    plt.xticks(rotation=45, ha="right")
    
    create_plot(
        title=title, 
        xlabel="Task name", 
        ylabel="Average time spent (s)", 
        ylim=ylim
    )


# Question 7
def main():
    """
    Creates a scatter and bar plot for average dimensions for tools
    and average times for tasks respectively.
    """
    bbox_path = "data/processed/bbox_summary_all.csv"
    task_path = "data/processed/task_summary_all.csv"
    
    bbox_df = pd.read_csv(bbox_path)
    plot_height_vs_width(bbox_df)
    
    task_df = pd.read_csv(task_path)
    plot_task_time_bar(task_df)


if __name__ == "__main__":
    main()