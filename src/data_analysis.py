"""
BMIF 801 Mini Project
data_analysis.py

Uses utilities from summarize_data and plotting_utils to conduct an analysis
on video data from novice and expert medical procedures

Sohan Sanjeev
20330937
...
"""
import sys
from pathlib import Path

# Add project root to path so src package is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import plotting_utils
import summarize_data
import pandas as pd
from scipy import stats

def summarized_into_csv(data_path : str, csv_path : str):
    """
        Creates a new csv at (csv_path) that summarizes data by video ID. Contains the following:
        Video ID
        Skill_level (novice or expert)
        Total recording time (s)
        Frame rate (frames/s)
        Average_width_toolname
        ''_height_''
        ''_area_''
        Total_time_taskname

    Args:
        data_path (str): file location of annotation files
        csv_path (str): output location of csv
    """
    df = summarize_data.compileAll(data_path)
    # gets prefix of filename without xxxx.jpg
    df["FileName"] = df["FileName"].str[:20]
    groups = df.groupby("FileName")
    dict_list = [{
            "Video ID": str(name),
            "Skill_level": ("novice" if str(name)[:2] == "MS" else "expert"),
            "Total recording time": group["Time Recorded"].iloc[-1],
            "Frame rate": 10
        }
           for name, group in groups
    ]
    toolnames_and_times = [
        (
            # bbox dimensions from bbox data
            summarize_data.compileAverageDimensions(summarize_data.compileBBoxes(group)), 
            summarize_data.compileTimeSpent(group) # times
        )
        for name, group in groups
    ]
    average_toolnames_list, total_times_list = map(list, zip(*toolnames_and_times))
    
    
    final_df = pd.concat((pd.DataFrame(dict_list), #info 
                          (pd.concat(average_toolnames_list, ignore_index=True)), # tools
                          (pd.concat(total_times_list, ignore_index=True)) # times
                          ), axis=1)
    cols = [col for col in final_df.columns]
    time_cols = [col for col in cols if "time" in col]
    final_df[time_cols] = final_df[time_cols].fillna(0) # filling in NaNs with 0s for times
    final_df.to_csv(csv_path, index=False)
    
def plot_novice_and_expert(csv_file : str):
    """
    Creates plots comparing values for novice/expert data (bbox dimensions
    and task times). Scales of axes remain consistent.

    Args:
        csv_file (str): location of csv
    """
    df = pd.read_csv(csv_file)
    
    # global xlim and ylim(s) to make plot scales consistent
    xlim = plotting_utils.get_min_max(df, "width")
    ylim = plotting_utils.get_min_max(df, "height")
    
    # get max of means, not of individual raw values
    time_cols = [col for col in df.columns if col.startswith("average_time_")]
    global_max_mean = df[time_cols].mean().max()
    # extra padding
    ylim_bar = (0, global_max_mean * 1.2)
    
    groups = df.groupby("Skill_level")
    
    for name, group in groups:
        plotting_utils.plot_height_vs_width(group, 
                                            xlim=xlim,
                                            ylim=ylim,
                                            title=f"Average bounding box dimensions: {name.capitalize()}")
        plotting_utils.plot_task_time_bar(group, 
                                          ylim=ylim_bar,
                                          title=f"Average time spent: {name.capitalize()}")
    
def t_tests(csv_file : str):
    """
    Conducts t-tests to determine significant differences between novice values
    and expert values. Saves results in text file.

    Args:
        csv_file (str): _description_
    """
    df = pd.read_csv(csv_file)
    cols = [col for col in df.columns if col not in 
            ["Unnamed: 0", "Video ID", "Skill_level", "Frame rate", "Total recording time"]]
    
    expert_df = df[df["Skill_level"] == "expert"]
    novice_df = df[df["Skill_level"] == "novice"]
    expert_means = expert_df[cols].mean()
    novice_means = novice_df[cols].mean()
    
    t_tests = {}
    
    for col in cols:
        expert_data = expert_df[col].dropna()
        novice_data = novice_df[col].dropna()
        
        t, p = list(stats.ttest_ind(novice_data, expert_data))
        
        # p < 0.05 means significant
        if p < 0.05:
            if novice_means[col] < expert_means[col]:
                t_tests[col] = (p, 0) # novice_mean lower than expert mean
            else:
                t_tests[col] = (p, 1) # opposite
    
    # writing significantly lower and higher values
    output = ""
    output += ("The following metrics had significantly lower values for novices than experts:\n")
    for key, values in t_tests.items():
        if values[1] == 0:
            output += (f"\t{key} ({values[0]})\n")
            
    output += ("The following metrics had significantly higher values for novices than experts:\n")
    for key, values in t_tests.items():
        if values[1] == 1:
            output += (f"\t{key} ({values[0]})\n")
            
    output_dir = Path(__file__).resolve().parent.parent / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(output_dir / "significance_summary.txt", "w") as file:
        file.write(output)
    
    print(output)
    
def main():
    """
    Creates a summary of the video data by video ID, plots differences between
    novice and expert videos, and reports significant differences between novice
    and expert data.
    """
    data_dir = "data/raw/"
    csv_path = "data/processed/data_summary.csv"
    summarized_into_csv(data_dir, csv_path)
    plot_novice_and_expert(csv_path)
    t_tests(csv_path)


if __name__ == "__main__":
    main()




