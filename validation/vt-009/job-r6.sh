#!/bin/sh
# VT-009, row R-6, on vt009-d from its recorded state: the forms of the
# listing of a repository (file "param": CASE).
#   autoindex      httpd(8) of the guest on 127.0.0.1 lists the directory
#   absolute       the listing of the rig with links that are absolute paths
#                  to another directory of the service
#   ghost          the listing names a package file that is not there
#   https          httpd(8) with a certificate of a test authority made in the
#                  guest: once without, once with that authority in the
#                  certificate file of the guest
# Nothing of the authority leaves the guest, and no other row runs on it.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib9.sh"
. "$DIR/lib9d.sh"
. "$DIR/param"
begin_run
wait_relink
echo "=== case $CASE"

P=kulea-test-daemon-0.1.0.tgz
list_before

# the package of the test repository "s80" in a directory of httpd(8)
htdocs() {
	mkdir -p /var/www/htdocs/repo/$R/$A
	ftp -Vo /var/www/htdocs/repo/$R/$A/$P "$(repository s80)$P" || end_run 1
}

stop_httpd() {
	cp /var/www/logs/access.log "$O/httpd-access.txt" 2>/dev/null
	rcctl -f stop httpd >/dev/null
}

case $CASE in
autoindex)
	htdocs
	cat >/etc/httpd.conf <<EOF
server "localhost" {
	listen on 127.0.0.1 port 80
	root "/htdocs"
	directory auto index
}
EOF
	cp /etc/httpd.conf "$O/httpd-conf.txt"
	rcctl -f start httpd || end_run 1
	ftp -Vo "$O/listing.txt" "http://127.0.0.1/repo/$R/$A/"
	measure $CASE-a
	net_inv add "PKG_PATH=http://127.0.0.1/repo/%v/%a/:$OFFICIAL $add kulea-test-daemon"
	measure $CASE-b
	stop_httpd
	;;
absolute | ghost)
	ftp -Vo "$O/listing.txt" "$(repository $CASE)"
	measure $CASE-a
	net_inv add "PKG_PATH=$(repository $CASE):$OFFICIAL $add kulea-test-daemon"
	measure $CASE-b
	;;
https)
	htdocs
	(
		cd /tmp &&
		    echo 'basicConstraints=critical,CA:TRUE' >ca.ext &&
		    echo 'subjectAltName=DNS:localhost' >srv.ext &&
		    openssl req -new -newkey rsa:2048 -nodes -keyout ca.key -out ca.csr \
		    -subj /CN=kulea-test-authority &&
		    openssl x509 -req -in ca.csr -signkey ca.key -days 30 -extfile ca.ext \
		    -out ca.crt &&
		    openssl req -new -newkey rsa:2048 -nodes -keyout /etc/ssl/private/localhost.key \
		    -out srv.csr -subj /CN=localhost &&
		    openssl x509 -req -in srv.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
		    -days 30 -extfile srv.ext -out /etc/ssl/localhost.crt
	) >/tmp/openssl.log 2>&1 || end_run 1
	cat >/etc/httpd.conf <<EOF
server "localhost" {
	listen on 127.0.0.1 tls port 443
	root "/htdocs"
	directory auto index
	tls certificate "/etc/ssl/localhost.crt"
	tls key "/etc/ssl/private/localhost.key"
}
EOF
	cp /etc/httpd.conf "$O/httpd-conf.txt"
	rcctl -f start httpd || end_run 1
	pp="https://localhost/repo/%v/%a/:$OFFICIAL"
	measure $CASE-a
	net_inv without "PKG_PATH=$pp $add kulea-test-daemon"
	measure $CASE-b
	pkg_info -q | sort >"$O/installed-without.txt"
	cat /tmp/ca.crt >>/etc/ssl/cert.pem
	echo "the test authority was added to /etc/ssl/cert.pem" >"$O/added.txt"
	net_inv with "PKG_PATH=$pp $add kulea-test-daemon"
	measure $CASE-c
	stop_httpd
	;;
*) end_run 1 ;;
esac
read_back
recorded kulea-test-daemon >"$O/recorded.txt"
cat "$O/recorded.txt"
end_run 0
