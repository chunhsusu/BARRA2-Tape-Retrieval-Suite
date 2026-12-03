#!/bin/bash

# Cleaning directory
echo "To clean up $ROSE_DATAC ..."

if [ -z ${ROSE_DATAC+x} ]; then 
	echo "ROSE_DATAC is unset"
	exit 2
fi

rm -rf ${ROSE_DATAC}/barra2 test || true

exit 0

