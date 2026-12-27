# Row B-4: a port that declares an official package for its build.
COMMENT =	test port of VT-009 that declares archivers/bzip2
PKGNAME =	kulea-test-first-0.1.0
PKG_ARCH =	*
DISTFILES =

BUILD_DEPENDS =	archivers/bzip2

NO_BUILD =	Yes
NO_TEST =	Yes

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-first
	echo test >${PREFIX}/share/examples/kulea-test-first/marker

.include <bsd.port.mk>
