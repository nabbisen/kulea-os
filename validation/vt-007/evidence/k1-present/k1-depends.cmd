for p in /var/db/pkg/*; do sed -n "s|^@depend |${p##*/} |p" $p/+CONTENTS; done
