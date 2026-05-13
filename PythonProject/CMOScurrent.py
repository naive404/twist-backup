import pandas as pd
import os

class CMOS_Runs:
    def __init__(self, Run_id):
        self.Run_id = Run_id
        self.Path_to_data = r"\\10.11.100.25\AdvancedDev\Synthesis data\Minitiger1\CP_34034\0\CP_34034_Synthesis_20250418_00_15_39_545_638805321395453151_Current_0.csv"
        