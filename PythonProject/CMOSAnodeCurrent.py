import pandas as pd
import numpy as np
import os

class CMOSAnodeCurrent:
    def __init__(self, run_id, depop_splits=2, chunk_params=[7, 7, 28]):
        self.run_id = run_id
        self.depop_splits = depop_splits  # Number of vertical slices (e.g., 4)
        self.chunk_start, self.chunk_length, self.step = chunk_params

        self.base_path = fr"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1\{run_id}"
        self.depop_file = os.path.join(self.base_path, "DepopCell.csv")
        self.depop_map = pd.read_csv(self.depop_file, header=None)
        self.total_columns = self.depop_map.shape[1]
        self.slice_width = self.total_columns // self.depop_splits

    def _get_depop_region_slice(self, file_index):
        slice_start = (file_index % self.depop_splits) * self.slice_width
        slice_end = slice_start + self.slice_width
        return slice(slice_start, slice_end)

    def _find_data_file(self, folder_path):
        files = os.listdir(folder_path)
        for file in files:
            parts = file.split("_")
            if "Current" in parts and file.endswith(".csv"):
                return os.path.join(folder_path, file)
        raise FileNotFoundError("Matching current CSV file not found")

    def generate_selected_groups(self, df):
        max_group = df["Group"].max()
        selected = []
        current = self.chunk_start
        while current + self.chunk_length - 1 <= max_group:
            selected.extend(range(current, current + self.chunk_length))
            current += self.step
        return selected

    def compute_scaling_factors(self, selected_groups, depop_region):
        scaling = {}
        for group in selected_groups:
            row = group * 8
            values = depop_region.iloc[row, :].values
            zero_count = np.count_nonzero(values == 0)
            scale = self.slice_width / zero_count if zero_count > 0 else 1
            scaling[group] = scale
        return scaling

    def adjust_current(self, scaling_factors, filtered_df):
        def apply_scale(row):
            return row["AnodeCurrent(uA)"] * scaling_factors.get(row["Group"], 1)
        filtered_df["AdjustedAnodeCurrent(uA)"] = filtered_df.apply(apply_scale, axis=1)
        return filtered_df

    def process_all(self):
        for folder_name in os.listdir(self.base_path):
            if folder_name.isdigit():
                folder_index = int(folder_name)
                folder_path = os.path.join(self.base_path, folder_name)
                try:
                    data_file = self._find_data_file(folder_path)
                    df = pd.read_csv(data_file)

                    depop_slice = self._get_depop_region_slice(folder_index)
                    depop_region = self.depop_map.iloc[:, depop_slice]

                    selected_groups = self.generate_selected_groups(df)
                    filtered_df = df[df["Group"].isin(selected_groups)].copy()

                    scaling_factors = self.compute_scaling_factors(selected_groups, depop_region)
                    adjusted_df = self.adjust_current(scaling_factors, filtered_df.copy())

                    adjusted_csv_path = os.path.splitext(data_file)[0] + "_Adjusted.csv"
                    adjusted_df.to_csv(adjusted_csv_path, index=False)

                    nonzero_df = adjusted_df[adjusted_df["AdjustedAnodeCurrent(uA)"] != 0]
                    average_df = (
                        nonzero_df.groupby("RelativeMilliseconds", as_index=False)["AdjustedAnodeCurrent(uA)"].mean()
                    )
                    min_time = average_df["RelativeMilliseconds"].min()
                    average_df["RelativeMilliseconds"] -= min_time

                    region_str = f"{depop_slice.start}_{depop_slice.stop}"
                    avg_output_path = os.path.join(
                        self.base_path,
                        f"Average_Adjusted_AnodeCurrent_by_Time_{folder_name}_{region_str}.csv"
                    )
                    average_df.to_csv(avg_output_path, index=False)

                    print(f"Processed folder: {folder_name}")
                    print(f"Saved adjusted current to: {adjusted_csv_path}")
                    print(f"Saved average current to: {avg_output_path}\n")

                except Exception as e:
                    print(f"Skipping folder {folder_name} due to error: {e}\n")

# Example usage:
# analyzer = CMOSAnodeCurrent("CP_35196", depop_splits=4, chunk_params=[7, 7, 28])
# analyzer.process_all()