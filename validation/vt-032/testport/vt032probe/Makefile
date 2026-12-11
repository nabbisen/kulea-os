# VT-032, step 3, WP-2: the test port. Test data of the validation task;
# it never becomes a component of the product. In the build host it lies
# in /usr/ports/mystuff/misc/vt032probe. Its distribution file is made by
# validation/vt-032/95-distfile.py from validation/vt-032/testport/source.

COMMENT =	test program of the validation task VT-032

DISTNAME =	vt032probe-1.0
CATEGORIES =	misc

# Test data of the kulea OS project
PERMIT_PACKAGE =	Yes

WANTLIB =	c

# The service of the rig, which offers the distribution file to the guest
SITES =		http://10.0.2.100/vt-032/distfiles/

do-install:
	${INSTALL_PROGRAM} ${WRKBUILD}/vt032probe ${PREFIX}/bin/

.include <bsd.port.mk>
