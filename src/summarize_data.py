"""
BMIF 801 Mini Project
summarize_data.py

Processes, compiles, and summarizes raw surgical annotation data from CSV files
- merging of individual annotation CSV files from a directory into df
- extracting of bounding box coordinates to calculate box widths, heights, and areas
- compiling average bounding box dimensions for surgical instruments
- estimating total time spent on surgical tasks
- saving bounding box summaries and task duration summaries into CSV files

Sohan Sanjeev
20330937
...
"""
import pandas as pd
import os
import ast

# Question 1
def compileAll(data_dir: str):
    """
    Compile data from multiple csv files into a single DataFrame.

    Parameters:
    data_dir (str): The path to the directory containing the csv files.

    Returns:
    data_df (pd.DataFrame): A DataFrame containing all the data from the annotation csv files.
    """
    # iteration thru dir 
    # from https://stackoverflow.com/questions/10377998/how-can-i-iterate-over-files-in-a-given-directory
    data_df = pd.DataFrame()
    files = [os.path.join(data_dir, file) for file in os.listdir(data_dir)]
    df_list = [pd.read_csv(file) for file in files]
    data_df = pd.concat(df_list, ignore_index=True)
    
    return data_df


# Question 2a
def compileBBoxes(data_df: pd.DataFrame):
    """
    Summarize bounding box information from the DataFrame.

    Parameters:
    data_df (pd.DataFrame): The DataFrame containing the original annotation data.

    Returns:
    bbox_data (pd.DataFrame): A DataFrame containing the summarized bounding box information
    with the following columns:
        - class_name
        - width
        - height
        - area

    Notes:
        - Each image may contain more than one bounding box.
        - Each individual bounding box should become its own row.

    """
    data = data_df["Tool bounding box"].apply(ast.literal_eval)
    boxes = [
        {
            "class_name": dic["class"],
            "width": int(dic["xmax"]) - int(dic["xmin"]),
            "height": int(dic["ymax"]) - int(dic["ymin"]),
            "area": (int(dic["xmax"]) - int(dic["xmin"])) * (int(dic["ymax"]) - int(dic["ymin"]))        
        }
        for box_list in data
        for dic in box_list
    ]
    
    bbox_data = pd.DataFrame(boxes)
    return bbox_data


# Question 2b
def calculateAverageDimensions(bbox_data: pd.DataFrame, class_name: str):
    """
    Calculate the average dimensions of the bounding boxes for a given surgical instrument.

    Parameters:
    bbox_data (pd.DataFrame): The DataFrame containing the bounding box data.
    class_name (str): The name of the surgical instrument.

    Returns:
    tuple: A tuple containing the average width, height, and area of the bounding boxes.
        - average_width (float): Average width for the selected tool.
        - average_height (float): Average height for the selected tool.
        - average_area (float): Average area for the selected tool.
    """
    filtered_bbox = bbox_data[bbox_data["class_name"] == class_name]
    average_width = filtered_bbox["width"].mean()
    average_height = filtered_bbox["height"].mean()
    average_area = filtered_bbox["area"].mean()
        
    return (average_width, average_height, average_area)
    
    
# Question 2c
def compileAverageDimensions(bbox_data: pd.DataFrame):
    """
    Compile the average dimensions of the bounding boxes for all surgical instruments.

    Parameters:
    bbox_data (pd.DataFrame): The DataFrame containing the bounding box data.

    Returns:
    summarized_data (pd.DataFrame): A DataFrame containing the average dimensions of the bounding boxes for all instruments.
    This DataFrame should have the following columns:
        - average_width_toolname
        - average_height_toolname
        - average_area_toolname
        **replace toolname with the name of the surgical instruments**
            - ex. average_height_catheter

    Notes:
    - The number of columns should be 3 times the number of instruments
    """
    averages = bbox_data.groupby("class_name")[["width", "height", "area"]].mean()
    # flatten grouped DataFrame into single-row dictionary
    summary_dict = {
        f"average_{metric}_{tool}": value
        for tool, row in averages.iterrows()
        for metric, value in row.items()
    }
    
    summarized_data = pd.DataFrame([summary_dict])
    return summarized_data


# Question 3a
def calculateTimeSpent(data_df: pd.DataFrame, task_name: str, frame_rate=10.0):
    """
    Calculate the total time spent on a given task.

    Parameters:
    data_df (pd.DataFrame): The DataFrame containing the original annotations data.
    task_name (str): The name of the task to summarize
    frame_rate (float): The frame rate of the video in frames per second (default is 10.0)

    Returns:
    total_time_spent (float): The total time spent on the task in seconds.

    """
    # count number of frames associated with a task, divide by frame rate
    task_rows = data_df[data_df["Overall Task"] == task_name]
    total_frames = len(task_rows)
    total_time_spent = total_frames / frame_rate
    
    return total_time_spent

    
# Question 3b
def compileTimeSpent(data_df, frame_rate=10.0):
    """
    Compile the total time spent on each task.

    Parameters:
    data_df (pd.DataFrame): The DataFrame containing the original annotations data.
    frame_rate (float): The frame rate of the video in frames per second (default is 10.0)

    Returns:
    summarized_data (pd.DataFrame): A DataFrame containing the average time spent on each task.
    This DataFrame should have the columns:
        - average_time_taskname
        **replace taskname with the name of the surgical instruments**
            - ex. average_time_insert_guidewire

    Notes:
    -   The number of columns should be the same as the number of unique tasks
    """
    tasks = data_df["Overall Task"].unique()
    
    tasks_dfs = [
            {
                f"average_time_{taskname}": calculateTimeSpent(data_df, taskname)
                for taskname in tasks
            }
        ]
    
    summarized_data = pd.DataFrame(tasks_dfs)
    return summarized_data


# Question 4
def main():
    """
    Creates csvs for an overall summary of annotation file data,
    summary of bbox dimensions for all tools used, and a summary of
    time taken for tasks.
    """
    data_dir = "data/raw/"
    data = compileAll(data_dir)
    data.to_csv("data/processed/summary_all.csv", index=False)
    bbox = compileBBoxes(data)
    avg_dimensions = compileAverageDimensions(bbox)
    avg_dimensions.to_csv("data/processed/bbox_summary_all.csv", index=False)
    time_for_tasks = compileTimeSpent(data)
    time_for_tasks.to_csv("data/processed/task_summary_all.csv", index=False)


if __name__ == "__main__":
    main()