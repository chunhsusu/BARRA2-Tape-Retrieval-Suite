"""
A script to locate BARRA2 files on NCI mdss.

module use /g/data/hh5/public/modules
module load conda/analysis3

Example 1: List BARRA-R2 (hres) and BARRA-RE 000 member, frames-a, analysis atmanl, 
           and convparams between 2013 Nov-Dec, as monthly filepaths. 
           Also model output (nc) for hourly pressure-
           level (PRS1H) and 3-hourly single-level (SLV3H)
           Also checked that these files exists on tape.
python find_barra2_on_tape.py --model BARRA-R2 --realization hres --realization 000 --file_type frames-a --file_type atmanl --tstart 2013112918 --tend 2013121506 --tinterval 6 --monthly --realization ctl --stash_stream PRS1H --stash_stream SLV3H --file_type nc --file_type convparams --check_exist

Example 2: List BARRA-R2 (hres) for atmanl files as monthly filepaths.
python find_barra2_on_tape.py --model BARRA-R2 --file_type atmanl --tstart 2013112918 --tend 2013121506 --tinterval 6 --monthly --check_exist

Example 3: As with Example 2 but lists individual files
python find_barra2_on_tape.py --model BARRA-R2 --file_type atmanl --tstart 2013112918 --tend 2013121506 --tinterval 6 --check_exist

 Written, Chun-Hsu Su, July 2023
"""
import os, sys
import argparse
from datetime import datetime as dt
from datetime import timedelta as delt
import numpy as np
import pandas as pd
import subprocess

PROJ = 'hd50'
TIMEFORMAT = '%Y%m%dT%H%MZ'

#======================
# BARRA-R2/RE2 suit information
#----------------------
BARRA_R2_PROD_DIR = 'barra2/barra-r2/prod'
BARRA_R2_SUITENAMES = {
        'sjr548/cg406_1978.r1': (dt(1978,12,31,6), dt(1979, 1, 1)),
        'sjr548/cg406_1979.r1': (dt(1979, 1, 1,6), dt(1981, 8,31,18)),
        'jt4085/cg406_1981.r1-1': (dt(1981, 9, 1, 0), dt(1982, 6, 6, 0)),
        'jt4085/cg406_1981.r2':   (dt(1982, 6, 6, 6), dt(1982, 6, 6, 6)),
        'jt4085/cg406_1981.r1-2': (dt(1982, 6, 6,12), dt(1983, 8,31,18)),
        'jt4085/cg406_1983.r1-1': (dt(1983, 9, 1, 0), dt(1984, 4,24,12)),
        'jt4085/cg406_1983.r2':   (dt(1984, 4,24,18), dt(1984, 4,24,18)),
        'jt4085/cg406_1983.r1-2': (dt(1984, 4,25, 0), dt(1985, 8,31,18)),
        'chs548/cg406_1985.r1': (dt(1985, 9, 1), dt(1987, 8,31,18)),
        'chs548/cg406_1987.r1': (dt(1987, 9, 1), dt(1989, 8,31,18)),
        'chs548/cg406_1989.r1': (dt(1989, 9, 1), dt(1991, 8,31,18)),
        'jt4085/cg406_1991.r1': (dt(1991, 9, 1), dt(1993, 8,31,18)),
        'jt4085/cg406_1993.r1': (dt(1993, 9, 1), dt(1995, 8,31,18)),
        'jt4085/cg406_1995.r1-1': (dt(1995, 9, 1), dt(1996, 2, 1,18)),
        'chs548/cg406_1995.r3': (dt(1996, 2, 2), dt(1996, 6,30,18)),
        'jt4085/cg406_1995.r1-2': (dt(1996, 7, 1, 0), dt(1997, 8,31,18)),
        'chs548/cg406_1997.r2': (dt(1997, 9, 1), dt(1998, 9,19,18)),
        'sjr548/cg406_1997.r2': (dt(1998, 9,20), dt(1999, 8,31,18)),
        'chs548/cg406_1999.r2': (dt(1999, 9, 1), dt(2000, 9, 9,18)),
        'sjr548/cg406_1999.r2-1': (dt(2000, 9,10), dt(2001, 7,17,12)),
        'chs548/cg406_1999.r3': (dt(2001, 7,17,18), dt(2001, 7,18)),
        'sjr548/cg406_1999.r2-2': (dt(2001, 7,18, 6), dt(2001, 8,31,18)),
        'chs548/cg406_2001.r2': (dt(2001, 9, 1), dt(2002, 8,19,18)),
        'jt4085/cg406_2001.r2': (dt(2002, 8,20), dt(2003, 8,31,18)),
        'chs548/cg406_2003.r1': (dt(2003, 9, 1), dt(2005, 7,30,18)),
        'jt4085/cg406_2003.r1': (dt(2005, 7,31), dt(2005, 8,31,18)),
        'chs548/cg406_2005.r1': (dt(2005, 9, 1), dt(2007, 7, 9,18)),
        'jt4085/cg406_2005.r1': (dt(2007, 7,10), dt(2007, 8,31,18)),
        'jt4085/cg406_2007.r1': (dt(2007, 9, 1), dt(2009, 8,31,18)),
        'jt4085/cg406_2009.r1': (dt(2009, 9, 1), dt(2011, 8,31,18)),
        'chs548/cg406_2011.r1': (dt(2011, 9, 1), dt(2013, 8,31,18)),
        'as2291/cg406_2013.r1': (dt(2013, 9, 1), dt(2013,12, 1,18)),
        'chs548/cg406_2013.r1': (dt(2013,12, 2), dt(2015, 8,31,18)),
        'jt4085/cg406_2015.r1': (dt(2015, 9, 1), dt(2017, 8,31,18)),
        'jt4085/cg406_2017.r1-1': (dt(2017, 9, 1, 0), dt(2017, 9, 7,18)),
        'jt4085/cg406_2017.r3':   (dt(2017, 9, 8, 0), dt(2017, 9, 8, 0)),
        'jt4085/cg406_2017.r1-2': (dt(2017, 9, 8, 6), dt(2018, 8,31,18)),
        'sjr548/cg406_2018.r1': (dt(2018, 9, 1), dt(2019, 8,31,18)),
        'chs548/cg406_2019.r1': (dt(2019, 9, 1), dt(2020, 8,31,18)),
        'sjr548/cg406_2020.r1': (dt(2020, 9, 1), dt(2020,12,31,18)),
        'chs548/cg406_2020.r3': (dt(2021, 1, 1), dt(2021, 8,31,18)),
        'chs548/cg406_2021.r3': (dt(2021, 9, 1), 'last_cycle')
        }

BARRA_C2_PROD_DIR = 'barra2/barra-c2/prod'
BARRA_C2_SUITENAMES = {
        'jt4085/cp359_197812_197812.r1': (dt(1978,12,31,12), dt(1978,12,31,12)),
        'chs548/cp359_197901_197912.r1': (dt(1978,12,31,18), dt(1979,12,31,12)),
        'chs548/cp359_198001_198012.r1': (dt(1979,12,31,18), dt(1980,12,31,12)),
        'chs548/cp359_198101_198112.r1-1': (dt(1980,12,31,18), dt(1981,11,29, 0)),
        'jt4085/cp359_19811129T0600Z_19811129T0600Z.r2': (dt(1981,11,29, 6), dt(1981,11,29, 6)),
        'chs548/cp359_198101_198112.r1-2': (dt(1981,11,29,12), dt(1981,12,31,12)),
        'chs548/cp359_198201_198212.r1': (dt(1981,12,31,18), dt(1982,12,31,12)),
        'jt4085/cp359_198301_198312.r1': (dt(1982,12,31,18), dt(1983,12,31,12)),
        'jt4085/cp359_198401_198412.r1': (dt(1983,12,31,18), dt(1984,12,31,12)),
        'jt4085/cp359_198501_198512.r1': (dt(1984,12,31,18), dt(1985,12,31,12)),
        'chs548/cp359_198601_198612.r1': (dt(1985,12,31,18), dt(1986,12,31,12)),
        'chs548/cp359_198701_198712.r1': (dt(1986,12,31,18), dt(1987,12,31,12)),
        'chs548/cp359_198801_198812.r1': (dt(1987,12,31,18), dt(1988,12,31,12)),
        'jt4085/cp359_198901_198912.r1': (dt(1988,12,31,18), dt(1989,12,31,12)),
        'jt4085/cp359_199001_199012.r1': (dt(1989,12,31,18), dt(1990,12,31,12)),
        'jt4085/cp359_199101_199112.r1': (dt(1990,12,31,18), dt(1991,12,31,12)),
        'jt4085/cp359_199201_199212.r1-1': (dt(1991,12,31,18), dt(1992, 7,31,12)),
        'jt4085/cp359_19920731T1800Z_19920731T1800Z.r2': (dt(1992, 7,31,18), dt(1992, 7,31,18)),
        'jt4085/cp359_199201_199212.r1-2': (dt(1992, 8, 1, 0,), dt(1992,12,31,12)),
        'jt4085/cp359_199301_199312.r1': (dt(1992,12,31,18), dt(1993,12,31,12)),
        'jt4085/cp359_199401_199412.r1-1': (dt(1993,12,31,18), dt(1994, 3, 9, 6)),
        'jt4085/cp359_19940309T1200Z_19940309T1200Z.r2': (dt(1994, 3, 9,12), dt(1994, 3, 9,12)),
        'jt4085/cp359_199401_199412.r1-2': (dt(1994, 3, 9,18), dt(1994,12,31,12)),
        'chs548/cp359_199501_199512.r1': (dt(1994,12,31,18), dt(1995,12,31,12)),
        'chs548/cp359_199601_199612.r1': (dt(1995,12,31,18), dt(1996,12,31,12)),
        'chs548/cp359_199701_199712.r1': (dt(1996,12,31,18), dt(1997,12,31,12)),
        'chs548/cp359_199801_199812.r1': (dt(1997,12,31,18), dt(1998,12,31,12)),
        'chs548/cp359_199901_199912.r1-1': (dt(1998,12,31,18), dt(1999,5,18,12)),
        'jt4085/cp359_19990518T1800Z_19990518T1800Z.r2': (dt(1999, 5,18,18), dt(1999, 5,18,18)),
        'chs548/cp359_199901_199912.r1-2': (dt(1999, 5,19, 0), dt(1999,12,31,12)),
        'chs548/cp359_200001_200012.r1': (dt(1999,12,31,18), dt(2000,12,31,12)),
        'chs548/cp359_200101_200112.r1': (dt(2000,12,31,18), dt(2001,12,31,12)),
        'chs548/cp359_200201_200212.r1-1': (dt(2001,12,31,18), dt(2002, 2,15, 0)),
        'jt4085/cp359_200202_200202.r2':   (dt(2002, 2,15, 6), dt(2002, 2,15, 6)),
        'chs548/cp359_200201_200212.r1-2': (dt(2002, 2,15,12), dt(2002, 3, 3, 6)),
        'jt4085/cp359_200203_200203.r2':   (dt(2002, 3, 3,12), dt(2002, 3, 3,12)),
        'chs548/cp359_200201_200212.r1-3': (dt(2002, 3, 3,18), dt(2002,12,31,12)),
        'chs548/cp359_200301_200312.r1-1': (dt(2002,12,31,18), dt(2003, 6, 1,12)),
        'jt4085/cp359_200306_200306.r3':   (dt(2003, 6, 1,18), dt(2003, 6, 1,18)),
        'chs548/cp359_200301_200312.r1-2': (dt(2003, 6, 2, 0), dt(2003, 6, 5, 0)),
        'jt4085/cp359_200306_200306.r2':   (dt(2003, 6, 5, 6), dt(2003, 6, 5,12)),
        'chs548/cp359_200301_200312.r1-3': (dt(2003, 6, 5,18), dt(2003,12,31,12)),
        'chs548/cp359_200401_200412.r1': (dt(2003,12,31,18), dt(2004,12,31,12)),
        'chs548/cp359_200501_200512.r1': (dt(2004,12,31,18), dt(2005,12,31,12)),
        'chs548/cp359_200601_200612.r1': (dt(2005,12,31,18), dt(2006,12,31,12)),
        'sjr548/cp359_200701_200712.r1': (dt(2006,12,31,18), dt(2007,12,31,12)),
        'chs548/cp359_200801_200812.r1': (dt(2007,12,31,18), dt(2008,12,31,12)),
        'chs548/cp359_200901_200912.r1': (dt(2008,12,31,18), dt(2009,12,31,12)),
        'sjr548/cp359_201001_201012.r1': (dt(2009,12,31,18), dt(2010,12,31,12)),
        'chs548/cp359_201101_201112.r1': (dt(2010,12,31,18), dt(2011,12,31,12)),
        'sjr548/cp359_201201_201212.r1': (dt(2011,12,31,18), dt(2012,12,31,12)),
        'chs548/cp359_201301_201312.r1': (dt(2012,12,31,18), dt(2013,12,31,12)),
        'jt4085/cp359_201401_201412.r1': (dt(2013,12,31,18), dt(2014,12,31,12)),
        'jt4085/cp359_201501_201512.r1-1': (dt(2014,12,31,18), dt(2015, 9, 2,18)),
        'chs548/cp359_201509_201512.r2':   (dt(2015, 9, 3, 0), dt(2015,12,29,18)),
        'jt4085/cp359_201501_201512.r1-2': (dt(2015,12,30, 0), dt(2015,12,31,12)),
        'jt4085/cp359_201601_201612.r1': (dt(2015,12,31,18), dt(2016,12,31,12)),
        'jt4085/cp359_201701_201712.r1': (dt(2016,12,31,18), dt(2017,12,31,12)),
        'jt4085/cp359_201801_201812.r1': (dt(2017,12,31,18), dt(2018,12,31,12)),
        'chs548/cp359_201901_201912.r1': (dt(2018,12,31,18), dt(2019,12,31,12)),
        'chs548/cp359_202001_202012.r1-1': (dt(2019,12,31,18), dt(2020, 8, 1,6)),
        'jt4085/cp359_202008_202008.r2':   (dt(2020, 8, 1,12), dt(2020, 8, 1,12)),
        'chs548/cp359_202001_202012.r1-2': (dt(2020, 8, 1,18), dt(2020,12,31,12)),
        'chs548/cp359_202101_202112.r3': (dt(2020,12,31,18), dt(2021,12,31,12)),
        'chs548/cp359_202201_202212.r3': (dt(2021,12,31,18), dt(2022,12,31,12)),
        'chs548/cp359_202301_202306.r3-1': (dt(2022,12,31,18), dt(2023, 5,29,18)),
        'jt4085/cp359_20230530T0000Z_20230530T0000Z.r4': (dt(2023, 5,30, 0), dt(2023, 5,30, 0)),
        'chs548/cp359_202301_202306.r3-2': (dt(2023, 5,30, 6), dt(2023, 6, 1, 6)),
        'jt4085/cp359_20230601T1200Z_20230601T1200Z.r4': (dt(2023, 6, 1,12), dt(2023, 6, 1,12)),
        'chs548/cp359_202301_202306.r3-3': (dt(2023, 6, 1,18), dt(2023, 6,30,12)),
        'chs548/cp359_202307_202307.r1': (dt(2023, 6,30,18), dt(2023, 7,31,12)),
        'chs548/cp359_202308_202308.r1': (dt(2023, 7,31,18), dt(2023, 8,31,12)),
        'chs548/cp359_202309_202309.r1': (dt(2023, 8,31,18), dt(2023, 9,30,12)),
        'chs548/cp359_202310_202310.r1': (dt(2023, 9,30,18), dt(2023,10,31,12)),
        'chs548/cp359_202311_202311.r1': (dt(2023,10,31,18), dt(2023,11,30,12)),
        'chs548/cp359_202312_202312.r1': (dt(2023,11,30,18), dt(2023,12,31,12)),
        'chs548/cp359_202401_202401.r1': (dt(2023,12,31,18), dt(2024, 1,31,12)),
        'chs548/cp359_202402_202402.r1': (dt(2024, 1,31,18), dt(2024, 2,28,12)),
        'chs548/cp359_202403_202403.r1': (dt(2024, 2,28,18), dt(2024, 3,31,12)),
        'chs548/cp359_202404_202404.r1': (dt(2024, 3,31,18), dt(2024, 4,30,12)),
        'chs548/cp359_202405_202405.r1': (dt(2024, 4,30,18), dt(2024, 5,31,12)),
        'chs548/cp359_202406_202406.r1': (dt(2024, 5,31,18), dt(2024, 6,30,12)),
        'chs548/cp359_202407_202407.r1': (dt(2024, 6,30,18), dt(2024, 7,31,12)),
        'chs548/cp359_202408_202408.r1': (dt(2024, 7,31,18), dt(2024, 8,31,12)),
        'chs548/cp359_202409_202409.r1': (dt(2024, 8,31,18), dt(2024, 9,30,12)),
        'chs548/cp359_202410_202410.r1': (dt(2024, 9,30,18), dt(2024,10,31,12)),
        'chs548/cp359_202411_202411.r1': (dt(2024,10,31,18), dt(2024,11,30,12))
        }

# Check that the dictionary has not missing cycles
suites = list(BARRA_R2_SUITENAMES.keys())
nsuite = len(suites)
for i in range(0, nsuite-1):
    t0 = BARRA_R2_SUITENAMES[suites[i]][1]
    t1 = BARRA_R2_SUITENAMES[suites[i+1]][0]
    timediff = (t1-t0).total_seconds() / 60. / 60.
    assert (timediff==6), "Gap between suites {:} and {:}".format(suites[i], suites[i+1])

suites = list(BARRA_C2_SUITENAMES.keys())
nsuite = len(suites)
for i in range(0, nsuite-1):
    t0 = BARRA_C2_SUITENAMES[suites[i]][1]
    t1 = BARRA_C2_SUITENAMES[suites[i+1]][0]
    timediff = (t1-t0).total_seconds() / 60. / 60.
    assert (timediff==6), "Gap between suites {:} and {:}".format(suites[i], suites[i+1])

#------------------
# Methods
#------------------
def run_cmd_return_output(cmd):
    for i in range(10):
        p = subprocess.Popen(cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True)
        output,error = p.communicate()
        if len(error) > 0:
            continue
        output = output.decode("utf-8").strip().split("\n")
        return output

def get_barra_r2_suite_path(t):
    for k in BARRA_R2_SUITENAMES.keys():
        if t >= BARRA_R2_SUITENAMES[k][0] and t <= BARRA_R2_SUITENAMES[k][1]:
            return os.path.join(BARRA_R2_PROD_DIR, k.split("-")[0])

def get_barra_c2_suite_path(t):
    for k in BARRA_C2_SUITENAMES.keys():
        if t >= BARRA_C2_SUITENAMES[k][0] and t <= BARRA_C2_SUITENAMES[k][1]:
             return os.path.join(BARRA_C2_PROD_DIR, k.split("-")[0].replace("/", "/AU/"))

def check_existence(files):
    cmd = 'mdss -P %s ls %s' % (PROJ, (" ".join(files)).replace("\n"," "))
    for i in range(10):
        p = subprocess.Popen(cmd, 
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=True)
        output,error = p.communicate()
        error = error.decode("utf-8")
        if 'No such file' in error:
            return False
        elif len(error) > 0:
            # some problem with the command call
            continue
        elif len(error) == 0:
            return True

    return False

#------------------
# MAIN - arguments
#------------------
parser = argparse.ArgumentParser(description="Full path to BARRA files on NCI mdss")
parser.add_argument("--model",
            nargs="?",
            required=True,
            choices=['BARRA-R2','BARRA-C2'],
            help='Model name')
parser.add_argument("--realization",
            nargs="*",
            choices=["hres", "ctl", "000", "001", "002", "003", "004", "005", "006", "007", "008", "009"],
            help="BARRA_R2 (hres) or BARRA-RE2 (ctl, 000, ..., 009)")
parser.add_argument("--file_type",
            nargs="?",
            action='append',
            required=True,
            choices=['frames-a','frames-nau','frames-se','frames-sw','atmanl','t+6','t+3',"nc", "convparams", "odb2", "pver"],
            help='STASH output stream, use multiple times for multistream selection. Eg. --file_type nc --file_type atmanl, will trigger both the atmanl files and model output (nc) to be included in the output file list')
parser.add_argument("--stash_stream",
            nargs="?",
            action='append',
            choices=["MDL10M", "MDL1H", "MDL3H", "MDL6H", "PRS1H", "PRS3H", "SLV10M", "SLV1H", "SLV3H", "SLV20M"])
parser.add_argument("--var_list",
            nargs="?",
            help='Text file containing the variables in the model outputs')
parser.add_argument("--tstart",
            type=int,
            required=True,
            help='Start cycle datetime YYYYmmddHH')
parser.add_argument("--tend",
            type=int,
            required=True,
            help='End cycle datetime YYYYmmddHH')
parser.add_argument("--tinterval",
            type=int,
            default=6,
            help='(optional) Time interval as multiple integer of 6. Default is 6 (6 hours)')
parser.add_argument("--outfile",
            nargs="?",
            default='./barra2_files.out',
            help="(optional) Output text file to contain the filenames on tape. "+
                "Default barra_files.out")
parser.add_argument("--check_exist",
            action="store_true",
            default=False,
            help="(optional) Whether to check whether the file exists on tape. "+
                "this takes an extra time. Default is False")
parser.add_argument("--monthly",
            action="store_true",
            default=False,
            help="(optional) Use when wanting monthly wildcard filepaths.")
args = parser.parse_args()

print(args)

model = args.model.lower()
file_types = args.file_type
tstart = args.tstart
tend = args.tend
outdir = os.path.dirname(args.outfile)

if 'nc' in file_types:
    assert not args.stash_stream is None, "--file_type nc needs to use with --stash_stream"

#------------------------------
# Check the argument values
#------------------------------
tstart = dt.strptime(str(tstart),'%Y%m%d%H')
tend = dt.strptime(str(tend),'%Y%m%d%H')

assert tstart.hour in [0,6,12,18], 'Start cycle should be YYYYmmdd00, 06, 12, 18'
assert tend.hour in [0,6,12,18], 'Start cycle should be YYYYmmdd00, 06, 12, 18'
assert (args.tinterval % 6) == 0, "Time interval needs to be multiple integer of 6"
if outdir != "":
    assert os.path.exists(outdir), \
        "Output directory does not exist: {:}".format(outdir)

if not (model == 'barra-r2'):
    for file_type in file_types:
        assert file_type not in ['frames-a','atmanl','t+6','t+3'], "{:} not part of BARRA-R2".format(file_type)

#--------------------------------
# Resolve any placeholder dictionary
#--------------------------------
LAST_CYCLE = None
suitenames = list(BARRA_R2_SUITENAMES.keys())
for k in suitenames:
    if BARRA_R2_SUITENAMES[k][1] == 'last_cycle':
        cmd = 'mdss -P {:} ls {:}'.format(PROJ, os.path.join(BARRA_R2_PROD_DIR, k))
        while True:
            output = run_cmd_return_output(cmd)
            if output[-1].endswith("00Z"):
                break
            cmd = cmd + '/' + output[-1]

        LAST_CYCLE = dt.strptime(output[-1], TIMEFORMAT)

        BARRA_R2_SUITENAMES[k] = (BARRA_R2_SUITENAMES[k][0], LAST_CYCLE)
        print("MDSS finds the production last cycle is {:}/{:}".format(k, LAST_CYCLE))

if LAST_CYCLE is None:
    LAST_CYCLE = BARRA_R2_SUITENAMES[k][1]
    print("Dictionary provides production last cycle is {:}/{:}".format(k, LAST_CYCLE))

FIRST_CYCLE = BARRA_R2_SUITENAMES[suitenames[0]][0]

assert tstart >= FIRST_CYCLE, "BARRA2 starts from 1 Jan 1979"
assert tend <= LAST_CYCLE, "BARRA2 spans over historical period: {:} v {:}".format(tend, LAST_CYCLE)

#---------------------------
# Information about production streams
#----------------------------
cycles = pd.date_range(tstart, tend, freq='%dH' % args.tinterval)
cycles = np.array([t.to_pydatetime() for t in cycles])

#--------------------------------
# Construct root path on tape to the target cycles
#--------------------------------
cycle_directories = []
for cycle in cycles:
    if model == 'barra-r2':
        suitepath = get_barra_r2_suite_path(cycle)
    elif model == 'barra-c2':
        suitepath = get_barra_c2_suite_path(cycle)

    if args.monthly:
        cycle_dir = os.path.join(suitepath, "%04d" % cycle.year, "%02d" % cycle.month, '*')
    else:
        cycle_dir = os.path.join(suitepath, "%04d" % cycle.year, "%02d" % cycle.month, cycle.strftime(TIMEFORMAT))

    cycle_directories.append(cycle_dir)

cycle_directories = np.unique(cycle_directories)

#------------------------------
# Extend to include realization information in the directories
#------------------------------
cycle_directories_ext = cycle_directories

if model == 'barra-r2':
    if args.realization == 'hres':
        realizations = [args.realization]
    else:
        realizations = args.realization
    cycle_directories_ext = []
    for cycle_directory in cycle_directories:
        for realization in realizations:
            if realization == 'hres':
                cycle_directories_ext.append(cycle_directory)
            else:
                cycle_directories_ext.append(os.path.join(cycle_directory, realization))

#------------------------------
# Construct paths to all the required files
# 'frames-a','frames-nau','frames-se','frames-sw','atmanl','t+6','t+3',"nc", 
# "convparams", "pver", "odb2"
#------------------------------
fullpaths = []
for cycle_directory in cycle_directories_ext:
    for file_type in file_types:
        if file_type.startswith('frames'):
            fullpaths.append( os.path.join(cycle_directory, '%s.tar.gz' % file_type) )
        elif file_type == 'nc':
            for stash_stream in args.stash_stream:
                fullpaths.append( os.path.join(cycle_directory, 'nc', "%s.tar.gz" % stash_stream) )
        elif file_type == "convparams":
            fullpaths.append( os.path.join(cycle_directory, "convparams.tar.gz" ))
        elif cycle_directory.endswith('Z') or cycle_directory.endswith('*'):
            # Only for HRES/R2
            if file_type == 'atmanl':
                fullpaths.append( os.path.join(cycle_directory, 'ra2_atmanl_cutout') )
            elif file_type == 't+6':
                fullpaths.append( os.path.join(cycle_directory, 't+6') )
            elif file_type == 't+3':
                fullpaths.append( os.path.join(cycle_directory, 'umraaa_da003') )
            elif file_type == "pver":
                fullpaths.append( os.path.join(cycle_directory, "pver.tar.gz") )
            elif file_type == "odb2":
                fullpaths.append( os.path.join(cycle_directory, "odb2.tar.gz") )

fout = open(args.outfile, 'w')
for f in fullpaths:
    fout.write("%s\n" % f)
fout.close()
print("SUCCESS: Written the file listing to {:}".format(args.outfile))

#--------------------------------
# Check whether the file exist
#--------------------------------
if args.check_exist:
    N = 100
    nf = len(fullpaths)
    print("Checking the number of files {:}".format(nf))
    js = list(range(0,nf,N))
    if nf != js[-1]:
        js.append(nf)
    for j,k in zip(js[:-1],js[1:]):
        print("Checking files from {:} -> {:}".format(j,k))
        if not check_existence(fullpaths[j:k]):
            for i in range(j,k):
                f = fullpaths[i]
                if not check_existence([f]):
                    print("ERROR: Does not exist: {:}".format(f))
        else:
            print("...CHECKED")
        
        
