#!/usr/bin/env bash
# Compile claim.circom and do its one-time setup. Writes into build/.
#
# Needs two things that are not in this repository:
#   bin/circom        the circom compiler, version 2.2.3
#                     cargo install --git https://github.com/iden3/circom --tag v2.2.3 --root . circom
#   build/pot16.ptau  a public setup file, checked against the checksum below
#                     https://pse-trusted-setup-ppot.s3.eu-central-1.amazonaws.com/pot28_0080/ppot_0080_16.ptau
set -euo pipefail
cd "$(dirname "$0")"

PTAU=build/pot16.ptau
PTAU_SHA256=ed3622a7c79b0b49aadd134ebbc5b77df8c8c59bccebdfd0d9bf2c1a51561cf9

fail() { echo "setup: $1" >&2; exit 1; }
snarkjs() { node node_modules/snarkjs/build/cli.cjs "$@"; }

[ -x bin/circom ] || fail "no bin/circom; see the top of this file"
[ -d node_modules/circomlib ] || fail "no node_modules; run 'npm install' in hidden/ first"
[ -f "$PTAU" ] || fail "no $PTAU; see the top of this file"
echo "$PTAU_SHA256  $PTAU" | shasum -a 256 -c - > /dev/null || fail "$PTAU is not the setup file this was tested with"

bin/circom claim.circom --r1cs --wasm -l node_modules -o build > build/compile.log 2>&1 \
  || { cat build/compile.log; fail "the circuit did not compile"; }
grep -E "constraints|inputs|wires" build/compile.log

snarkjs plonk setup build/claim.r1cs "$PTAU" build/claim.zkey > build/setup.log 2>&1 \
  || { cat build/setup.log; fail "the setup failed"; }
echo "$(grep -i -o 'plonk constraints: [0-9]*' build/setup.log) of the 65536 this setup file allows"
snarkjs zkey export verificationkey build/claim.zkey build/vkey.json > /dev/null

echo "ready: build/claim_js/claim.wasm, build/claim.zkey, build/vkey.json"
