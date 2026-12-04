#!/bin/sh
# The first start of the PostgreSQL 18 database, beside the PostgreSQL 16
# database of an earlier RouterFleet (mounted read-only at the legacy path):
# the database is moved by itself - export, import, every table compared - and
# only then started. The old volume is never changed: this copies its files to
# a working folder (as root: they belong to another user id), and
# rf-migrate-initdb.sh does the move while the new database is created.
#
# RF_AUTO_MIGRATE=0 keeps the database waiting for scripts/migrate-database.sh
# instead; the script sets RF_MIGRATION=1 for the start it makes itself. A move
# that did not finish leaves a marker: the database then refuses to start,
# never on half the data.
set -eu
root=/var/lib/postgresql
data="${PGDATA:-$root/18/docker}"
legacy=$root-legacy
copy=$root/rf-pg16-copy
marker=$root/rf-migration-incomplete

say() { echo "RouterFleet: $*" >&2; }
manual() {
    cat >&2 <<EOT
RouterFleet: In the folder of the compose file, on the host (not in a container):
RouterFleet:   mkdir -p scripts
RouterFleet:   wget -O scripts/migrate-database.sh https://raw.githubusercontent.com/alessiobravi/routerfleet_improved/main/scripts/migrate-database.sh
RouterFleet:   chmod +x scripts/migrate-database.sh
RouterFleet:   ./scripts/migrate-database.sh
RouterFleet: Ports 80 or 443 taken by another web server? Set HTTP_PORT and HTTPS_PORT in .env first.
RouterFleet: Or go back: the previous compose file, then docker compose up -d.
RouterFleet: (docs/upgrading.md, 'Moving to PostgreSQL 18')
EOT
}

# --- A compose file from before 0.24 (0.10 to 0.23) ---------------------------
# Its one volume is mounted at /var/lib/postgresql/data and holds the
# PostgreSQL 16 database of the image it used to pull under this same name.
# PostgreSQL 18 is created beside it, in pg18/ inside that volume; the move is
# the same as below (copy, export, import, every table compared), and once it
# is verified the PostgreSQL 16 files are removed (rf-migrate-initdb.sh). Every
# later start runs PostgreSQL 18 from pg18/. The official entrypoint's check for
# old data only looks when PGDATA is its default, which it is not here.
old=/var/lib/postgresql/data
if awk -v m="$old" '$5 == m { found = 1 } END { exit !found }' /proc/self/mountinfo 2>/dev/null; then
    export PGDATA="$old/pg18"
    work="$old/.rf-move"
    if [ -e "$work/rf-migration-incomplete" ]; then
        say "the move of the PostgreSQL 16 database to PostgreSQL 18 did not complete, so the"
        say "database is not started. The PostgreSQL 16 database was not changed; the reason"
        say "is in the log of the attempt, above. To try again, on the host:"
        say "  docker compose run --rm --no-deps --entrypoint sh routerfleet-postgres -c 'rm -rf $old/pg18 $work'"
        say "  docker compose up -d"
        say "To go back meanwhile: image: postgres:16 for routerfleet-postgres in the compose"
        say "file (the same PostgreSQL 16), then docker compose up -d. (docs/upgrading.md)"
        exit 1
    fi
    if [ ! -s "$PGDATA/PG_VERSION" ] && [ -s "$old/PG_VERSION" ]; then
        version="$(cat "$old/PG_VERSION")"
        if [ "$version" != "16" ]; then
            say "the database in this volume is PostgreSQL $version; only PostgreSQL 16 is moved"
            say "automatically. Nothing was changed. (docs/upgrading.md)"
            exit 1
        fi
        size_kb=$(( $(du -sk "$old" | cut -f1) - $( { du -sk "$old/pg18" "$work" 2>/dev/null || true; } | awk '{s += $1} END {print s + 0}') ))
        free_kb="$(df -Pk "$old" | awk 'NR == 2 {print $4}')"
        if [ "$free_kb" -lt $((size_kb * 3)) ]; then
            say "the PostgreSQL 16 database ($((size_kb / 1024)) MB) is to be moved to PostgreSQL 18, which needs"
            say "about $((size_kb * 3 / 1024)) MB free; there are $((free_kb / 1024)) MB. Nothing was changed."
            exit 1
        fi
        say "moving the PostgreSQL 16 database to PostgreSQL 18 (the update of a compose file"
        say "from before 0.24); the PostgreSQL 16 files are removed once the move is verified."
        rm -rf "$PGDATA" "$work"
        mkdir -p "$work/rf-pg16-copy"
        for entry in "$old"/* "$old"/.[!.]*; do
            [ -e "$entry" ] || continue
            case "${entry##*/}" in pg18|.rf-move|lost+found) continue ;; esac
            cp -a "$entry" "$work/rf-pg16-copy/"
        done
        rm -f "$work/rf-pg16-copy/postmaster.pid"
        # PostgreSQL 18 runs as another user id than the PostgreSQL 16 image did:
        # the volume is handed to it, so it can work beside the old files and remove
        # them once moved (the PostgreSQL 16 image hands them back if ever started)
        chown -R postgres:postgres "$old"
        chmod 700 "$old" "$work/rf-pg16-copy"
        export RF_AUTO_MIGRATION=1 RF_WORK="$work" RF_OLD_LAYOUT="$old"
    else
        # Moved already, or a new installation: the folder must be PostgreSQL 18's
        chown postgres:postgres "$old" && chmod 700 "$old"
    fi
    exec docker-entrypoint.sh "$@"
fi

# The PostgreSQL 16 names, from the shared list (rf-pg16-names)
remove_pg16() {
    grep -v '^#' /usr/local/share/rf-pg16-names | while read -r name; do
        [ -n "$name" ] && rm -rf "${1:?}/$name"
    done
}
writable() { ( : > "$1/.rf-write-test" ) 2>/dev/null && rm -f "$1/.rf-write-test"; }

if [ -e "$marker" ]; then
    say "the move of the PostgreSQL 16 database did not complete, so this database is not"
    say "started. The old database was not changed. To try again: docker compose down,"
    say "docker volume rm <project>_postgres18_data, docker compose up -d. The reason is in"
    say "the log of the attempt, above. Or move it with the script:"
    manual
    exit 1
fi

if [ ! -s "$data/PG_VERSION" ] && [ -s "$legacy/PG_VERSION" ] && [ "${RF_MIGRATION:-}" != "1" ]; then
    version="$(cat "$legacy/PG_VERSION")"
    if [ "${RF_AUTO_MIGRATE:-1}" = "0" ] || [ "$version" != "16" ]; then
        say "the database of an earlier version (PostgreSQL $version) is"
        say "still to be moved to PostgreSQL 18. Nothing was changed."
        manual
        exit 1
    fi
    need_kb="$(du -sk "$legacy" | cut -f1)"
    free_kb="$(df -Pk "$root" | awk 'NR == 2 {print $4}')"
    if [ "$free_kb" -lt $((need_kb * 3)) ]; then
        say "the PostgreSQL 16 database ($((need_kb / 1024)) MB) is to be moved to PostgreSQL 18, which needs"
        say "about $((need_kb * 3 / 1024)) MB free; there are $((free_kb / 1024)) MB. Nothing was changed."
        exit 1
    fi
    say "moving the PostgreSQL 16 database to PostgreSQL 18 - the old one is not changed."
    rm -rf "$copy"
    cp -a "$legacy" "$copy"
    rm -f "$copy/postmaster.pid"
    chown -R postgres:postgres "$copy"
    chmod 700 "$copy"
    export RF_AUTO_MIGRATION=1
    # Mounted writable (the compose file of 0.50 on): handed to PostgreSQL 18's
    # user, so the move removes the PostgreSQL 16 files once it is verified
    if writable "$legacy"; then
        chown -R postgres:postgres "$legacy"
        export RF_OLD_LAYOUT="$legacy"
    fi
elif [ -s "$data/PG_VERSION" ] && [ -s "$legacy/PG_VERSION" ]; then
    # PostgreSQL 16 files beside a PostgreSQL 18 database. Removed only with the
    # record a verified move leaves (rf-moved-from-pg16, since 0.50) - never on
    # a guess: an old volume attached later was never moved
    if [ ! -e "$root/rf-moved-from-pg16" ]; then
        say "a PostgreSQL 16 database is mounted beside this PostgreSQL 18 database, with no"
        say "record that it was moved here (moves before 0.50 left none). It is left as it"
        say "is. Once sure it was moved: remove the line '- postgres_data:/var/lib/postgresql-legacy'"
        say "from the compose file, docker compose up -d, then docker volume rm <project>_postgres_data."
    elif writable "$legacy"; then
        remove_pg16 "$legacy"
        rm -f "$root/rf-moved-from-pg16"
        say "the PostgreSQL 16 database, moved and verified before, was removed from the old volume."
    else
        say "the PostgreSQL 16 database was moved already; its files are still in the old"
        say "volume, mounted read-only. To remove them: take the current compose file (it"
        say "mounts the volume writable, and they are removed at the next start), or remove"
        say "the line '- postgres_data:/var/lib/postgresql-legacy:ro' from the compose file,"
        say "docker compose up -d, then docker volume rm <project>_postgres_data."
    fi
fi
exec docker-entrypoint.sh "$@"
