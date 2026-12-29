# VT-008: copy of VT-009. The fragment that the test ports share (ADR-0021, section 6,
# rule 4). Test data of the validation task.
#
# The version of a build is defined here once. A later build of the same
# port names its version on the command line: make KULEA_VERSION=0.2.0

KULEA_VERSION ?=	0.1.0

CATEGORIES =		kulea

# One checksum file for each version: the framework refuses a distinfo that
# holds a file which the build does not need
CHECKSUM_FILE =		${.CURDIR}/distinfo-${KULEA_VERSION}

# Test data of the kulea OS project
PERMIT_PACKAGE =	Yes

# The service of the rig, which offers the distribution files to the guest
SITES =			http://10.0.2.100/vt-008/distfiles/
