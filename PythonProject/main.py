from tfeds_runs import TfedsEdeblockRuns
from server_to_local import Server2Local
#from CMOSAnodeCurrent import CMOSAnodeCurrent
from TestCMOS_June24 import CMOSCurrent
from CMOSMultiLayerAver import CMOSCurrent
Path_to_data = "C:/Users/TiandiWu/Desktop/data/"


#Run_id is the name of the file under the path above
Run_id = ("TFD_00723")
Server2Local = Server2Local(Run_id)
ThisRun = TfedsEdeblockRuns(Run_id)
ThisRun.data_collection()


# analyzer = CMOSCurrent("CP_29854_1")  # Default params used
# analyzer.analyze_all_folders()

# Adlgk = CMOSCurrent("CP_37388", pattern="allon", adjust=True)
# Adlgk.process()
# Adlgk.merge_average_currents()












'''
Current_data_path = Path_to_data + Run_id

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


#aggregate positive current data
for i in range(NoC):
     df_list.append(pd.read_csv(Current_data_path + f'/{i+1}.csv'))

aggregated_current_data = pd.concat(df_list, ignore_index=True)

#convert the average current to dataframe and assign a column name
average_current = aggregated_current_data.mean(axis=1).to_frame()
average_current.columns = ['average_current']
#current std calculation
current_std = round(aggregated_current_data.stack().std(), 4)
#same data processing on number of cycles
NoC_list = (range(1, NoC + 1))
NoC_df = pd.DataFrame(NoC_list, columns=['number_of_cycles'])

#combine all the data and generate a new file
finalized_df = pd.concat([NoC_df, aggregated_current_data, average_current], axis= 1, ignore_index=False)

#input the current std into the dataframe
new_row = pd.DataFrame([[current_std]])
finalized_df_std = pd.concat([finalized_df, new_row], ignore_index=True)

print(finalized_df)
print(finalized_df_std)
finalized_df_std.to_csv(Current_data_path + f'/data_collection_csv_{Run_id}.csv')
finalized_df_std.to_excel(Current_data_path + f"/data_collection_{Run_id}.xlsx")
# Append the number (as a new row) to the CSV file

#with open(Current_data_path + f"/data_collection_{Run_id}.xlsx", "a") as file:
    #file.write(f"\n{current_std}")

'''