# VT-009: the build of the test daemon (test data).
all: kulea-test-daemon

kulea-test-daemon: kulea-test-daemon.c
	${CC} ${CFLAGS} -o $@ kulea-test-daemon.c

clean:
	rm -f kulea-test-daemon
