#!/bin/bash

set -x

mdss_cmd="mdss -P ${PROJECT}"
# Environment
if [ ! -e ${FILELIST} ]; then
	echo "${FILELIST} does not exist"
	exit 2
fi

# Use the monthly version to check, as it is more efficient
files=`cat ${FILELIST}.monthly`

# Check that all the files have been staged before downloading them
if [ "$DO_CHECK" == "true" ]; then
	for file in $files; do
		stage_check=`${mdss_cmd} dmls -l ${file} | grep -v DUL | grep -v REG | wc -l`
		if [[ $stage_check -ne 0 ]]; then
			echo "Not stage: ${file}"
			exit 2
		fi
	done
fi

if [ ! -d ${OUTDIR} ]; then
	mkdir -p ${OUTDIR}
fi

# Use individual file version for retrieval
files=`cat ${FILELIST}`

# Now all the files have been staged, proceed to download
for file in $files; do
	relpath=`dirname $file`
	bn=`basename ${file}`
	fullpath=${OUTDIR}/${relpath}

	touchfile=${fullpath}/${bn}.done

	if [ -e ${touchfile} ]; then
		echo "Skip: exist: ${file}"
		continue
	fi

	mkdir -p ${fullpath} || true

	cd ${fullpath}
	
	${mdss_cmd} get ${file}
	if [ $? -eq 0 ]; then
		echo "Done: "`ls -l ${fullpath}/${bn}`

		touch ${touchfile}
	else
		echo "Failed: ${file}"
		exit 2
	fi
done


