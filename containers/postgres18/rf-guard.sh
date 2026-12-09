#!/bin/sh
# Before the official entrypoint: the layouts a RouterFleet database volume can
# have, and what remains of PostgreSQL 16.
#
# The image no longer carries PostgreSQL 16 (0.51): a PostgreSQL 16 database is
# never opened here. One still waiting to be moved keeps the database from
# starting - nothing is changed - and the log says how to move it with
# scripts/migrate-database.sh, which reads it with the official postgres:16
# image. The script starts this image once with RF_MIGRATION=1, to import.
#
# What a verified move left behind is removed: the PostgreSQL 16 files beside a
# moved database, when the move recorded itself (rf-moved-from-pg16) and the
# old volume may be written. Never on a guess.
set -eu
root=/var/lib/postgresql
data="${PGDATA:-$root/18/docker}"
legacy=$root-legacy
old=$root/data

say() { echo "RouterFleet: $*" >&2; }
script_steps() {
    cat >&2 <<EOT
RouterFleet: Move it with the script - in the folder of the compose file, on the host:
RouterFleet:   1. the current compose file (it keeps this database as the old one):
RouterFleet:      cp docker-compose.yml docker-compose.yml.before
RouterFleet:      wget -O docker-compose.yml https://raw.githubusercontent.com/alessiobravi/routerfleet_improved/main/docker-compose.yml
RouterFleet:   2. the script, then run it:
RouterFleet:      mkdir -p scripts
RouterFleet:      wget -O scripts/migrate-database.sh https://raw.githubusercontent.com/alessiobravi/routerfleet_improved/main/scripts/migrate-database.sh
RouterFleet:      chmod +x scripts/migrate-database.sh && ./scripts/migrate-database.sh
RouterFleet: Ports 80 or 443 taken by another web server? Set HTTP_PORT and HTTPS_PORT in .env first.
RouterFleet: Meanwhile, the way back: image postgres:16 for routerfleet-postgres (the same
RouterFleet: PostgreSQL 16), then docker compose up -d. (docs/upgrading.md, 'Moving to PostgreSQL 18')
EOT
}
# The PostgreSQL 16 names, from the shared list (rf-pg16-names)
remove_pg16() {
    grep -v '^#' /usr/local/share/rf-pg16-names | while read -r name; do
        [ -n "$name" ] && rm -rf "${1:?}/$name"
    done
}
writable() { ( : > "$1/.rf-write-test" ) 2>/dev/null && rm -f "$1/.rf-write-test"; }

# --- A compose file from before 0.24 (0.10 to 0.23) ---------------------------
# Its one volume is mounted at /var/lib/postgresql/data. A database moved by
# 0.50 lives in pg18/ inside it, and so does a new one. The official
# entrypoint's check for old data only looks when PGDATA is its default.
if awk -v m="$old" '$5 == m { found = 1 } END { exit !found }' /proc/self/mountinfo 2>/dev/null; then
    export PGDATA="$old/pg18"
    if [ -e "$old/.rf-move" ]; then
        say "an automatic move started by RouterFleet 0.50 did not complete. The PostgreSQL 16"
        say "database was not changed. Remove what the attempt left, on the host:"
        say "  docker compose run --rm --no-deps --entrypoint sh routerfleet-postgres -c 'rm -rf $old/pg18 $old/.rf-move'"
        script_steps
        exit 1
    fi
    if [ ! -s "$PGDATA/PG_VERSION" ] && [ -s "$old/PG_VERSION" ]; then
        say "this volume holds a PostgreSQL $(cat "$old/PG_VERSION") database, still to be moved to"
        say "PostgreSQL 18. It is not opened or changed."
        script_steps
        exit 1
    fi
    # Moved already, or a new installation: the folder must be PostgreSQL 18's
    chown postgres:postgres "$old" && chmod 700 "$old"
    exec docker-entrypoint.sh "$@"
fi

# --- The current compose file: PostgreSQL 18, the old volume beside it --------
if [ -e "$root/rf-migration-incomplete" ]; then
    say "an automatic move started by an earlier release did not complete, so this"
    say "database is not started. The old database was not changed. Remove the partial"
    say "new database: docker compose down, docker volume rm <project>_postgres18_data."
    script_steps
    exit 1
fi

if [ ! -s "$data/PG_VERSION" ] && [ -s "$legacy/PG_VERSION" ] && [ "${RF_MIGRATION:-}" != "1" ]; then
    say "the PostgreSQL $(cat "$legacy/PG_VERSION") database of an earlier release is still to be"
    say "moved to PostgreSQL 18. It is not opened or changed."
    script_steps
    exit 1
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
