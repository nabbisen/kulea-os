pkg_info -f "$(ls /var/db/pkg | grep "^python-3")" | grep -E "^@(name|signer|digital-signature)"
