# VT-017, H-003-05: the port of the prototype. Test data of the validation
# task; it never becomes a component of the product. In the build host it lies
# in /usr/ports/mystuff/x11/vt017-proto. Its distribution file is made by
# validation/vt-017/40-port.py from validation/vt-017/source, and the crates
# are those of the lock file in it (crates.inc, distinfo).

COMMENT =		GTK 4 prototype of the validation task VT-017

DISTNAME =		vt017-proto-0.1.0
CATEGORIES =		x11

# Test data of the kulea OS project
PERMIT_PACKAGE =	Yes

# The service of the rig, which offers the distribution file to the guest
SITES =			http://10.0.2.100/vt-017/distfiles/

MODULES =		devel/cargo
CONFIGURE_STYLE =	cargo
SEPARATE_BUILD =	Yes

WANTLIB +=		${MODCARGO_WANTLIB} cairo gdk_pixbuf-2.0 gio-2.0 glib-2.0
WANTLIB +=		gobject-2.0 graphene-1.0 gtk-4 pango-1.0

LIB_DEPENDS =		x11/gtk+4

# The module installs with "cargo install"; the package holds the program only.
do-install:
	${INSTALL_PROGRAM} ${MODCARGO_TARGET_DIR}/release/vt017-proto ${PREFIX}/bin/

.include "crates.inc"

.include <bsd.port.mk>
