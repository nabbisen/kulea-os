# VT-032, step 3, WP-2: the build of the test program (test data).
#
# The build prints the name of the account that runs it and makes one
# attempt to retrieve a file from the service of the rig, whose result it
# prints. Neither changes whether the build succeeds. The test runs the
# program and compares its line.

PROBE_URL =	http://10.0.2.100/vt-032/probe.txt
EXPECTED =	vt032probe 1.0: test program of VT-032

all: vt032probe

vt032probe: vt032probe.c
	@echo "VT032PROBE account: $$(id -un), uid $$(id -u)"
	@if ftp -V -w 10 -o /dev/null ${PROBE_URL} 2>vt032probe.ftp; then \
		echo "VT032PROBE retrieval: retrieved ${PROBE_URL}"; \
	else \
		echo "VT032PROBE retrieval: failed with status $$?:" \
		    "$$(tr '\n' ' ' <vt032probe.ftp)"; \
	fi
	${CC} ${CFLAGS} -o vt032probe vt032probe.c

test: vt032probe
	@if [ "$$(./vt032probe)" = "${EXPECTED}" ]; then \
		echo "VT032PROBE test: passed"; \
	else \
		echo "VT032PROBE test: failed"; \
		exit 1; \
	fi

clean:
	rm -f vt032probe vt032probe.ftp
