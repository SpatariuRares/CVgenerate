Read-only. Write nothing outside <WORKDIR>. Do not read `.env` or secrets.
Repo: <github-user>/<name>

gh repo clone <github-user>/<name> <WORKDIR>/<name> -- --filter=blob:none

Report, one table per section, no verdicts, no prose summary:

1. Purpose: what the project does, from the code first and the README second.
   Entry points with file:line.
2. Authorship: total commits, commits by <github-user> vs others
   (`git shortlog -sne`), first and last commit date. If it is a fork, the
   upstream repo and the last upstream commit, and which top-level folders
   are only theirs.
3. Stack: dependency manifests (package.json, pyproject.toml, requirements*.txt,
   pubspec.yaml, go.mod, docker-compose*...). For each dependency, one import
   site file:line, or "declared, not used".
4. Main features: up to 8 rows, piece / file:line / what it does.
5. Quality signals: test files and test case count (say how you counted),
   CI workflows, deploy config, license.
6. Numbers: lines of code by language (say the command), stars, releases.
7. Limits: what the README claims and the code does not do, with file:line.
