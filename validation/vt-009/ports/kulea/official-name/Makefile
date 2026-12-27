# VT-009: a package under the name of an official package that the guest has
# installed (xfce4-xkb), with a higher version and one file (rows S-4, R-3,
# R-4). It breaks ADR-0005 on purpose and is never installed outside the rig.
#
# By default it carries the package path of the official port, as a package
# built from that port does; make KULEA_OWN_PKGPATH=Yes leaves it at the path
# of this port.

COMMENT =	test package under an official name (VT-009)

PKGNAME =	xfce4-xkb-99.0
DISTNAME =	official-name-${KULEA_VERSION}
PKG_ARCH =	*

KULEA_OWN_PKGPATH ?=	No
.if ${KULEA_OWN_PKGPATH:L} != "yes"
FULLPKGPATH =	x11/xfce4/xfce4-xkb
.endif

NO_BUILD =	Yes
NO_TEST =	Yes

do-install:
	${INSTALL_DATA_DIR} ${PREFIX}/share/examples/kulea-test-official-name
	${INSTALL_DATA} ${WRKSRC}/marker \
	    ${PREFIX}/share/examples/kulea-test-official-name/

.include <bsd.port.mk>
