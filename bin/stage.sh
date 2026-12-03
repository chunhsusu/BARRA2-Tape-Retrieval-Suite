#!/bin/bash

set -x

# Environment
if [ ! -e ${FILELIST} ]; then
	echo "${FILELIST} does not exist"
	exit 2
fi

files=`cat ${FILELIST}`

for file in $files; do
	cmd="mdss -P ${PROJECT} stage ${file}"
	echo "Running: $cmd"
	$cmd

	if [ $? -ne 0 ]; then
		echo "Staging failed"
		echo "Files are ${files}"
		exit 2
	fi
done

#echo "Their status...."
#mdss -P ${PROJECT} dmls -l ${files}
