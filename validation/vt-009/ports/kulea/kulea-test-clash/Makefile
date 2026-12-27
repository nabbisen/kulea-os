# VT-009: test port with a file at a path of an installed official package, a
# file at a path that exists and belongs to no package, and a new file (row
# R-7). It breaks NFR-CMP-004 on purpose and is never installed outside the
# rig.

COMMENT =	test of existing files of the validation task VT-009

DISTNAME =	kulea-test-clash-${KULEA_VERSION}
PKG_ARCH =	*

NO_BUILD =	Yes
NO_TEST =	Yes

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-clash
	${INSTALL_DATA} ${WRKSRC}/existing ${WRKSRC}/new \
	    ${PREFIX}/share/examples/kulea-test-clash/
	${INSTALL_DATA} ${WRKSRC}/owned ${PREFIX}/man/man1/bzip2.1

.include <bsd.port.mk>
