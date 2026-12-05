#!/usr/bin/env bash
# Compile claim.circom and do its one-time setup. Writes into build/.
#
# Needs two things that are not in this repository:
#   bin/circom        the circom compiler, version 2.2.3
#                     cargo install --git https://github.com/iden3/circom --tag v2.2.3 --root . circom
#   build/pot16.ptau  a public setup file, checked against the checksum below
#                     https://pse-trusted-setup-ppot.s3.eu-central-1.amazonaws.com/pot28_0080/ppot_0080_16.ptau
set -euo pipefail
echo "not written yet"
exit 1
