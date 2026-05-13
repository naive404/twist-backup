import os
import shutil


class Server2Local:
    def __init__(self, run_id, base_source_root = r"\\10.11.100.25\AdvancedDev\Synthesis data\MewData"):
        self.run_id = run_id
        # Define source and destination paths
        self.base_source_root = base_source_root
        base_destination_root = r"C:\Users\TiandiWu\Desktop\data"

        source_root = os.path.join(self.base_source_root, run_id)
        destination_root = os.path.join(base_destination_root, run_id)

        if not os.path.exists(source_root):
            print("Please transfer the file to the server first.")
            exit()


        # Ensure the destination directory exists (create if not)
        os.makedirs(destination_root, exist_ok=True)

        # Iterate through items in the source directory
        for item in os.listdir(source_root):
            item_path = os.path.join(source_root, item)

            # Check if the item is a folder and its name is a number
            if os.path.isdir(item_path) and item.isdigit():
                csv_source_path = os.path.join(item_path, "AveragePositiveCurrent.csv")

                if os.path.exists(csv_source_path):
                    # Generate new file name (folder number + 1)
                    new_file_name = f"{int(item) + 1}.csv"
                    csv_destination_path = os.path.join(destination_root, new_file_name)

                    # Copy and rename the file
                    shutil.copy(csv_source_path, csv_destination_path)
                    print(f"Copied: {csv_source_path} -> {csv_destination_path}")

        print("All valid files copied successfully.")