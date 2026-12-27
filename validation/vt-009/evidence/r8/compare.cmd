while read p f; do pkg_locate "$f" | awk -F: -v f="$f" -v p="$p" '$NF == f { print p " " f " is in " $1 }'; done </mnt/o/paths.txt
