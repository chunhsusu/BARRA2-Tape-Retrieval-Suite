#!/bin/bash

for year in `seq 2021 2024`; do 
	outfile=rose-suite-r2_${year}.conf
	rm ${outfile} dummy
	touch $outfile
	echo "[jinja2:suite.rc]" >> ${outfile}
	echo START_CYCLE=\"${year}0101T0000Z\" >> ${outfile}
	echo END_CYCLE=\"${year}1201T0000Z\" >> ${outfile}; 
	echo 'CONFIG_BASENAME="sw_variables.config"'  >> ${outfile}
	echo "Written $outfile"
done

