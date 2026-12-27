# VT-009: test port with about 5 MB of data that is the same in every build
# (rows A-6).

COMMENT =	test data of the validation task VT-009

DISTNAME =	kulea-test-same-${KULEA_VERSION}
PKG_ARCH =	*

NO_TEST =	Yes

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/kulea/test-same
	${INSTALL_DATA} ${WRKBUILD}/one ${WRKBUILD}/two ${WRKBUILD}/three \
	    ${PREFIX}/share/kulea/test-same/

.include <bsd.port.mk>
