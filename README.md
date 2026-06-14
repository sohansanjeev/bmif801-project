# BMIF 801 — Mini Project: Surgical Skill Assessment via Video Annotation Analysis

Analyzes surgical video annotations to quantify differences between **novice** and **expert** performance during ultrasound-guided central line insertion. The project processes bounding box annotations and task timing data to produce summary statistics, visualizations, and statistical significance tests.

## Project Overview

Surgical videos from two skill levels are annotated frame-by-frame:

- **MS** — Novice (medical students)
- **AN** — Expert (anesthesiologists)

Each frame records the surgical instruments present (via bounding boxes) and the current overall task. This project compiles that data, computes average tool dimensions and task durations per video, then compares novice vs. expert metrics using independent t-tests.

> **Note:** The raw annotation CSV files in `data/raw/` are the source data for this analysis.
> If they are missing, download the full dataset from Google Drive:
> [Download Data](https://drive.google.com/file/d/13qATRkFt2-W5yQe7l-vswA12UgUSH133/view?usp=drive_link)
> and extract the contents into `data/raw/`.

## Repository Structure

```
mini-proj/
├── src/                         # Source code
│   ├── __init__.py
│   ├── data_analysis.py         # Main pipeline: summary CSV, plots, t-tests
│   ├── summarize_data.py        # Data compilation, bounding box & time processing
│   └── plotting_utils.py        # Plotting: scatter plots, bar charts, axis helpers
├── data/
│   ├── raw/                     # 86 individual annotation CSV files (input)
│   └── processed/               # Generated summary CSVs (gitignored)
├── outputs/                     # Generated plots & text results (gitignored)
├── .gitignore
├── requirements.txt
└── README.md
```

## What Each Script Does

### `src/summarize_data.py` — Data Processing

| Function                                            | Purpose                                                                                     |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `compileAll(data_dir)`                              | Merges all annotation CSVs from a directory into a single DataFrame                         |
| `compileBBoxes(data_df)`                            | Extracts bounding box coordinates (width, height, area) from the `Tool bounding box` column |
| `calculateAverageDimensions(bbox_data, class_name)` | Calculates average width, height, and area for a specific tool                              |
| `compileAverageDimensions(bbox_data)`               | Compiles average dimensions for all tools into a one-row DataFrame                          |
| `calculateTimeSpent(data_df, task_name)`            | Counts frames per task and divides by frame rate (10 fps) to get seconds                    |
| `compileTimeSpent(data_df)`                         | Compiles total time spent on each task into a one-row DataFrame                             |

### `src/plotting_utils.py` — Visualization

| Function                          | Purpose                                                                    |
| --------------------------------- | -------------------------------------------------------------------------- |
| `get_min_max(bbox_df, dimension)` | Computes consistent axis limits across datasets for fair comparison        |
| `plot_height_vs_width(bbox_data)` | Scatter plot of average bounding box height vs. width, color-coded by tool |
| `plot_task_time_bar(task_data)`   | Bar chart of average time spent per surgical task                          |
| `create_plot(...)`                | Applies common axis labels, limits, legend, and displays the plot          |

### `src/data_analysis.py` — Main Pipeline

| Function                                   | Purpose                                                                                                                          |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| `summarized_into_csv(data_path, csv_path)` | Groups raw data by video ID; adds skill level, recording time, average tool dimensions, and task times into a single summary CSV |
| `plot_novice_and_expert(csv_file)`         | Generates side-by-side scatter and bar plots for novices vs. experts with consistent axis scales                                 |
| `t_tests(csv_file)`                        | Runs independent t-tests on all metrics; reports significantly lower/higher values for novices vs. experts                       |

## Pipeline Diagram

```
Annotation CSVs (data/raw/)
        │
        ▼
  compileAll()          ──►  summary_all.csv
        │
        ├── compileBBoxes() ──► compileAverageDimensions() ──►  bbox_summary_all.csv
        │
        └── compileTimeSpent()                              ──►  task_summary_all.csv
        │
        ▼
  summarized_into_csv()  ──►  data_summary.csv
        │
        ├── plot_novice_and_expert()  ──►  height_vs_width.png, total_time_spent.png
        │
        └── t_tests()                 ──►  significance_summary.txt
```

## Setup & Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Run the full analysis pipeline
python src/data_analysis.py

# Or run individual modules
python -m src.summarize_data    # Generate intermediate CSVs
python -m src.plotting_utils     # Generate default plots
```

### Outputs

After running `data_analysis.py`:

| File                               | Description                                                        |
| ---------------------------------- | ------------------------------------------------------------------ |
| `data/processed/data_summary.csv`  | Per-video summary of skill level, tool dimensions, and task times  |
| `outputs/height_vs_width.png`      | Scatter plot of tool bounding box dimensions (novice + expert)     |
| `outputs/total_time_spent.png`     | Bar chart of average task durations (novice + expert)              |
| `outputs/significance_summary.txt` | Results of independent t-tests comparing novice vs. expert metrics |

## Dependencies

- Python 3.10+
- pandas
- scipy (independent t-tests)
- matplotlib (plots)
