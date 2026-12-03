#!/bin/bash

set -x

# Environment
if [ ! -e ${FILELIST} ]; then
	echo "${FILELIST} does not exist"
	exit 2
fi

if [ ! -e ${CONFIG} ]; then
        echo "${CONFIG} does not exist"
        exit 2
fi

files=`cat ${FILELIST}`

if [ ! -d ${OUTDIR} ]; then
        mkdir -p ${OUTDIR}
fi

variables=`cat ${CONFIG}`

# Now all the files have been staged, proceed to download
for file in $files; do
	relpath=`dirname $file`
	bn=`basename ${file}`
	fullpath=${INDIR}/${relpath}

	# Check whether the input file is accompanied with done file
	touchfile=${fullpath}/${bn}.done
	if [ ! -e ${touchfile} ]; then
		echo "Failed: Touch file not exist for ${file} in ${fullpath}"
		exit 2
	fi

	stash=`echo ${bn} | cut -d'.' -f1`

	destpath=${OUTDIR}/${relpath}/${stash}

	mkdir -p ${destpath} || true

        cd ${destpath}

	tarfile=${fullpath}/${bn}

	echo 
	echo "Targeting ${tarfile} ..."
	
	# Now for this tar file, work out what variables needed to extract
	for variable in ${variables}; do
		echo "  Checking ${variable} ..."
		if [[ ${variable} = *${stash}* ]]; then
			varname=`echo $variable | cut -d',' -f2 | cut -d'/' -f2`

			echo "  Extracting ${varname}"

			if [ -e ${varname}-*.nc.done ]; then
				echo "  Skip: file already exist for ${varname}"
                                continue
			fi

			ncfile=`tar -tf ${tarfile} | grep "${varname}-"`

			if [ "$ncfile" == "" ]; then
				echo "  Failed: ${varname} not found in ${tarfile}"
				exit 2
			fi

			tar --extract --file=${tarfile} ${ncfile}
			if [ $? -eq 0 ]; then
				echo "  Success: ${ncfile}"
				touch ${ncfile}.done
			else
				echo "  Failed: ${ncfile} not extracted from ${tarfile}"
				exit 2
			fi
		fi
	done
done


