# VT-008: copy of the test port of VT-009 of a daemon with an account, a service script, and a
# sample file (ADR-0021, section 6). It never becomes a component of the
# product.

COMMENT =	test daemon of the validation task VT-009

DISTNAME =	kulea-test-daemon-${KULEA_VERSION}

WANTLIB =	c

# Row R-4: a variant that needs the package under the official name in its
# higher version (make KULEA_SHADOW=Yes). It names the port of that package:
# with the path of the official port, pkg_create(1) refuses the version.
KULEA_SHADOW ?=	No

# One official package that the guest has installed, and one that it has not
RUN_DEPENDS =	x11/gnome/py-atspi \
		devel/json-c
.if ${KULEA_SHADOW:L} == "yes"
RUN_DEPENDS +=	kulea/official-name>=99
.endif

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/libexec/kulea
	${INSTALL_PROGRAM} ${WRKBUILD}/kulea-test-daemon ${PREFIX}/libexec/kulea/
	${INSTALL_DATA_DIR} ${PREFIX}/share/kulea
	${INSTALL_DATA} ${WRKSRC}/test-daemon.data ${PREFIX}/share/kulea/
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-daemon
	${INSTALL_DATA} ${WRKSRC}/test-daemon.conf \
	    ${PREFIX}/share/examples/kulea-test-daemon/
	${INSTALL_MAN} ${WRKSRC}/kulea-test-daemon.8 ${PREFIX}/man/man8/

.include <bsd.port.mk>
