#!/bin/bash

years="1979 1980 1981 1982 1983 1984 1985 1987 1988 1989 1991"
for y in $years; do 
	rose suite-run -O r2_${y} --name dc136_r2_${y} --reload
done

echo "Done"

exit 0
