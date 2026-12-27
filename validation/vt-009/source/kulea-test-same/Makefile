# VT-009: three files of fixed pseudo-random bytes, together 5,000,000
# bytes, the same in every build (test data).
all: one two three

gen: gen.c
	${CC} ${CFLAGS} -o $@ gen.c

one: gen
	./gen 1 2000000 >$@
two: gen
	./gen 2 1600000 >$@
three: gen
	./gen 3 1400000 >$@

clean:
	rm -f gen one two three
