import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.pyplot import title
import numpy as np

#filename = r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\CP_34034\0"
# Load the CSV file
df = pd.read_csv(r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\CP_35211\37C_allon\CP_35211_0.850.05afterESV28reversecleaning\0\CP_35211_Current_0.csv")  # Replace with the actual path

depop_map = pd.read_csv(r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\CP_35211\DepopCell.csv", header=None)
depop_region = depop_map.iloc[:, 0:2000].copy()

# Filter the dataframe by group range
chunk_start = 0
chunk_length = 250
step = 1
max_group = df["Group"].max()

# Generate list of all group values we want
selected_groups = []
current = chunk_start
while current + chunk_length - 1 <= max_group:
    selected_groups.extend(range(current, current + chunk_length))
    current += step

# Now filter the dataframe using this group list
filtered_df = df[df["Group"].isin(selected_groups)].copy()
filtered_df.to_csv(r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\CP_35211\Temp\allonTempfiltered.csv")

#print(filtered_df)
selected_groups = []
current = chunk_start
while current + chunk_length - 1 <= max_group:
    selected_groups.extend(range(current, current + chunk_length))
    current += step






#adjusting anode current based on depop map
scaling_factors = {}
for group in selected_groups:
    # Each group corresponds to 8 rows
    target_row = group * 8
    values = depop_region.iloc[target_row, :].values  # 1D array of 2000 elements
    zero_count = np.count_nonzero(values == 0)
    scale = 2000 / zero_count if zero_count > 0 else 1

    scaling_factors[group] = scale

# Apply scaling to AnodeCurrent(uA)
def adjust_current(row):
    group = row["Group"]
    scale = scaling_factors.get(group, 1)  # default to 1 if group not found
    return row["AnodeCurrent(uA)"] * scale


# Create new column with adjusted current
filtered_df["AdjustedAnodeCurrent(uA)"] = filtered_df.apply(adjust_current, axis=1)

# Resulting dataframe
adjusted_df = filtered_df.copy()

adjusted_df.to_csv(r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\CP_35211\Temp\allongroupCurrentAdjusted.csv")

# Exclude rows where AdjustedAnodeCurrent is zero
nonzero_df = adjusted_df[
    (adjusted_df["AdjustedAnodeCurrent(uA)"] != 0) &
    (adjusted_df["AdjustedAnodeCurrent(uA)"] <= 5)
]

# Group by RelativeMilliseconds and calculate the average of the adjusted current
average_df = (
    nonzero_df
    .groupby("RelativeMilliseconds", as_index=False)["AdjustedAnodeCurrent(uA)"]
    .mean()
)
min_time = average_df["RelativeMilliseconds"].min()
average_df["RelativeMilliseconds"] = average_df["RelativeMilliseconds"] - min_time
# Save to CSV
output_path = r"C:\Users\twu\Desktop\data\CP_35211\Average_Adjusted_AnodeCurrent_by_Time.csv"
average_df.to_csv(output_path, index=False)

#calculate the average current of the adjusted_df











#plottings
# Get unique groups and assign colors
unique_groups = sorted(filtered_df["Group"].unique())
palette = sns.color_palette("hsv", len(unique_groups))

# Plotting
plt.figure(figsize=(12, 6))
for i, group in enumerate(unique_groups):
    group_data = filtered_df[filtered_df["Group"] == group]
    adjusted_time = group_data["RelativeMilliseconds"] - group_data["RelativeMilliseconds"].min()
    plt.plot(adjusted_time, group_data["AnodeCurrent(uA)"], label=f'Group {group}', color=palette[i])

plt.xlabel("Time (ms)")
plt.ylabel("Anode Current (uA)")
plt.title(f"Anode Current vs Time for Groups")
plt.legend(title="Groups", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True)
plt.tight_layout()
plt.savefig(f"Anode Current vs Time for Groups")  # Save the plot before showing it
plt.show()