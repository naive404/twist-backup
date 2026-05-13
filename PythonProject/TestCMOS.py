import pandas as pd
import numpy as np
import os
from collections import defaultdict

class CMOSCurrent:
    def __init__(self, run_id, pattern = "allon", adjust=False):
        self.run_id = run_id
        self.pattern = pattern.lower()
        self.adjust = adjust
        self.base_path = os.path.join(r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1", run_id)
        self.voltage_map = pd.read_csv(os.path.join(self.base_path, "voltage_map.csv"), header=None)
        self.depop_map = pd.read_csv(os.path.join(self.base_path, "DepopCell.csv"), header=None)
        self.folder_mapping = self._generate_folder_mapping()

    def _generate_folder_mapping(self):
        """Map each unique (AnodeVoltage, CathodeVoltage) pair to folder index."""
        pair_to_folder = {}
        folder_map = defaultdict(list)
        folder_index = 0

        for idx, row in self.voltage_map.iterrows():
            pair = (row[0], row[1])
            if pair not in pair_to_folder:
                pair_to_folder[pair] = folder_index
                folder_index += 1
            folder_map[pair_to_folder[pair]].append(idx)

        return folder_map  # {folder_idx: [row indices in voltage_map]}

    def _group_ranges_by_pattern(self):
        """Generate group numbers according to the pattern."""
        valid_groups = []
        chunk_size = 28
        max_group = 249

        for i in range(0, max_group + 1, chunk_size):
            base = i
            if self.pattern == "checker":
                groups = list(range(base + 0, min(base + 7, max_group + 1)))
            elif self.pattern == "allon":
                groups = list(range(base + 7, min(base + 14, max_group + 1)))
            elif self.pattern == "alloff":
                groups = list(range(base + 14, min(base + 21, max_group + 1)))
            elif self.pattern == "2by4":
                groups = list(range(base + 21, min(base + 28, max_group + 1)))
            else:
                raise ValueError(f"Unknown pattern: {self.pattern}")

            valid_groups.extend(groups)

        return valid_groups

    def _find_data_file(self, folder_path):
        files = os.listdir(folder_path)
        for file in files:
            if "Current" in file and file.endswith(".csv"):
                return os.path.join(folder_path, file)
        raise FileNotFoundError(f"No current file found in {folder_path}")

    def _adjust_current(self, df):
        def apply_scale(row):
            group = row["Group"]
            row_index = group * 8
            if row_index >= self.depop_map.shape[0]:
                return row["AnodeCurrent(uA)"]
            values = self.depop_map.iloc[row_index, :].values
            zero_count = np.count_nonzero(values == 0)
            scale = 2000 / zero_count if zero_count > 0 else 1
            original = row["AnodeCurrent(uA)"]
            adjusted = original * scale
            return min(adjusted, 2 * original)  # cap at 2x original

        df["AdjustedAnodeCurrent(uA)"] = df.apply(apply_scale, axis=1)
        return df

    def process(self):
        # Check deblock_sections.csv must contain exactly one row
        deblock_path = os.path.join(self.base_path, "deblock_sections.csv")
        if os.path.exists(deblock_path):
            deblock_df = pd.read_csv(deblock_path, header=None)
            if deblock_df.shape[0] != 1:
                raise ValueError("deblock_sections.csv must contain exactly one row.")
        else:
            raise FileNotFoundError("deblock_sections.csv not found.")

        valid_groups = self._group_ranges_by_pattern()

        for folder_idx, row_indices in self.folder_mapping.items():
            anode_voltage, cathode_voltage = self.voltage_map.iloc[row_indices[0], :2]
            folder_path = os.path.join(self.base_path, str(folder_idx))

            try:
                data_file = self._find_data_file(folder_path)
                df = pd.read_csv(data_file)

                filtered_df = df[
                    (df['AnodeVoltage'] == anode_voltage)
                    & (df['CathodeVoltage'] == cathode_voltage)
                    & (df['Group'].isin(valid_groups))
                ].copy()

                filtered_filename = f"CurrentFiltered_A{anode_voltage}_C{cathode_voltage}_{self.pattern}.csv"
                processed_folder = os.path.join(folder_path, "Processed")
                os.makedirs(processed_folder, exist_ok=True)

                filtered_path = os.path.join(processed_folder, filtered_filename)

                filtered_df.to_csv(filtered_path, index=False)
                print(f"Saved filtered current to: {filtered_path}")

                # Adjustment and Averaging
                if self.adjust:
                    filtered_df = self._adjust_current(filtered_df)
                    adjusted_filename = f"AdjustedCurrent_A{anode_voltage}_C{cathode_voltage}_{self.pattern}.csv"
                    adjusted_path = os.path.join(processed_folder, adjusted_filename)
                    filtered_df.to_csv(adjusted_path, index=False)
                    print(f"Saved adjusted current to: {adjusted_path}")
                    current_col = "AdjustedAnodeCurrent(uA)"
                else:
                    current_col = "AnodeCurrent(uA)"

                nonzero_df = filtered_df[filtered_df[current_col] != 0]
                average_df = (
                    nonzero_df.groupby("RelativeMilliseconds", as_index=False)[current_col].mean()
                )
                min_time = average_df["RelativeMilliseconds"].min()
                average_df["RelativeMilliseconds"] -= min_time

                output_dir = os.path.join(r"C:\Users\twu\Desktop\data", self.run_id)
                os.makedirs(output_dir, exist_ok=True)
                avg_output_path = os.path.join(
                    output_dir,
                    f"Average_{current_col}_by_Time_A{anode_voltage}_C{cathode_voltage}_{self.pattern}.csv"
                )
                average_df.to_csv(avg_output_path, index=False)
                print(f"Saved average current to: {avg_output_path}\n")

            except Exception as e:
                print(f"Skipping folder {folder_idx} due to error: {e}")

# Example usage:
# screener = CMOSCurrent("CP_35196", pattern="allon", adjust=True)
# screener.process()
