#!/bin/bash

# Environment variables are
# MODEL as BARRA-R2 or BARRA-C2
# CYCLE as YYYYmm
# CONFIG containing the variables to be retrieved
# OUTFILE to contain the listing of files

set -x

realization_all="hres ctl 000 001 002 003 004 005 006 007 008 009"
realization_ens="ctl 000 001 002 003 004 005 006 007 008 009"

year=${CYCLE:0:4}
month=${CYCLE:4:2}
nday=`cal ${month} ${year} | awk 'NF {DAYS = $NF}; END {print DAYS}'`

first_cycle=${year}${month}0100
last_cycle=${year}${month}${nday}18

outdir=`dirname $OUTFILE`

if [ ! -d ${outdir} ]; then
	mkdir -p ${outdir}
fi

variable_list=`cat ${CONFIG}`
included_stash=""
outfiles=""

rm ${OUTFILE} || true

for variable in ${variable_list}; do
	realization=`echo ${variable} | cut -d',' -f1`
	stash_var=`echo ${variable} | cut -d',' -f2`
	stash=`echo ${stash_var} | cut -d'/' -f1`

	if [[ ${included_stash} = *${stash}* ]]; then
		echo "Skip: $variable as already included"
		continue
	fi

	case $realization in
		"all")
			realization=${realization_all}
			;;
		"ens")
			realization=${realization_ens}
			;;
		"none")
			realization=""
			;;
			
	esac

		
	realization_args="--realization $realization"
	#for rr in ${realization}; do
	#	realization_args="${realization_args} ${rr}"
	#done

	# Write in as monthly blocks
	outfile=${OUTFILE}.${stash}.monthly
	python $CYLC_SUITE_RUN_DIR/bin/find_barra2_on_tape.py --model ${MODEL} --file_type nc --stash_stream ${stash} --tstart ${first_cycle} --tend ${last_cycle} --outfile ${outfile} ${realization_args} --monthly

	if [ $? -ne 0 ]; then
		echo "Failed for ${variable}"
		exit 2
	fi
	cat ${outfile} >> ${OUTFILE}.monthly

	# Write in as individual cycles
        outfile=${OUTFILE}.${stash}
        python $CYLC_SUITE_RUN_DIR/bin/find_barra2_on_tape.py --model ${MODEL} --file_type nc --stash_stream ${stash} --tstart ${first_cycle} --tend ${last_cycle} --outfile ${outfile} ${realization_args}

        if [ $? -ne 0 ]; then
                echo "Failed for ${variable}"
                exit 2
        fi
        cat ${outfile} >> ${OUTFILE}

	included_stash="${included_stash} ${stash}"
done

echo "SUCCESS: ${OUTFILE}"
echo "SUCCESS: ${OUTFILE}.monthly"


