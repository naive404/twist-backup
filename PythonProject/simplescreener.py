import pandas as pd

def filter_original_data(file_path, x):
    # Load the Excel sheet (assuming data is in the first sheet)
    df = pd.read_excel(file_path)

    # Filter for rows where 'Modification' is blank AND 'Relative Abundance' < x
    filtered_df = df[df['Modification'].isna() & (df['Relative Abundance'] < x)]


    # Calculate the sum of 'Fractional Abundance' from the filtered rows
    #total_fractional_abundance = filtered_df['Fractional Abundance'].sum()


    return filtered_df


TFD_343 = filter_original_data(r"\\tbfs951\AdvancedDev\Orbitrap\Analysis\Biopharma Finder Method\TFD_3XX\TFD_343\TFD343_echem 30mer_5-15min_0.1min sliding window.xlsx", 1)
print (TFD_343)
print ('total_fractional_abundance=', TFD_343['Fractional Abundance'].sum())
# Example usage:
# result = filter_excel_data("path/to/your/file.xlsx", 10)
# print(result)