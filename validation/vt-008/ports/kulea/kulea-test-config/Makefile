# VT-008: test port of the default configuration package of the series 79 and
# 80 (test content, never a part of the product). Its distribution file is
# made in the build guest (job-build.sh) from source/kulea-test-config and the
# public test keys; neither it nor its distinfo is committed. Build:
# make KULEA_VERSION=79.0.0 or 80.0.0.

COMMENT =	test default configuration of the validation task VT-008

DISTNAME =	kulea-test-config-${KULEA_VERSION}
PKG_ARCH =	*

NO_BUILD =	Yes
NO_TEST =	Yes

PLIST =		${PKGDIR}/PLIST-${KULEA_VERSION}

SHARE =		${PREFIX}/share/kulea
EXAMPLES =	${PREFIX}/share/examples/kulea-test-config

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/libexec/kulea ${SHARE}/defaults ${EXAMPLES}
	${INSTALL_SCRIPT} ${WRKSRC}/kulea-apply ${WRKSRC}/kulea-upgrade \
	    ${PREFIX}/libexec/kulea/
	${INSTALL_DATA} ${WRKSRC}/release ${WRKSRC}/version \
	    ${WRKSRC}/repository-next ${SHARE}/
	${INSTALL_DATA} ${WRKSRC}/defaults/* ${SHARE}/defaults/
	${INSTALL_DATA} ${WRKSRC}/*.pub ${EXAMPLES}/
	${INSTALL_SCRIPT} ${WRKSRC}/apm-* ${WRKSRC}/hotplug-* ${EXAMPLES}/

.include <bsd.port.mk>
