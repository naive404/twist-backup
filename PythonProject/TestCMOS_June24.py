
import pandas as pd
import numpy as np
import os

class CMOSCurrent:
    def __init__(self, run_id, pattern="allon", adjust=False):
        self.run_id = run_id
        self.pattern = pattern.lower()
        self.adjust = adjust
        self.base_path = os.path.join(r"\\10.11.100.25\AdvancedDev\Synthesis data\Minitiger1", run_id)
        self.output_base = os.path.join(r"C:\Users\TiandiWu\Desktop\data", run_id)
        os.makedirs(self.output_base, exist_ok=True)

        self.voltage_map = pd.read_csv(os.path.join(self.base_path, "voltage_map.csv"), header=None)
        self.deblock_times = pd.read_csv(os.path.join(self.base_path, "deblock_sections.csv"), header=None)[0].astype(int).values
        self.voltage_pairs = list(zip(self.voltage_map[0], self.voltage_map[1]))

    def _adjust_current(self, df, depop_map):
        def apply_scale(row):
            group = row["Group"]
            row_index = group * 8
            if row_index >= depop_map.shape[0]:
                return row["AnodeCurrent(uA)"]
            values = depop_map.iloc[row_index, :].values
            zero_count = np.count_nonzero(values == 0)
            scale = 2000 / zero_count if zero_count > 0 else 1
            original = row["AnodeCurrent(uA)"]
            adjusted = original * scale
            return min(adjusted, 2 * original)
        df["AdjustedAnodeCurrent(uA)"] = df.apply(apply_scale, axis=1).astype(float)
        return df

    def _group_ranges_by_pattern(self):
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

    def process(self):
        depop_map = pd.read_csv(os.path.join(self.base_path, "DepopCell.csv"), header=None)
        valid_groups_by_pattern = self._group_ranges_by_pattern()

        for i in range(len(set(self.deblock_times))):
            data_path = os.path.join(self.base_path, str(i))
            try:
                current_file = next(f for f in os.listdir(data_path) if f.endswith(".csv") and "Current" in f)
            except StopIteration:
                continue
            df = pd.read_csv(os.path.join(data_path, current_file))
            if df.empty:
                continue

            meta = pd.DataFrame({
                "Group": list(range(250)),
                "AnodeVoltage": [p[0] for p in self.voltage_pairs],
                "CathodeVoltage": [p[1] for p in self.voltage_pairs],
                "DeblockTime": self.deblock_times
            })
            meta = meta[meta["Group"].isin(valid_groups_by_pattern)]

            excluded = []
            for j in range(i):
                t_exclude = sorted(set(self.deblock_times))[j]
                excluded.extend(meta[meta["DeblockTime"] == t_exclude]["Group"].tolist())

            meta = meta[~meta["Group"].isin(excluded)]
            unique_acd = meta[["AnodeVoltage", "CathodeVoltage", "DeblockTime"]].drop_duplicates()

            for _, row in unique_acd.iterrows():
                a, c, d = row["AnodeVoltage"], row["CathodeVoltage"], row["DeblockTime"]
                groups = meta[
                    (meta["AnodeVoltage"] == a) &
                    (meta["CathodeVoltage"] == c) &
                    (meta["DeblockTime"] == d)
                ]["Group"].tolist()

                group_df = df[
                    (df["Group"].isin(groups)) &
                    (df["AnodeVoltage"] == a) &
                    (df["CathodeVoltage"] == c)
                ]
                if group_df["AnodeCurrent(uA)"].abs().sum() == 0:
                    continue

                if self.adjust:
                    group_df = self._adjust_current(group_df, depop_map)
                    current_col = "AdjustedAnodeCurrent(uA)"
                else:
                    current_col = "AnodeCurrent(uA)"

                nonzero_df = group_df[group_df[current_col] != 0]
                if nonzero_df.empty:
                    continue

                filename = (
                    f"{'Adjusted' if self.adjust else 'Current'}_A{a}_C{c}_D{d}_Folder{i}_{self.pattern}.csv"
                )
                group_df.to_csv(os.path.join(self.output_base, filename), index=False)

                avg_df = nonzero_df.groupby("RelativeMilliseconds", as_index=False)[current_col].mean()
                avg_df["RelativeMilliseconds"] -= avg_df["RelativeMilliseconds"].min()
                avg_df["AnodeVoltage"] = a
                avg_df["CathodeVoltage"] = c
                avg_df["DeblockTime"] = d
                avg_df["Folder"] = i
                avg_df["Pattern"] = self.pattern

                avg_filename = (
                    f"Average_{current_col}_A{a}_C{c}_D{d}_Folder{i}_{self.pattern}.csv"
                )
                avg_df.to_csv(os.path.join(self.output_base, avg_filename), index=False)
                print(f"Saved: {avg_filename}")

    def merge_average_currents(self):
        import glob

        merged_output = os.path.join(self.output_base, "merged")
        os.makedirs(merged_output, exist_ok=True)

        avg_pattern = os.path.join(self.output_base, f"Average_*_{self.pattern}.csv")
        files = glob.glob(avg_pattern)
        grouped = {}

        # Step 1: Group files by (A, C, D)
        for file in files:
            basename = os.path.basename(file)
            parts = basename.split("_")
            try:
                a = float(parts[2][1:])  # e.g., A0.5
                c = float(parts[3][1:])  # e.g., C0.3
                d = float(parts[4][1:])  # e.g., D30000
                key = (a, c, d)
                grouped.setdefault(key, []).append(file)
            except (ValueError, IndexError) as e:
                print(f"Skipping file {basename}: {e}")
                continue

        # Step 2: Merge with time recalculated
        for (a, c, d), file_list in grouped.items():
            # Sort files by folder number extracted from filename
            file_list.sort(key=lambda x: int(x.split("_")[-2].replace("Folder", "")))
            dfs = []
            time_offset = 0

            for file in file_list:
                df = pd.read_csv(file)
                if df.empty:
                    print(f"Warning: Skipping empty file {os.path.basename(file)}")
                    continue

                df["RelativeMilliseconds"] += time_offset
                time_offset = df["RelativeMilliseconds"].max() + 1
                dfs.append(df)

            if not dfs:
                continue

            merged_df = pd.concat(dfs, ignore_index=True)
            merged_name = f"Merged_Average_Current_A{a}_C{c}_D{d}_{self.pattern}.csv"
            merged_df.to_csv(os.path.join(merged_output, merged_name), index=False)
            print(f"Merged and saved: {merged_name}")