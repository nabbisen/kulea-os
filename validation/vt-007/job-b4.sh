#!/bin/sh
# VT-007, row B-4: what a change by dbupdate asks of running programs. On
# vt007-p against the stand-in, with the authority of the test in cert.pem
# only, so that dbupdate itself removes it: a program that still accepts the
# server afterwards holds the old certificates. The program is started before
# the update and connects again after it, in two ways: with libssl, having
# loaded cert.pem at its start, and with libtls, which reads the file when it
# connects. A program started after the update is the comparison.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/standin.sh"
begin_run
wait_relink
echo "=== row B-4"
standin_prepare "$SERVICE/pub/OpenBSD/dbupdates"
standin_trust file
standin_start
ls -l /usr/bin/cc /usr/include/tls.h
cat >/mnt/reader.c <<'C'
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <err.h>
#include <stdio.h>
#include <string.h>
#include <tls.h>
#include <unistd.h>
#include <openssl/err.h>
#include <openssl/ssl.h>
#include <openssl/x509_vfy.h>

#define NAME "ftp.openbsd.org"

static void
with_libssl(SSL_CTX *ctx, const char *when)
{
	struct sockaddr_in sin;
	SSL *ssl;
	int s;

	memset(&sin, 0, sizeof(sin));
	sin.sin_len = sizeof(sin);
	sin.sin_family = AF_INET;
	sin.sin_port = htons(443);
	sin.sin_addr.s_addr = inet_addr("127.0.0.1");
	if ((s = socket(AF_INET, SOCK_STREAM, 0)) == -1 ||
	    connect(s, (struct sockaddr *)&sin, sizeof(sin)) == -1)
		err(1, "connect");
	if ((ssl = SSL_new(ctx)) == NULL || SSL_set_fd(ssl, s) != 1 ||
	    SSL_set1_host(ssl, NAME) != 1 || SSL_set_tlsext_host_name(ssl, NAME) != 1)
		errx(1, "SSL_new");
	if (SSL_connect(ssl) == 1)
		printf("%s: libssl, certificates loaded at start: accepted\n", when);
	else
		printf("%s: libssl, certificates loaded at start: rejected: %s\n", when,
		    X509_verify_cert_error_string(SSL_get_verify_result(ssl)));
	SSL_free(ssl);
	close(s);
	ERR_clear_error();
}

static void
with_libtls(const char *when)
{
	struct tls *t;

	if ((t = tls_client()) == NULL || tls_configure(t, NULL) == -1)
		errx(1, "tls_client");
	if (tls_connect(t, NAME, "443") == 0 && tls_handshake(t) == 0)
		printf("%s: libtls, file read at this connection: accepted\n", when);
	else
		printf("%s: libtls, file read at this connection: rejected: %s\n", when,
		    tls_error(t));
	tls_free(t);
}

int
main(int argc, char *argv[])
{
	SSL_CTX *ctx;

	setvbuf(stdout, NULL, _IOLBF, 0);
	if ((ctx = SSL_CTX_new(TLS_client_method())) == NULL)
		errx(1, "SSL_CTX_new");
	SSL_CTX_set_verify(ctx, SSL_VERIFY_PEER, NULL);
	if (SSL_CTX_load_verify_locations(ctx, "/etc/ssl/cert.pem", NULL) != 1)
		errx(1, "cert.pem not loaded");
	with_libssl(ctx, "at its start");
	with_libtls("at its start");
	if (argc > 1) {
		while (access(argv[1], F_OK) == -1)
			sleep(1);
		with_libssl(ctx, "after the update");
		with_libtls("after the update");
	}
	return 0;
}
C
cc -Wall -o /mnt/reader /mnt/reader.c -ltls -lssl -lcrypto 2>&1 | tee "$O/b4-compile.txt"
[ -x /mnt/reader ] || end_run 1
db_state before
/mnt/reader /mnt/go >"$O/b4-started-before.txt" 2>&1 &
reader=$!
sleep 5
cat "$O/b4-started-before.txt"
inv b4-run 'dbupdate'
db_state after
touch /mnt/go
_w=0
while kill -0 "$reader" 2>/dev/null && [ "$_w" -lt 60 ]; do sleep 1; _w=$((_w + 1)); done
kill "$reader" 2>/dev/null
/mnt/reader >"$O/b4-started-after.txt" 2>&1
echo "--- started before the update"
cat "$O/b4-started-before.txt"
echo "--- started after the update"
cat "$O/b4-started-after.txt"
standin_log
end_run 0
