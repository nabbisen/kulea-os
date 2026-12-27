/*
 * kulea-test-daemon: the test program of the validation task VT-009 of
 * kulea OS. It detaches and waits, and it does nothing else.
 */
#include <err.h>
#include <stdlib.h>
#include <unistd.h>

int
main(void)
{
	if (daemon(0, 0) == -1)
		err(1, "daemon");
	if (pledge("stdio", NULL) == -1)
		err(1, "pledge");
	for (;;)
		pause();
}
