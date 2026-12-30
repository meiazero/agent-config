#!/usr/bin/env bash
# Install instructions.md and skills/ into every agent on this machine.
# Dry run by default; pass --apply to change files. --only instructions or
# --only skills limits it to that part. Anything replaced is moved
# under ~/.agent-config-backup/<timestamp>/ first, so --apply never deletes.
set -euo pipefail
shopt -s nullglob

REPO=$(cd "$(dirname "$0")/.." && pwd -P)
INSTRUCTIONS=$REPO/instructions.md
APPLY=0
ONLY=all
BACKUP=$HOME/.agent-config-backup/$(date +%Y%m%d-%H%M%S-%N)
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
    *) die "unknown argument: $1 (usage: install.sh [--only instructions|skills] [--apply])" ;;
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
  run mv -T -n -- "$path" "$dst"
  MOVED=1
}

# Same canonical path covers both a correct final link and a symlinked parent
# that already points into the repo, where moving the file would move the source.
in_place() { [[ $(realpath -m -- "$1") == "$(realpath -m -- "$2")" ]]; }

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

INSTRUCTION_FILES=(.claude/CLAUDE.md .codex/AGENTS.md .config/opencode/AGENTS.md .gemini/GEMINI.md)
PAIRS=()
if [[ $ONLY != skills ]]; then
  # rtk is external and not managed here, but the instructions assume its condensed output.
  command -v rtk > /dev/null || die "rtk not found on PATH; install it from https://github.com/rtk-ai/rtk"
  [[ -f $INSTRUCTIONS ]] || die "missing source: $INSTRUCTIONS"
  for file in "${INSTRUCTION_FILES[@]}"; do
    PAIRS+=("$INSTRUCTIONS" "$HOME/$file")
  done
fi
# Antigravity, which runs Gemini in T3 Code, does not load ~/.gemini/skills.
SKILL_DIRS=(.claude/skills .codex/skills .config/opencode/skills .gemini/skills .gemini/antigravity-cli/skills)
if [[ $ONLY == instructions ]]; then
  SKILL_DIRS=()
elif [[ ! -d $REPO/skills ]]; then
  die "missing source: $REPO/skills"
fi
for skill in "$REPO"/skills/*/; do
  skill=${skill%/}
  for dir in "${SKILL_DIRS[@]}"; do
    PAIRS+=("$skill" "$HOME/$dir/$(basename -- "$skill")")
  done
done

# Validate every destination before touching anything, so a bad one never leaves a half-done install.
inside_repo() {
  local parent
  parent=$(realpath -m -- "$(dirname -- "$1")")
  [[ $parent == "$REPO" || $parent == "$REPO"/* ]]
}
for ((i = 0; i < ${#PAIRS[@]}; i += 2)); do
  src=${PAIRS[i]} dst=${PAIRS[i + 1]}
  in_place "$src" "$dst" && continue
  inside_repo "$dst" && die "$dst resolves inside the repo; fix that symlink first"
done

# Moving a skill would break an instruction file that links into it.
if [[ $ONLY == skills ]]; then
  for file in "${INSTRUCTION_FILES[@]}"; do
    [[ -L $HOME/$file ]] || continue
    target=$(realpath -m -- "$HOME/$file")
    [[ $target == "$REPO"/* ]] && continue
    for dir in "${SKILL_DIRS[@]}"; do
      [[ $target == "$(realpath -m -- "$HOME/$dir")"/* ]] && die "$HOME/$file links into $HOME/$dir; fix that symlink first"
    done
  done
fi

for ((i = 0; i < ${#PAIRS[@]}; i += 2)); do
  link "${PAIRS[i]}" "${PAIRS[i + 1]}"
done

# The repo is the only source of skills: anything else in an agent's skills dir
# is backed up, so every agent sees the same set. Tool-installed skills stay.
for dir in "${SKILL_DIRS[@]}"; do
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
  echo "Dry run. Re-run with --apply."
elif ((!CHANGED)); then
  echo "Nothing to change."
elif ((MOVED)); then
  echo "Backup: $BACKUP"
else
  echo "Done."
fi
