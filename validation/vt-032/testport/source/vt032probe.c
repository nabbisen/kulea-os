/*
 * VT-032, step 3, WP-2: the test program of the test port.
 *
 * Test data of the build, not a procedure file and never a component of
 * the product (H-001-05, design rule 2). It prints one line, which the
 * test of the port compares.
 */

#include <stdio.h>

int
main(void)
{
	if (printf("vt032probe 1.0: test program of VT-032\n") < 0)
		return 1;
	return 0;
}
