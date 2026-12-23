# VT-012, H-003-06: the port of the prototype of the Privileged Helper. Test
# data of the validation task; it never becomes a component of the product. In
# the build host it lies in /usr/ports/mystuff/sysutils/vt012-helperd. Its
# distribution file is made by validation/vt-012/40-port.py from
# validation/vt-012/source, and the crates are those of the lock file in it
# (crates.inc, distinfo). The flavor "trial" builds the cases of the tests of
# rows D-5, S-2, S-3, and P-1.

COMMENT =		prototype of the Privileged Helper, validation task VT-012

DISTNAME =		vt012-helperd-0.1.0
CATEGORIES =		sysutils

# Test data of the kulea OS project
PERMIT_PACKAGE =	Yes

# The service of the rig, which offers the distribution file to the guest
SITES =			http://10.0.2.100/vt-012/distfiles/

FLAVORS =		trial
FLAVOR ?=

MODULES =		devel/cargo
CONFIGURE_STYLE =	cargo
SEPARATE_BUILD =	Yes

WANTLIB +=		${MODCARGO_WANTLIB}

.if ${FLAVOR:Mtrial}
MODCARGO_FEATURES =	vt012-helperd/trial
.endif

# The module installs with "cargo install" from one package; this workspace has
# two, and the port installs the files itself.
do-install:
	${INSTALL_PROGRAM} ${MODCARGO_TARGET_DIR}/release/vt012-helperd ${PREFIX}/sbin/
	${INSTALL_PROGRAM} ${MODCARGO_TARGET_DIR}/release/vt012-client ${PREFIX}/bin/
	${INSTALL_DATA_DIR} ${PREFIX}/libexec/vt012 ${PREFIX}/share/vt012
	${INSTALL_SCRIPT} ${WRKSRC}/share/session-start ${WRKSRC}/share/session-reset \
	    ${PREFIX}/libexec/vt012/
	${INSTALL_DATA} ${WRKSRC}/share/xenodm-config ${PREFIX}/share/vt012/
	${INSTALL_SCRIPT} ${WRKSRC}/share/Xsetup_0 ${PREFIX}/share/vt012/

.include "crates.inc"

.include <bsd.port.mk>
