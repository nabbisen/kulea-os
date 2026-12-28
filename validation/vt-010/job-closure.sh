#!/bin/sh
# VT-010, WP-1 (H-005-04), in vt010-s from its recorded state: what the
# packages of the names of names.txt depend on, from the official package
# sqlports, which holds the ports tree of the release as a database. The job
# writes the run dependencies and the library dependencies of the closure of
# all names together; 30-closure.py computes each set from them. It also
# writes, of every package of that closure that the service holds, what its
# packing list depends on, as a second source. Nothing that the job installs
# stays: the run is a snapshot.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
. "$DIR/lib10.sh"
begin_run
wait_relink
PKG_PATH=$OFFICIAL pkg_add -I sqlite3 sqlports || end_run 1
db=/usr/local/share/sqlports
pkg_info -q | grep -E '^(sqlite3|sqlports)-' >"$O/tools.txt"
ls -l $db | awk '{print "database: " $5 " bytes"}' >>"$O/tools.txt"
grep -v '^#' "$DIR/names.txt" | cut -d'|' -f2 | sort -u >/tmp/roots
[ -s /tmp/roots ] || { echo "no names.txt in the job"; end_run 1; }
# In the database, _Depends.Type 0 is a library dependency, 1 a run dependency,
# 2 a build and 3 a test dependency: the job takes 0 and 1, and states the
# counts of all four. It reads the tables and not the view Depends: the view
# joins the path of a dependency as if every path were the canonical one of its
# port, and so has no row for a dependency on an alias, as
# devel/gettext,-runtime is. The counts of those rows are written too.
cat >/tmp/query.sql <<'SQL'
.bail on
CREATE TEMP TABLE roots(name TEXT);
.import /tmp/roots roots
CREATE TEMP TABLE pn AS SELECT DISTINCT FullPkgPath AS path, FULLPKGNAME AS name FROM Ports;
CREATE INDEX temp.pn1 ON pn(path);
CREATE INDEX temp.pn2 ON pn(name);
CREATE TEMP TABLE dep AS SELECT DISTINCT a.FullPkgPath AS path, t.FullPkgPath AS needs, d.Type AS type, d.PkgSpec AS spec, d.FullDepends AS full FROM _Depends d JOIN _Paths s ON s.Id = d.FullPkgPath JOIN _Paths a ON a.Canonical = s.Canonical JOIN _Paths t ON t.Id = d.DependsPath WHERE d.Type IN ('0', '1');
CREATE INDEX temp.dep1 ON dep(path);
CREATE TEMP TABLE closure AS
  WITH RECURSIVE c(name) AS (
    SELECT name FROM roots
    UNION
    SELECT b.name FROM c JOIN pn a ON a.name = c.name JOIN dep d ON d.path = a.path JOIN pn b ON b.path = d.needs
  ) SELECT name FROM c;
.mode list
.separator |
.output /mnt/o/roots.txt
SELECT r.name, group_concat(p.path, ' ') FROM roots r LEFT JOIN pn p ON p.name = r.name GROUP BY r.name ORDER BY r.name;
.output /mnt/o/edges.txt
SELECT DISTINCT a.name, b.name, d.type, d.full FROM closure c JOIN pn a ON a.name = c.name JOIN dep d ON d.path = a.path JOIN pn b ON b.path = d.needs ORDER BY a.name, b.name, d.type;
.output /mnt/o/types.txt
SELECT Type, count(*) FROM _Depends GROUP BY Type;
SELECT 'without a row in the view Depends, type ' || d.Type, count(*) FROM _Depends d WHERE NOT EXISTS (SELECT 1 FROM _Paths p WHERE p.Canonical = d.DependsPath) GROUP BY d.Type;
.output stdout
SELECT 'names in the closure of all roots: ' || count(*) FROM closure;
SQL
sqlite3 -readonly $db </tmp/query.sql >"$O/query.txt" 2>"$O/query.err" || { cat "$O/query.err"; end_run 1; }
cat "$O/tools.txt" "$O/query.txt" "$O/types.txt" "$O/roots.txt"
wc -l "$O/edges.txt"
# The second source: of each release package of the closure, and of each
# updated package of the service, the default names of the lines @depend. A
# package that the service does not hold is written with "-".
{
	cut -d'|' -f1,2 "$O/edges.txt" | tr '|' '\n'
	cat /tmp/roots
} | sort -u >/tmp/closure
STABLE=${OFFICIAL%packages/amd64/}packages-stable/amd64/
ftp -V -o - "$STABLE" 2>/dev/null | grep -o '[A-Za-z0-9][^"<>/ ]*\.tgz' | sort -u >/tmp/stable
plist() {
	# plist KIND NAME DIRECTORY
	if pkg_info -f "$3$2.tgz" >/tmp/plist 2>/dev/null && grep -q '^@name ' /tmp/plist; then
		echo "$1|$2|+"
		sed -n "s/^@depend [^:]*:[^:]*:/$1|$2|/p" /tmp/plist
	else
		echo "$1|$2|-"
	fi
}
while read -r name; do
	plist release "$name" "$OFFICIAL"
done </tmp/closure >"$O/plists.txt"
sed 's/\.tgz$//' /tmp/stable | while read -r name; do
	plist updated "$name" "$STABLE"
done >>"$O/plists.txt"
echo "packing lists read: $(grep -c '|+$' "$O/plists.txt"), not held: $(grep -c '|-$' "$O/plists.txt")"
end_run 0
