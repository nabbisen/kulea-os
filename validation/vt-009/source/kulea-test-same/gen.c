/*
 * VT-009: writes SIZE pseudo-random bytes to standard output, the same for
 * the same SEED (xorshift). Test data only.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int
main(int argc, char *argv[])
{
	uint64_t x;
	unsigned long n;

	if (argc != 3)
		return 1;
	x = strtoull(argv[1], NULL, 10) * 2654435761ULL + 1;
	for (n = strtoul(argv[2], NULL, 10); n > 0; n--) {
		x ^= x << 13;
		x ^= x >> 7;
		x ^= x << 17;
		if (putchar((int)(x >> 24) & 0xff) == EOF)
			return 1;
	}
	return 0;
}
