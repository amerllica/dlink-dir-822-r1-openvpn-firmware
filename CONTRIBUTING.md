# Contributing

Use Python 3.9 or later, Make and Git. The unit tests use synthetic data and run without a router.

```sh
git diff --cached --name-status
make check
git diff --cached
```

`.gitignore` excludes new files by default. Add a line such as `!/tests/test_image.py` for each new source file. Include its parent directory if needed. Stage the named files and `.gitignore` together. Never use `git add -f` for vendor inputs or local data.

`make check` reads the staged files, including the staged `.gitignore`. Review the diff yourself: the scanner only catches known patterns and doesn't check older commits.

Keep SDK archives, firmware, device identifiers, profiles, credentials, logs, captures and private URLs out of Git, issues and CI output. Use invented examples in tests. See [THIRD_PARTY.md](THIRD_PARTY.md) before including external code.

Keep routine tests offline. Obtain the owner's permission before changing a router or publishing a build. For hardware results, include the board revision, firmware version and the test you ran.
