import os
import pandas as pd

class CMOSCurrent:
    def __init__(self, chip_id: str,
                 input_base_path: str = r"\\tbfs951\AdvancedDev\Synthesis data\Minitiger1",
                 output_base_path: str = r"C:\Users\twu\Desktop\data"):
        self.chip_id = chip_id
        self.chip_folder = os.path.join(input_base_path, chip_id)
        self.output_folder = os.path.join(output_base_path, chip_id, "averaged_currents")
        os.makedirs(self.output_folder, exist_ok=True)

    def process_folder(self, folder_name: str):
        folder_path = os.path.join(self.chip_folder, folder_name)
        if not os.path.isdir(folder_path):
            print(f"Skipped non-folder: {folder_name}")
            return

        csv_file = next((f for f in os.listdir(folder_path) if f.endswith(".csv")), None)
        if not csv_file:
            print(f"No CSV file found in: {folder_path}")
            return

        file_path = os.path.join(folder_path, csv_file)
        print(f"Processing file: {file_path}")

        try:
            df = pd.read_csv(file_path)
            if 'Timestamp' not in df.columns or 'AnodeCurrent(uA)' not in df.columns:
                print(f"Missing required columns in {csv_file}")
                return

            df['Timestamp'] = pd.to_datetime(df['Timestamp'])

            grouped = df.groupby('Timestamp')['AnodeCurrent(uA)'].mean().reset_index()
            start_time = grouped['Timestamp'].min()
            grouped['RelativeTime(s)'] = (grouped['Timestamp'] - start_time).dt.total_seconds()
            grouped.rename(columns={'AnodeCurrent(uA)': 'AverageAnodeCurrent(uA)'}, inplace=True)
            result = grouped[['RelativeTime(s)', 'AverageAnodeCurrent(uA)']]

            output_filename = f"{self.chip_id}_average_current_folder_{folder_name}.csv"
            result.to_csv(os.path.join(self.output_folder, output_filename), index=False)
            print(f"✔ Saved: {output_filename}")
        except Exception as e:
            print(f"❌ Failed to process {csv_file} in folder {folder_name}: {e}")

    def analyze_all_folders(self):
        print(f"📁 Starting analysis for chip: {self.chip_id}")
        print(f"🔍 Searching in: {self.chip_folder}")
        print(f"💾 Output will be saved to: {self.output_folder}")

        if not os.path.exists(self.chip_folder):
            print(f"❌ Chip folder does not exist: {self.chip_folder}")
            return

        for folder_name in sorted(os.listdir(self.chip_folder)):
            print(f"\n➡ Checking folder: {folder_name}")
            self.process_folder(folder_name)