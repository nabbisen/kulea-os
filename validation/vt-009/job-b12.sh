#!/bin/sh
# VT-009, rows B-1 and B-2, on vt009-b from its recorded state: a port in a
# directory outside /usr/ports built by the framework of the release, the
# values of PORTSDIR_PATH, what the directory must be, the account registry
# with no, with another, and with the right line, and the comparison of
# /usr/ports/infrastructure with the archive of the release. The builds run
# as in VT-032: the user tester runs make through su(1), and the framework
# changes to _pfetch and _pbuild.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9b.sh"
begin_run
ports_unpack
PORT=$PROJ/kulea/kulea-test-daemon
ls -lR $PROJ >"$O/project-ports.txt"
ARCH_TREE=/mnt/arch

echo "=== the reference: the archive of the release"
mkdir -p $ARCH_TREE/dl
for f in SHA256.sig ports.tar.gz; do
	ftp -V -o $ARCH_TREE/dl/$f "$SERVICE/pub/OpenBSD/$R/$f"
done
(cd $ARCH_TREE/dl && signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig ports.tar.gz) \
    >"$O/reference.txt" 2>&1 || { cat "$O/reference.txt"; end_run 1; }
(cd $ARCH_TREE && tar -xzf dl/ports.tar.gz ports/infrastructure) || end_run 1
cat "$O/reference.txt"

# compare LABEL: every object of /usr/ports/infrastructure against the
# archive, by path, by checksum for files, and by target for links.
listing() {
	(cd "$1" && find . -type f -exec sha256 -r {} + | sort -k 2
	find . -type l | sort | while read l; do echo "link $l $(readlink "$l")"; done
	find . -type d | sort | sed 's/^/dir /')
}
compare() {
	listing $ARCH_TREE/ports/infrastructure >/mnt/ref.list
	listing /usr/ports/infrastructure >/mnt/tree.list
	{
		echo "objects in the archive: $(wc -l </mnt/ref.list | tr -d ' '); in the tree:" \
		    "$(wc -l </mnt/tree.list | tr -d ' ')"
		if diff /mnt/ref.list /mnt/tree.list; then
			echo "no difference"
		fi
	} >"$O/$1-compare.txt"
	echo "--- comparison $1"
	cat "$O/$1-compare.txt"
}
compare before

set_path "$FULL"
inv fix-permissions "cd $PORT && make fix-permissions" || end_run 1
for p in kulea-test-config kulea-test-same kulea-test-clash official-name; do
	(cd $PROJ/kulea/$p && make KULEA_VERSION=0.1.0 fix-permissions >>"$O/fix-permissions-others.txt" 2>&1)
done

echo "=== row B-2: the account registry"
grep -c '_kuleatest' $REGISTRY >"$O/registry-before.txt"
inv b2-without "su tester -c 'cd $PORT && make package'"
ls /usr/ports/packages/$A/all/ >"$O/b2-without-packages.txt" 2>&1
clean_port $PORT
registry_line 60198
inv b2-other "su tester -c 'cd $PORT && make package'"
ls /usr/ports/packages/$A/all/ >"$O/b2-other-packages.txt" 2>&1
clean_port $PORT
registry_remove
registry_line 60199
inv b2-with "su tester -c 'cd $PORT && make package'"
ls -l /usr/ports/packages/$A/all/ >"$O/b2-with-packages.txt" 2>&1
grep '_kuleatest' $REGISTRY >"$O/b2-line.txt"
diff $ARCH_TREE/ports/infrastructure/db/user.list $REGISTRY >"$O/b2-registry-diff.txt"
cat "$O/b2-registry-diff.txt"
compare b2-with-line
inv b1-pkgpath "su tester -c 'cd $PORT && make show=\"PKGPATH PORTSDIR_PATH CATEGORIES FULLPKGNAME\"'"
inv b1-packing-list "pkg_info -f /usr/ports/packages/$A/all/kulea-test-daemon-0.1.0.tgz"
clean_port $PORT

echo "=== row B-1: PORTSDIR_PATH"
unset_path
inv b1-unset "su tester -c 'cd $PORT && make package'"
clean_port $PORT
set_path "$PROJ"
inv b1-project-only "su tester -c 'cd $PORT && make package'"
clean_port $PORT
unset_path
inv b1-environment "su tester -c 'cd $PORT && PORTSDIR_PATH=$FULL make package'"
su tester -c "cd $PORT && PORTSDIR_PATH=$FULL make clean=all" >>"$O/clean.txt" 2>&1
set_path "$FULL"

echo "=== row B-1: the directory and the category"
mkdir -p /home/kulea-flat
cp -R $PROJ/kulea/kulea-test-clash /home/kulea-flat/
cp $PROJ/kulea/Makefile.inc /home/kulea-flat/
set_path "$FULL:/home/kulea-flat"
FLAT=/home/kulea-flat/kulea-test-clash
(cd $FLAT && make fix-permissions >>"$O/fix-permissions-others.txt" 2>&1)
inv b1-no-category "su tester -c 'cd $FLAT && make show=\"PKGPATH CATEGORIES\" && make package'"
clean_port $FLAT
set_path "$FULL"
chown -R tester:tester $PROJ
chmod 700 $PROJ
inv b1-unreadable "su tester -c 'cd $PORT && make package'"
ls /usr/ports/packages/$A/all/ >"$O/b1-unreadable-packages.txt" 2>&1
chmod 755 $PROJ
chown -R root:wheel $PROJ
clean_port $PORT

registry_remove
compare after
end_run 0
