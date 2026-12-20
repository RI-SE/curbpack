#!/bin/sh
# Shared implementation; package_installers.py adds the fixed program selection.
set -eu

json_escape() {
    printf '%s' "$1" | awk 'BEGIN { ORS = "" }
        {
            gsub(/\\/, "\\\\")
            gsub(/"/, "\\\"")
            gsub(/\r/, "\\r")
            gsub(/\t/, "\\t")
            gsub(/\n/, "\\n")
            print
        }'
}

published_at_from_release() {
    printf '%s\n' "$1" | awk '
        {
            text = text $0 "\n"
        }
        END {
            if (match(text, /"published_at"[[:space:]]*:[[:space:]]*"[^"]*"/)) {
                value = substr(text, RSTART, RLENGTH)
                sub(/^"published_at"[[:space:]]*:[[:space:]]*"/, "", value)
                sub(/"$/, "", value)
                print value
            }
        }'
}

valid_published_at() {
    printf '%s\n' "$1" | awk '
        $0 ~ /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9](\.[0-9]+)?(Z|[+-][0-9][0-9]:[0-9][0-9])$/ { ok = 1 }
        END { exit !ok }
    '
}

write_user_installation() {
    user_dir=$HOME/.curbpack
    user_file=$user_dir/curbpack-studio.json
    tag_json=$(json_escape "$1")
    published_json=$(json_escape "$2")
    directory_json=$(json_escape "$3")
    programs_json=$4
    status_json=$(json_escape "$5")
    keep_identity=$6
    mkdir -p "$user_dir" || return 1
    tmp_file=$(mktemp "$user_dir/.curbpack-studio.json.XXXXXX") || return 1
    if [ -f "$user_file" ]; then
        if ! CURBPACK_JSON_TAG="$tag_json" CURBPACK_JSON_PUBLISHED="$published_json" CURBPACK_JSON_DIRECTORY="$directory_json" CURBPACK_JSON_PROGRAMS="$programs_json" CURBPACK_JSON_STATUS="$status_json" CURBPACK_JSON_KEEP="$keep_identity" awk '
            function skip() {
                while (pos <= length(text) && substr(text, pos, 1) ~ /[ \t\r\n]/) pos++
            }
            function peek() { return substr(text, pos, 1) }
            function parse_string(    out, ch, esc) {
                if (peek() != "\"") exit 1
                out = "\""
                pos++
                while (pos <= length(text)) {
                    ch = substr(text, pos, 1)
                    out = out ch
                    pos++
                    if (ch == "\\") {
                        if (pos > length(text)) exit 1
                        out = out substr(text, pos, 1)
                        pos++
                        continue
                    }
                    if (ch == "\"") return out
                }
                exit 1
            }
            function object_string(obj, key,    needle, start, rest) {
                needle = "\"" key "\""
                if (!match(obj, needle "[[:space:]]*:[[:space:]]*\"")) return ""
                start = RSTART + RLENGTH
                rest = substr(obj, start)
                if (!match(rest, /^[^\"]*/)) return ""
                return substr(rest, 1, RLENGTH)
            }
            function object_programs(obj,    start, rest) {
                if (!match(obj, /"programs"[[:space:]]*:[[:space:]]*\[[^]]*\]/)) return ""
                rest = substr(obj, RSTART, RLENGTH)
                sub(/^"programs"[[:space:]]*:[[:space:]]*/, "", rest)
                return rest
            }
            function parse_value(    ch, start, depth, instr, esc) {
                skip()
                ch = peek()
                if (ch == "\"") return parse_string()
                if (ch == "{" || ch == "[") {
                    start = pos
                    depth = 0
                    instr = 0
                    esc = 0
                    while (pos <= length(text)) {
                        ch = substr(text, pos, 1)
                        pos++
                        if (instr) {
                            if (esc) esc = 0
                            else if (ch == "\\") esc = 1
                            else if (ch == "\"") instr = 0
                            continue
                        }
                        if (ch == "\"") { instr = 1; continue }
                        if (ch == "{" || ch == "[") depth++
                        else if (ch == "}" || ch == "]") {
                            depth--
                            if (depth == 0) return substr(text, start, pos - start)
                        }
                    }
                    exit 1
                }
                start = pos
                while (pos <= length(text) && substr(text, pos, 1) !~ /[ \t\r\n,}\]]/) pos++
                if (pos == start) exit 1
                return substr(text, start, pos - start)
            }
            {
                text = text $0 "\n"
            }
            END {
                tag = ENVIRON["CURBPACK_JSON_TAG"]
                published = ENVIRON["CURBPACK_JSON_PUBLISHED"]
                directory = ENVIRON["CURBPACK_JSON_DIRECTORY"]
                programs = ENVIRON["CURBPACK_JSON_PROGRAMS"]
                status = ENVIRON["CURBPACK_JSON_STATUS"]
                keep = ENVIRON["CURBPACK_JSON_KEEP"]
                installation = ""
                pos = 1
                skip()
                if (peek() != "{") exit 1
                pos++
                n = 0
                skip()
                if (peek() != "}") {
                    while (1) {
                        skip()
                        key = parse_string()
                        skip()
                        if (peek() != ":") exit 1
                        pos++
                        value = parse_value()
                        raw = key
                        gsub(/^"|"$/, "", raw)
                        if (raw == "installation") {
                            installation = value
                        } else if (raw != "format_version") {
                            n++
                            keys[n] = key
                            values[n] = value
                        }
                        skip()
                        ch = peek()
                        if (ch == ",") { pos++; continue }
                        if (ch == "}") break
                        exit 1
                    }
                }
                if (keep == "1" && installation != "") {
                    kept_tag = object_string(installation, "tag")
                    kept_published = object_string(installation, "published_at")
                    kept_directory = object_string(installation, "directory")
                    kept_programs = object_programs(installation)
                    if (kept_tag == "" || kept_published == "" || kept_directory == "" || kept_programs == "") exit 1
                    tag = kept_tag
                    published = kept_published
                    directory = kept_directory
                    programs = kept_programs
                }
                printf "{\n"
                printf "  \"format_version\": 1,\n"
                printf "  \"installation\": {\n"
                printf "    \"tag\": \"%s\",\n", tag
                printf "    \"published_at\": \"%s\",\n", published
                printf "    \"directory\": \"%s\",\n", directory
                printf "    \"programs\": %s,\n", programs
                printf "    \"status\": \"%s\"\n", status
                printf "  }"
                for (i = 1; i <= n; i++) {
                    printf ",\n  %s: %s", keys[i], values[i]
                }
                printf "\n}\n"
            }
        ' "$user_file" > "$tmp_file"; then
            rm -f "$tmp_file"
            return 1
        fi
        if [ ! -s "$tmp_file" ]; then
            rm -f "$tmp_file"
            return 1
        fi
    else
        cat > "$tmp_file" <<EOF
{
  "format_version": 1,
  "installation": {
    "tag": "$tag_json",
    "published_at": "$published_json",
    "directory": "$directory_json",
    "programs": $programs_json,
    "status": "$status_json"
  },
  "bind": {"host": "127.0.0.1", "port": 8770},
  "model": {
    "endpoint": "http://127.0.0.1:11434",
    "api_key": "",
    "name": "qwen3-coder:30b",
    "temperature": 0.2
  },
  "prompts": {"interpret": null, "discovery_hints": null},
  "paths": {
    "temp_dir": ".curbpack/tmp",
    "extract_work_dir": ".curbpack/extract",
    "keys_file": null
  },
  "researcher_mode": false,
  "releases": {
    "check_for_updates": true,
    "include_prerelease": true
  }
}
EOF
        if [ ! -s "$tmp_file" ]; then
            rm -f "$tmp_file"
            return 1
        fi
    fi
    mv -f "$tmp_file" "$user_file" || {
        rm -f "$tmp_file"
        return 1
    }
    chmod 644 "$user_file" || return 1
}

install_programs() {
    case "$(uname -s)/$(uname -m)" in
        Darwin/arm64|Darwin/aarch64) host=macos-arm64 ;;
        Linux/x86_64|Linux/amd64)
            host=linux-x64
            if ! getconf GNU_LIBC_VERSION 2>/dev/null | awk '
                $1 == "glibc" { split($2, version, "."); supported = version[1] > 2 || (version[1] == 2 && version[2] >= 35) }
                END { exit !supported }
            '; then
                echo 'Linux installation requires glibc 2.35 or newer (Ubuntu 22.04 or newer); musl/Alpine is not supported.' >&2
                exit 1
            fi
            ;;
        *) echo 'Use macOS ARM64 or Linux x64; on Windows use the PowerShell installer.' >&2; exit 1 ;;
    esac
    version=${CURBPACK_VERSION:-latest}
    if [ "$version" = latest ]; then
        release_url=$(curl -fsSL https://github.com/RI-SE/curbpack/releases/latest -o /dev/null -w '%{url_effective}')
        case "$release_url" in
            https://github.com/RI-SE/curbpack/releases/tag/*) version=${release_url##*/} ;;
            *) echo 'Could not resolve the latest release.' >&2; exit 1 ;;
        esac
    fi
    case "$version" in
        ''|*[!a-zA-Z0-9._-]*) echo 'Invalid release tag.' >&2; exit 1 ;;
    esac
    install_dir=${CURBPACK_INSTALL_DIR:-"$HOME/.local/bin"}
    base="https://github.com/RI-SE/curbpack/releases/download/$version"
    tmpdir=$(mktemp -d)
    staging=''
    trap 'rm -rf "$tmpdir"; if [ -n "$staging" ]; then rm -rf "$staging"; fi' 0
    trap 'exit 1' 1 2 15
    echo "Installing release $version for $host"
    curl -fsSL "$base/SHA256SUMS" -o "$tmpdir/SHA256SUMS"
    for program in "$@"; do
        asset="$program-$host"
        curl -fsSL "$base/$asset" -o "$tmpdir/$asset"
        awk -v asset="$asset" '$2 == asset { print }' "$tmpdir/SHA256SUMS" > "$tmpdir/$asset.sha256"
        if [ ! -s "$tmpdir/$asset.sha256" ]; then
            echo "Missing checksum for $asset" >&2
            exit 1
        fi
        if command -v sha256sum >/dev/null 2>&1; then
            (cd "$tmpdir" && sha256sum -c "$asset.sha256")
        else
            (cd "$tmpdir" && shasum -a 256 -c "$asset.sha256")
        fi
    done
    release_json=$(curl -fsSL "https://api.github.com/repos/RI-SE/curbpack/releases/tags/$version")
    published_at=$(published_at_from_release "$release_json")
    if ! valid_published_at "$published_at"; then
        echo 'Could not read a valid release published_at.' >&2
        exit 1
    fi
    # Verify every download before replacing either installed program.
    for program in "$@"; do
        if [ -d "$install_dir/$program" ]; then
            echo "Cannot replace directory $install_dir/$program" >&2
            exit 1
        fi
    done
    mkdir -p "$install_dir"
    staging=$(mktemp -d "$install_dir/.curbpack-install.XXXXXX")
    for program in "$@"; do
        cp "$tmpdir/$program-$host" "$staging/$program"
        chmod +x "$staging/$program"
    done
    programs_json='['
    first=1
    for program in "$@"; do
        if [ "$first" -eq 1 ]; then
            first=0
        else
            programs_json="$programs_json, "
        fi
        programs_json="$programs_json\"$(json_escape "$program")\""
    done
    programs_json="$programs_json]"
    keep_identity=0
    if [ -f "$HOME/.curbpack/curbpack-studio.json" ]; then
        keep_identity=1
    fi
    write_user_installation "$version" "$published_at" "$install_dir" "$programs_json" "updating to $version" "$keep_identity" || {
        echo 'Could not save the installation metadata.' >&2
        exit 1
    }
    for program in "$@"; do
        mv -f "$staging/$program" "$install_dir/$program"
        echo "Installed: $install_dir/$program"
    done
    write_user_installation "$version" "$published_at" "$install_dir" "$programs_json" "OK" 0 || {
        echo 'Could not save the installation metadata.' >&2
        exit 1
    }
    case ":$PATH:" in
        *":$install_dir:"*) ;;
        *)
            printf 'Add this directory to your shell PATH: %s\n' "$install_dir"
            if [ "$install_dir" = "$HOME/.local/bin" ]; then
                printf '%s\n' 'For this terminal: export PATH="$HOME/.local/bin:$PATH"'
            fi
            ;;
    esac
}
