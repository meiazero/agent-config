#!/usr/bin/env bash
# Install instructions.md and skills/ into every agent on this machine.
# Dry run by default; pass --apply to change files. --only instructions or
# --only skills limits it to that part, and --agent <name>, which can repeat, to
# claude, codex, opencode, or gemini. Anything replaced is moved
# under ~/.agent-config-backup/<timestamp>/ first, so --apply never deletes.
set -euo pipefail
shopt -s nullglob

REPO=$(cd "$(dirname "$0")/.." && pwd -P)
INSTRUCTIONS=$REPO/instructions.md
APPLY=0
ONLY=all
AGENTS=()
BACKUP=$HOME/.agent-config-backup/$(date +%Y%m%d-%H%M%S)-$$
MOVED=0
CHANGED=0

die() { echo "install: $*" >&2; exit 1; }

while (($#)); do
  case $1 in
    --apply) APPLY=1 ;;
    --only)
      [[ ${2:-} == instructions || ${2:-} == skills ]] || die "--only takes instructions or skills"
      ONLY=$2
      shift
      ;;
    --agent)
      case ${2:-} in
        claude | codex | opencode | gemini) AGENTS+=("$2") ;;
        *) die "--agent takes claude, codex, opencode, or gemini" ;;
      esac
      shift
      ;;
    *) die "unknown argument: $1 (usage: install.sh [--only instructions|skills] [--agent <name>]... [--apply])" ;;
  esac
  shift
done

run() {
  if ((APPLY)); then "$@"; else printf 'would:'; printf ' %q' "$@"; printf '\n'; fi
}

backup() {
  local path=$1 dst=$BACKUP$1
  [[ -e $dst || -L $dst ]] && die "backup path already exists: $dst"
  run mkdir -p -- "$(dirname -- "$dst")"
  run mv -n -- "$path" "$dst"
  MOVED=1
}

# The same file covers both a correct final link and a symlinked parent that
# already points into the repo, where moving the file would move the source. A
# hard link is neither: it would keep the old text after the repo changes.
in_place() { [[ $1 -ef $2 ]] && { [[ -L $2 ]] || inside_repo "$2"; }; }

# A file or dangling link where a directory must be gets backed up, not mkdir'ed over.
prepare_parent() {
  local dir=$1 d=$1
  while [[ $d != / && ! -d $d ]]; do
    [[ -e $d || -L $d ]] && backup "$d"
    d=$(dirname -- "$d")
  done
  [[ -d $dir ]] || run mkdir -p -- "$dir"
}

link() {
  local src=$1 dst=$2
  in_place "$src" "$dst" && return
  prepare_parent "$(dirname -- "$dst")"
  [[ -e $dst || -L $dst ]] && backup "$dst"
  run ln -s -- "$src" "$dst"
  CHANGED=1
}

ALL_AGENTS=(claude codex opencode gemini)
((${#AGENTS[@]})) || AGENTS=("${ALL_AGENTS[@]}")
instruction_file() {
  case $1 in
    claude) echo .claude/CLAUDE.md ;;
    codex) echo .codex/AGENTS.md ;;
    opencode) echo .config/opencode/AGENTS.md ;;
    gemini) echo .gemini/GEMINI.md ;;
  esac
}
skill_dirs() {
  case $1 in
    claude) echo .claude/skills ;;
    codex) echo .codex/skills ;;
    opencode) echo .config/opencode/skills ;;
    # Antigravity, which runs Gemini in T3 Code, does not load ~/.gemini/skills.
    gemini) printf '%s\n' .gemini/skills .gemini/antigravity-cli/skills ;;
  esac
}
SKILL_DIRS=()
for agent in "${AGENTS[@]}"; do
  while read -r dir; do SKILL_DIRS+=("$dir"); done < <(skill_dirs "$agent")
done

PAIRS=()
if [[ $ONLY != skills ]]; then
  [[ -f $INSTRUCTIONS ]] || die "missing source: $INSTRUCTIONS"
  for agent in "${AGENTS[@]}"; do
    PAIRS+=("$INSTRUCTIONS" "$HOME/$(instruction_file "$agent")")
  done
fi
if [[ $ONLY == instructions ]]; then
  SKILL_DIRS=()
elif [[ ! -d $REPO/skills ]]; then
  die "missing source: $REPO/skills"
fi
# Bash before 4.4, as on macOS, calls an empty array unbound: hence ${SKILL_DIRS[@]+...}.
for dir in ${SKILL_DIRS[@]+"${SKILL_DIRS[@]}"}; do
  [[ -d $HOME/$dir ]] || continue
  [[ $REPO == "$(cd -P -- "$HOME/$dir" && pwd -P)"/* ]] && die "this clone is inside $HOME/$dir, which it replaces; move it elsewhere first"
  [[ $HOME/$dir -ef $REPO/skills ]] && continue
  for agent in "${ALL_AGENTS[@]}"; do
    [[ " ${AGENTS[*]} " == *" $agent "* ]] && continue
    while read -r other; do
      [[ $HOME/$dir -ef $HOME/$other ]] && die "$HOME/$dir is also the skills folder of $agent; add --agent $agent to change both"
    done < <(skill_dirs "$agent")
  done
done
for skill in "$REPO"/skills/*/; do
  skill=${skill%/}
  for dir in ${SKILL_DIRS[@]+"${SKILL_DIRS[@]}"}; do
    PAIRS+=("$skill" "$HOME/$dir/$(basename -- "$skill")")
  done
done

# Validate every destination before touching anything, so a bad one never leaves a half-done install.
inside_repo() {
  local parent
  parent=$(dirname -- "$1")
  while [[ ! -d $parent ]]; do parent=$(dirname -- "$parent"); done
  parent=$(cd -P -- "$parent" && pwd -P)
  [[ $parent == "$REPO" || $parent == "$REPO"/* ]]
}
for ((i = 0; i < ${#PAIRS[@]}; i += 2)); do
  src=${PAIRS[i]} dst=${PAIRS[i + 1]}
  in_place "$src" "$dst" && continue
  inside_repo "$dst" && die "$dst resolves inside the repo; fix that symlink first"
done

for ((i = 0; i < ${#PAIRS[@]}; i += 2)); do
  link "${PAIRS[i]}" "${PAIRS[i + 1]}"
done

# The repo is the only source of skills: anything else in an agent's skills dir
# is backed up, so every agent sees the same set. Tool-installed skills stay.
for dir in ${SKILL_DIRS[@]+"${SKILL_DIRS[@]}"}; do
  for path in "$HOME/$dir"/*; do
    name=$(basename -- "$path")
    case $name in ai-memory-* | synced | hf-cli) continue ;; esac
    [[ -d $REPO/skills/$name ]] && continue
    inside_repo "$path" && continue
    backup "$path"
    CHANGED=1
  done
done

if ((!APPLY)); then
  ((!MOVED)) || echo "The mv lines show what of yours would move to the backup."
  echo "Dry run. Re-run with --apply."
elif ((!CHANGED)); then
  echo "Nothing to change."
elif ((MOVED)); then
  echo "Backup: $BACKUP"
else
  echo "Done."
fi
