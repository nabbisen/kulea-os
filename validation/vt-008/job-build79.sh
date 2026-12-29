#!/bin/sh
# VT-008, design item 4, on vt008-b9 (a copy of the installed guest of OpenBSD
# 7.9 before the packages of the profile): kulea-test-daemon 0.1.0 of the
# series 79 is built from validation/vt-008/ports with the ports tree of 7.9,
# unsigned. It is signed on vt008-b (job-sign79.sh), which holds the key.
# The build runs as root, without the privilege separation of the ports
# framework: the guest serves this one build and is deleted with the task.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
W=/home/vt008-build
PROJ=/home/kulea-ports
echo "$SERVICE/pub/OpenBSD" >/etc/installurl
net_inv pkg-add-depends "pkg_add -I py3-atspi json-c" || end_run 1

mkdir -p $W $PROJ
cd $W || end_run 1
ftp -V -o SHA256.sig "$SERVICE/pub/OpenBSD/7.9/SHA256.sig" &&
    ftp -V -o ports.tar.gz "$SERVICE/pub/OpenBSD/7.9/ports.tar.gz" || end_run 1
signify -C -p /etc/signify/openbsd-79-base.pub -x SHA256.sig ports.tar.gz || end_run 1
(cd /usr && tar -xzf $W/ports.tar.gz) || end_run 1
rm -f /home/vt008-build/ports.tar.gz
tar -xf "$DIR/ports.tar" -C $PROJ || end_run 1
echo "PORTSDIR_PATH=/usr/ports:$PROJ" >>/etc/mk.conf
printf '60199 _kuleatest\t\t_kuleatest\t\tkulea/kulea-test-daemon\n' \
    >>/usr/ports/infrastructure/db/user.list

inv build "cd $PROJ/kulea/kulea-test-daemon && make KULEA_VERSION=0.1.0 package"
P=/usr/ports/packages/amd64/all/kulea-test-daemon-0.1.0.tgz
ls -l $P || end_run 1
cp $P "$O/" || end_run 1
pkg_info -f $P | grep -E '^@(name|depend|wantlib)'
end_run 0
