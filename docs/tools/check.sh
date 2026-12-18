#!/bin/sh
# Consistency checks of the documentation in docs/src.
#
#     sh docs/tools/check.sh
#
# Runs every check, and compares each generated file with the output of
# its generator. Changes no file. Exit status 0 when all of them pass.
# Needs Python 3 with its standard library only.

cd "$(dirname "$0")/../.." || exit 2

failed=""
run() {
	label=$1
	shift
	echo "== $label"
	python3 -I -B "$@" || failed="$failed
   $label"
}

run "structure and wording"              docs/tools/lint.py
run "cross-references"                   docs/tools/check_xref.py
run "source references"                  docs/tools/srcrefs.py check
run "acceptance items"                   docs/tools/check_acceptance.py docs/src
run "generated: navigation"              docs/tools/gen_nav.py --check
run "generated: source register"         docs/tools/srcrefs.py register --check
run "generated: source link definitions" docs/tools/srcrefs.py links --check
run "generated: traceability matrix"     docs/tools/build_acceptance.py --check docs/src

if [ -n "$failed" ]; then
	echo "== FAILED:$failed"
	exit 1
fi
echo "== all checks passed"
