# Row B-4: a port whose build runs a program of an official package that it
# does not declare. It declares the port that declares that package, so that
# dpb(1) builds it after that one in the same run.
COMMENT =	test port of VT-009 that runs an undeclared program
PKGNAME =	kulea-test-second-0.1.0
PKG_ARCH =	*
DISTFILES =

BUILD_DEPENDS =	kulea/kulea-test-first

NO_TEST =	Yes

do-build:
	@if test -x ${LOCALBASE}/bin/bzip2; then \
		echo "kulea-test-second: the undeclared program is found"; \
		${LOCALBASE}/bin/bzip2 --help 2>&1 | head -1; \
	else \
		echo "kulea-test-second: the undeclared program is not found"; \
	fi

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-second
	echo test >${PREFIX}/share/examples/kulea-test-second/marker

.include <bsd.port.mk>
