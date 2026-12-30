# Install instructions for agents

You are reading this because a user asked you to install agent-config. Fit it to the way they already work: choose with them what helps, and change none of their files before they agree. The clone in step 1 is the only thing you add before that. Talk to them in their language.

## 1. Get the repo

If they already have a clone, use it, and offer to update it when it is behind. Otherwise clone the repo into a new folder that will stay, outside any agent's skills folder. Ask where when you cannot tell. The installed skills link to this clone, so moving or deleting it breaks them.

```sh
git clone https://github.com/meiazero/agent-config.git <folder>
```

In the clone, read `README.md`, `instructions.md`, and the `description` of each `skills/*/SKILL.md`. The README lists the paths that each agent reads and the tools that the skills use.

## 2. Look at what they have

Only read in this step.

- Which agents they use, and what is in each one's global instruction file and skills folders.
- Which of those paths are links, and where they lead. Two agents can share one file or folder, so a change for one reaches both.
- How they work: the rules already in those files, and the branches, commits, and checks of a repo they point you to.

## 3. Propose

Send one short message with:

- **Skills:** the few that match their work, one line each on what it changes for them. Read each one in full first, add the skills and tools it cannot work without, and say what they still have to install.
- **Rules:** the lines of `instructions.md` that would help them, rewritten for their language, tools, and habits. That file holds one person's rules. Leave out what is only that person's choice, such as the chat language, the trigger phrases, the default branch, the model for subagents, the memory tool, and merging without asking, unless they want it too.
- **Conflicts:** each place where a skill or rule disagrees with what they have. Their version wins unless they say otherwise.
- **Questions:** only the ones whose answer changes the proposal.

Wait for their answer.

## 4. Install what they chose

- **Skills:** link each one into every skills folder of the agents they chose, so that a `git pull` in the clone updates it. Do not copy: some skills find shared scripts through the link. A link that already points to this clone is done. When something else has the name, stop and ask.

  ```sh
  mkdir -p "<skills folder>"
  ln -s "<full path of the clone>/skills/<name>" "<skills folder>/<name>"
  ```

- **Rules:** save a copy of their instruction file next to it, then add the agreed lines to the original, in its own structure. Edit a file that several agents share only once. When the file does not exist, create it with only those lines. When it is a link, edit the file it leads to, and tell them first if that file belongs to a repo, such as their dotfiles. Remove nothing they did not agree to remove. Where a rule says `<agent-config>`, write the clone's full path.

If they want an exact mirror of this repo instead, run `scripts/install.sh`, which only prints what it would do. Show them what it would replace, and add `--apply` after they agree.

## 5. Check and report

1. Open each link's `SKILL.md`. Then compare the instruction file with the saved copy: the only difference is the agreed lines, and all of them are there. Go through the agreed list one by one. A file you created has only those lines.
2. Tell them what you installed, quoting the lines you added, where the copy of the old file is, and how to undo it: delete the links, and restore the copy or delete the file you created.
3. Ask them to start a new session, because some agents read these files only at startup.
