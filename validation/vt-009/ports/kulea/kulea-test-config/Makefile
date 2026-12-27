# VT-009: test port that delivers public keys into /etc/signify through the
# sample mechanism (KOS-SEC-06, section 3.1). Its distribution file holds the
# test public keys; it is made in the build host and is never committed, and
# neither is its distinfo. Build: make KULEA_VERSION=80.0.0 or 81.0.0.

COMMENT =	test public keys of the validation task VT-009

DISTNAME =	kulea-test-config-${KULEA_VERSION}
PKG_ARCH =	*

NO_BUILD =	Yes
NO_TEST =	Yes

PLIST =		${PKGDIR}/PLIST-${KULEA_VERSION}

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-config
	${INSTALL_DATA} ${WRKSRC}/*.pub ${PREFIX}/share/examples/kulea-test-config/

.include <bsd.port.mk>
