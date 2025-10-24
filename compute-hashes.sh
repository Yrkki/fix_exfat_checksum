#!/bin/bash

echo $'\033[1;33m'Computing hashes
echo ------------------------------------------------------$'\033[0m'
echo

recovered_sd='D:\backup\Samsung A54\Sandisk 512GB\DMDE image recovered\$Volume 01 - ExFAT 0\$Root\IDs'
google_takeout='D:\backup\Samsung A54\IDs'

find "$recovered_sd" -type f -exec sha256sum {} \; > sd_hashes.txt
find "$google_takeout" -type f -exec sha256sum {} \; > takeout_hashes.txt

echo $'\033[1;32m'Hashes computed.$'\033[0m'

echo
# read  -n 1 -p "x" input
# return