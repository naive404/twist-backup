import pandas as pd
import os

class TfedsEdeblockRuns:
    def __init__(self, Run_id):
        self.Run_id = Run_id
        self.Path_to_data = "C:/Users/TiandiWu/Desktop/data/"

    def data_collection(self, total = True):
        self.total = total
        Current_data_path = self.Path_to_data + self.Run_id

        files = os.listdir(Current_data_path)
        NoC = 0
        df_list = []
        # Loop through the files and check if the file name is a number
        for file in files:
            # Get the file name without the extension
            file_name, file_extension = os.path.splitext(file)

            # Check if the file name is numeric
            if file_name.isdigit():
                NoC += 1
        print(f"Total number of current data files: {NoC}")

        # aggregate positive current data
        for i in range(NoC):
            df_list.append(pd.read_csv(Current_data_path + f'/{i + 1}.csv'))

        aggregated_current_data = pd.concat(df_list, ignore_index=True)

        # convert the average current to dataframe and assign a column name
        average_current = aggregated_current_data.mean(axis=1).to_frame()
        average_current.columns = ['average_current']
        # current std calculation
        current_std = aggregated_current_data.stack().std()
        # entire average current
        current_total_mean = aggregated_current_data.stack().mean()
        # same data processing on number of cycles
        NoC_list = (range(1, NoC + 1))
        NoC_df = pd.DataFrame(NoC_list, columns=['number_of_cycles'])

        # combine all the data and generate a new file
        finalized_df = pd.concat([NoC_df, aggregated_current_data, average_current], axis=1, ignore_index=False)

        # std and total average data, if total = True, calculate the total average and std and concat them into dataframe,if not, skip this operation
        if self.total == True:
            additional_data = {'cDAQ1Mod2/ai9': ["total average", "std"], 'average_current': [current_total_mean, current_std]}  # Dictionary with column names
            df_additional_data = pd.DataFrame(additional_data)
            finalized_df = pd.concat([finalized_df, df_additional_data], ignore_index=True)
        #print the dataframe for sanity check
        print(finalized_df)
        #generate .csv and .xlsx file based on the finalized_df
        finalized_df.to_csv(Current_data_path + f'/data_collection_csv_{self.Run_id}.csv')
        finalized_df.to_excel(Current_data_path + f"/data_collection_{self.Run_id}.xlsx")

