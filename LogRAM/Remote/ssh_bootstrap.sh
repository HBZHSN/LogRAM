set -eu
umask 077

case "$1" in
    python) worker=python ;;
    native)
        case "$(uname -m)" in
            x86_64) worker=linux-x64 ;;
            aarch64|arm64) worker=linux-arm64 ;;
            *) echo "Native SSH worker is unavailable for this Linux architecture." >&2; exit 1 ;;
        esac ;;
esac
printf '%s\n' "$worker"
IFS= read -r expected
force_upload=
case "$expected" in
    *" force") force_upload=1; expected=${expected% force} ;;
esac
case "$expected" in ''|*[!0123456789abcdef]*) exit 1 ;; esac
[ "${#expected}" -eq 64 ]

cache="${HOME:?}/.cache/logram-ssh"
mkdir -p -- "$cache"
[ -d "$cache" ] && [ -O "$cache" ] && [ ! -L "$cache" ]
chmod 700 -- "$cache"
file="$cache/$worker"
lock="$file.lock"

[ ! -L "$lock" ]
exec 9<>"$lock"
flock -x 9
matches_hash() {
    [ -f "$1" ] && [ ! -L "$1" ] || return 1
    actual=$(sha256sum < "$1") && [ "${actual%% *}" = "$expected" ]
}
if [ -z "$force_upload" ] && matches_hash "$file"; then
    printf 'cached\n'
else
    printf 'upload\n'
    IFS= read -r size
    case "$size" in ''|*[!0123456789]*) exit 1 ;; esac
    temporary=$(mktemp "$cache/$worker.XXXXXXXX")
    trap 'rm -f -- "$temporary"' EXIT
    trap 'exit 1' HUP INT TERM
    head -c "$size" > "$temporary"
    if ! matches_hash "$temporary"; then
        echo "SSH worker upload failed its SHA-256 check." >&2
        exit 1
    fi
    chmod 700 -- "$temporary"
    mv -fT -- "$temporary" "$file"
    trap - EXIT HUP INT TERM
fi
[ "$worker" = python ] || [ -x "$file" ] || chmod 700 -- "$file"

# Pin the verified inode before releasing the lock. Other clients may use another version.
exec 8<"$file" 9>&-
if [ "$worker" = python ]; then
    exec python3 -u -B "/proc/$$/fd/8"
fi
exec /proc/self/fd/8
