#!/bin/sh
# ufw-egress.sh NAME [--force]
#
# Managed by Ansible, do not edit.
#
# Apply the ufw route rules in /etc/ufw/egress-NAME.rules at the top of the
# forward chain, before the host's own route allows (sys_ufw_docker). The set is
# re-created in file order whenever its rules change or are missing (ufw
# reset). Comments and blank lines in the file do not count. Every rule carries
# the comment "egress-NAME", so other sets and the host's rules stay untouched.
set -eu
NAME=${1:?usage: ufw-egress.sh NAME [--force]}
case $NAME in *[!a-z0-9-]*) echo "bad name: $NAME" >&2; exit 2 ;; esac
TAG="egress-$NAME"
RULES="/etc/ufw/$TAG.rules"
STATE="/etc/ufw/$TAG.applied"

rules() {
    grep -v -e '^[[:space:]]*$' -e '^[[:space:]]*#' "$1" || true
}

want=$(rules "$RULES" | grep -c . || true)
have=$(ufw status | grep -c "# $TAG\$" || true)
if [ "${2:-}" != "--force" ] && [ -f "$STATE" ] && [ "$(rules "$RULES")" = "$(rules "$STATE")" ] && [ "$have" -eq "$want" ]; then
    echo "unchanged"
    exit 0
fi

ufw status numbered | sed -n "s/^\[ *\([0-9][0-9]*\)\].*# $TAG\$/\1/p" | sort -rn | while read -r n; do
    ufw --force delete "$n" >/dev/null
done

i=1
rules "$RULES" | while read -r rule; do
    total=$(ufw status numbered | grep -c '^\[' || true)
    if [ "$i" -le "$total" ]; then
        # shellcheck disable=SC2086
        ufw route insert "$i" $rule comment "$TAG" >/dev/null
    else
        # shellcheck disable=SC2086
        ufw route $rule comment "$TAG" >/dev/null
    fi
    i=$((i + 1))
done

cp "$RULES" "$STATE"
echo "applied $want rules"
