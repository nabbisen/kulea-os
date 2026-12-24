# VT-007: the stand-in for ftp.openbsd.org inside the guest, for dbupdate(8),
# which takes no other source. An exception to H-005-01, section 9, item 4,
# that the project owner accepted on 2026-12-24: in a guest whose changes are
# discarded, the name points at the guest itself, httpd(8) of the guest
# serves, and a certificate authority of the test is trusted. Read after
# lib7.sh, and only by a run that does not record the state of its guest.
#
# The limits of the stand-in:
#   - one authority, constrained to the name ftp.openbsd.org, valid two days;
#     its key is on a memory filesystem and is removed after one signature;
#   - httpd(8) listens on 127.0.0.1 only;
#   - dbupdate(8) and the key with which it verifies are unchanged; the files
#     served are those of the local copy, or for a failure the changed copy.
# What it does not show: the certificate chain, the server, and the name
# resolution of ftp.openbsd.org itself.
#
#   standin_prepare SOURCE   SOURCE: a URL of the rig with 80/SHA256.sig and
#                            dbupdates.tgz
#   standin_trust both|file  "file": into /etc/ssl/cert.pem only; "both": into
#                            /etc/ssl/cert.local.pem too, which dbupdate(8)
#                            puts before the certificates that it installs
#   standin_start
#   standin_log              the access log of httpd into $O
#   db_state NAME            what dbupdate(8) changes, as read in the guest

STANDIN=/var/www/htdocs/vt007/pub/OpenBSD/dbupdates
CA=/mnt/ca

standin_fetch() {
	mkdir -p "$STANDIN/80"
	for _f in 80/SHA256.sig dbupdates.tgz; do
		ftp -Vo "$STANDIN/$_f" "$1/$_f" >/dev/null 2>&1 || {
			echo "stand-in: $1/$_f not retrieved"
			end_run 1
		}
	done
}

standin_prepare() {
	sha256 /usr/sbin/dbupdate | tee "$O/standin-dbupdate.txt"
	standin_fetch "$1"
	(cd "$STANDIN" && sha256 80/SHA256.sig dbupdates.tgz) | tee "$O/standin-files.txt"
	mkdir -p -m 700 "$CA"
	cat >"$CA/openssl.cnf" <<'EOF'
[req]
distinguished_name = dn
prompt = no
[dn]
CN = VT-007 test authority
[ca]
basicConstraints = critical,CA:TRUE,pathlen:0
keyUsage = critical,keyCertSign,cRLSign
nameConstraints = critical,permitted;DNS:ftp.openbsd.org
subjectKeyIdentifier = hash
[server]
basicConstraints = critical,CA:FALSE
keyUsage = critical,digitalSignature
extendedKeyUsage = serverAuth
subjectAltName = DNS:ftp.openbsd.org
EOF
	(
		umask 077
		cd "$CA" || exit 1
		openssl ecparam -name prime256v1 -genkey -noout -out ca.key &&
		openssl req -x509 -new -key ca.key -sha256 -days 2 -config openssl.cnf -extensions ca -out ca.crt &&
		openssl ecparam -name prime256v1 -genkey -noout -out server.key &&
		openssl req -new -key server.key -config openssl.cnf -subj /CN=ftp.openbsd.org -out server.csr &&
		openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -sha256 -days 2 \
		    -extfile openssl.cnf -extensions server -out server.crt
	) || { echo "stand-in: the certificates were not made"; end_run 1; }
	rm -f "$CA/ca.key"
	echo "stand-in: files of the authority: $(ls "$CA" | tr '\n' ' ')"
	echo "127.0.0.1 ftp.openbsd.org" >>/etc/hosts
	cat >/etc/httpd.conf <<'EOF'
server "ftp.openbsd.org" {
	listen on 127.0.0.1 tls port 443
	tls {
		certificate "/mnt/ca/server.crt"
		key "/mnt/ca/server.key"
	}
	root "/htdocs/vt007"
}
EOF
}

standin_trust() {
	cat "$CA/ca.crt" >>/etc/ssl/cert.pem
	if [ "$1" = both ]; then
		cp "$CA/ca.crt" /etc/ssl/cert.local.pem
		chmod 644 /etc/ssl/cert.local.pem
	fi
}

standin_start() {
	rcctl -f start httpd || { echo "stand-in: httpd did not start"; end_run 1; }
}

standin_log() {
	cp /var/www/logs/access.log "$O/standin-access.txt" 2>/dev/null
	echo "--- requests that the stand-in served"
	cat "$O/standin-access.txt" 2>/dev/null
}

db_state() {
	{
		echo "certificates in /etc/ssl/cert.pem: $(grep -c 'BEGIN CERTIFICATE' /etc/ssl/cert.pem)"
		echo "of them the authority of the test: $(grep -cxF "$(sed -n 3p "$CA/ca.crt")" /etc/ssl/cert.pem)"
		sha256 /etc/ssl/cert.pem
		echo "files under /usr/share/zoneinfo: $(find /usr/share/zoneinfo -type f | wc -l | tr -d ' ')," \
		    "SHA256 over their contents in the order of the names:" \
		    "$(find /usr/share/zoneinfo -type f | sort | xargs cat | sha256)"
		ls -l /var/dbupdate 2>&1
	} | tee "$O/db-$1.txt"
}
