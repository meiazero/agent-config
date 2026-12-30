#!/usr/bin/env bash
# Runs install.sh against a throwaway repo and HOME; never touches the real ones.
set -uo pipefail

T=$(mktemp -d) || exit 1
[[ -n "$T" && -d "$T" ]] || exit 1
trap 'rm -rf -- "$T"' EXIT
R=$T/repo
H=$T/home
B=$H/.agent-config-backup
FAIL=0
RC=0

check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; FAIL=1; fi; }

fixture() {
  rm -rf -- "$R" "$H"
  mkdir -p "$R/scripts" "$R/skills/plain" "$H/.claude"
  cp "$(dirname "$0")/install.sh" "$R/scripts/"
  echo '# Base' > "$R/instructions.md"
  echo 'plain' > "$R/skills/plain/SKILL.md"
}
install() { HOME=$H "$R/scripts/install.sh" "$@" > "$T/out" 2>&1; RC=$?; }

fixture
mkdir -p "$H/.codex"
echo 'USER ORIGINAL' > "$H/.claude/CLAUDE.md"
echo 'CODEX FORK' > "$H/.codex/AGENTS.md"
install
check 'dry run exits 0' '((RC == 0))'
check 'dry run leaves files alone' '[[ $(cat "$H/.claude/CLAUDE.md") == "USER ORIGINAL" && ! -e $H/.gemini ]]'
install --apply
check 'apply exits 0 and reports backup' '((RC == 0)) && grep -q "^Backup: " "$T/out"'
check 'every agent links instructions' 'ok=1; for f in .claude/CLAUDE.md .codex/AGENTS.md .config/opencode/AGENTS.md .gemini/GEMINI.md; do [[ $(readlink "$H/$f") == "$R/instructions.md" ]] || ok=0; done; ((ok))'
check 'skill linked in every agent' '[[ -f $H/.claude/skills/plain/SKILL.md && -f $H/.codex/skills/plain/SKILL.md && -f $H/.config/opencode/skills/plain/SKILL.md && -f $H/.gemini/skills/plain/SKILL.md && -f $H/.gemini/antigravity-cli/skills/plain/SKILL.md ]]'
check 'originals backed up' 'grep -rqx "USER ORIGINAL" "$B" && grep -rqx "CODEX FORK" "$B"'
install --apply
check 'second apply is a no-op' '((RC == 0)) && grep -qx "Nothing to change." "$T/out"'
rm "$H/.gemini/GEMINI.md"
install --apply
check 'recreated link is reported' '[[ -L $H/.gemini/GEMINI.md ]] && grep -qx "Done." "$T/out"'

fixture
mkdir -p "$H/.codex/skills/stray"
echo 'USER ORIGINAL' > "$H/.claude/CLAUDE.md"
install --only instructions
check '--only alone is still a dry run' '((RC == 0)) && [[ $(cat "$H/.claude/CLAUDE.md") == "USER ORIGINAL" ]]'
install --only instructions --apply
check '--only instructions links every instruction file' 'ok=1; for f in .claude/CLAUDE.md .codex/AGENTS.md .config/opencode/AGENTS.md .gemini/GEMINI.md; do [[ $(readlink "$H/$f") == "$R/instructions.md" ]] || ok=0; done; ((RC == 0 && ok))'
check '--only instructions leaves skills alone' '[[ -d $H/.codex/skills/stray && ! -e $H/.claude/skills && ! -e $H/.codex/skills/plain ]]'

fixture
mkdir -p "$H/.codex/skills/stray"
echo 'USER ORIGINAL' > "$H/.claude/CLAUDE.md"
install --apply --only skills
check '--only skills replaces the skills' '((RC == 0)) && [[ -L $H/.claude/skills/plain && -L $H/.gemini/antigravity-cli/skills/plain && ! -e $H/.codex/skills/stray ]]'
check '--only skills leaves instructions alone' '[[ $(cat "$H/.claude/CLAUDE.md") == "USER ORIGINAL" && ! -e $H/.codex/AGENTS.md ]]'

fixture
rm -rf -- "$R/skills"
mkdir -p "$H/.codex/skills/stray"
install --only skills --apply
check 'missing skills folder fails and moves nothing' '((RC != 0)) && grep -q "missing source" "$T/out" && [[ -d $H/.codex/skills/stray && ! -e $B ]]'
install --only instructions --apply
check 'missing skills folder does not block instructions' '((RC == 0)) && [[ -L $H/.codex/AGENTS.md ]]'

fixture
mkdir -p "$H/.codex/skills/stray"
echo 'USER ORIGINAL' > "$H/.claude/CLAUDE.md"
install --agent codex --apply --agent gemini --agent codex
check '--agent installs only the named agents' '((RC == 0)) && [[ -L $H/.codex/AGENTS.md && ! -e $H/.codex/skills/stray && -L $H/.gemini/antigravity-cli/skills/plain ]]'
check '--agent leaves the others alone' '[[ $(cat "$H/.claude/CLAUDE.md") == "USER ORIGINAL" && ! -e $H/.claude/skills && ! -e $H/.config ]]'

fixture
mkdir -p "$H/shared/mine" "$H/.codex"
ln -s ../shared "$H/.claude/skills" && ln -s ../shared "$H/.codex/skills"
install --agent claude --only skills --apply
check 'a folder shared with an agent not named is left alone' '((RC != 0)) && grep -q "add --agent codex" "$T/out" && [[ -d $H/shared/mine && ! -e $H/shared/plain ]]'
install --agent claude --agent codex --only skills --apply
check 'a shared folder changes when both agents are named' '((RC == 0)) && [[ ! -e $H/shared/mine && -L $H/shared/plain ]]'

fixture
ln "$R/instructions.md" "$H/.claude/CLAUDE.md"
install --only instructions --apply
check 'a hard link is replaced by a link' '((RC == 0)) && [[ $(readlink "$H/.claude/CLAUDE.md") == "$R/instructions.md" ]]'

fixture
mkdir -p "$H/.claude/skills" && mv "$R" "$H/.claude/skills/kit" && R=$H/.claude/skills/kit
install --apply
check 'a clone inside a skills folder is never moved' '((RC != 0)) && grep -q "move it elsewhere" "$T/out" && [[ -d $R/skills/plain && ! -e $H/.codex ]]'
R=$T/repo

fixture
echo 'OTHER' > "$H/other"$'\n'
ln -s "$H/other"$'\n' "$H/.claude/CLAUDE.md"
install --only instructions --apply
check 'a link to a name with a line break is replaced' '((RC == 0)) && [[ $H/.claude/CLAUDE.md -ef $R/instructions.md ]]'

fixture
for args in '--agent' '--agent cursor' '--agent --apply' '--only' '--only skill' '--aply'; do
  install --apply $args
  check "bad arguments change nothing: $args" '((RC != 0)) && [[ ! -e $H/.claude/CLAUDE.md && ! -e $H/.codex ]]'
done

fixture
ln -s loop "$H/.codex"
ln -s .codex "$H/loop"
install --apply
check 'a loop of links is backed up' '((RC == 0)) && [[ -L $H/.codex/AGENTS.md ]] && [[ -n $(find "$B" -name .codex -type l) ]]'

fixture
rm "$R/instructions.md"
install --apply
check 'missing instructions fails' '((RC != 0)) && grep -q "missing source" "$T/out" && [[ ! -e $H/.codex ]]'

fixture
ln -s "$R/skills" "$H/.codex"
mkdir -p "$H/.gemini" && ln -s "$R/skills" "$H/.gemini/skills"
install --apply
check 'parent resolving into the repo fails' '((RC != 0)) && grep -q "inside the repo" "$T/out" && [[ ! -e $R/skills/AGENTS.md && ! -L $H/.claude/CLAUDE.md ]]'

fixture
mkdir -p "$H/.codex" && ln -s "$R/skills" "$H/.codex/skills"
install --apply
check 'parent linked to its own source is left alone' '((RC == 0)) && [[ -d $R/skills/plain && ! -L $R/skills/plain ]]'

fixture
echo 'NOT A DIR' > "$H/.claude/skills"
install --apply
check 'file in place of a dir is backed up' '((RC == 0)) && [[ -d $H/.claude/skills ]] && grep -rqx "NOT A DIR" "$B"'

fixture
rm -rf -- "$R/skills/plain"
install --apply
check 'empty skills links nothing' '((RC == 0)) && [[ ! -e $H/.codex/skills && ! -L "$H/.claude/skills/*" ]]'

fixture
mkdir -p "$H/.codex/skills/stray" "$H/.claude/skills/ai-memory-x" "$H/.agents/skills/hf-cli"
ln -s ../../.agents/skills/hf-cli "$H/.claude/skills/hf-cli"
echo 'STRAY' > "$H/.codex/skills/stray/SKILL.md"
install --apply
check 'skill missing from the repo is backed up' '((RC == 0)) && [[ ! -e $H/.codex/skills/stray ]] && grep -rqx "STRAY" "$B"'
check 'tool-installed skills stay' '[[ -d $H/.claude/skills/ai-memory-x && -d $H/.claude/skills/hf-cli ]]'

fixture
mv "$R" "$T/re po" && R="$T/re po"
install --apply
check 'repo path with spaces works' '((RC == 0)) && [[ $(cat "$H/.gemini/GEMINI.md") == "# Base" ]]'
R=$T/repo

exit $FAIL
