# How test prints work

This page is only about the procedure. What a test is for, how it went and what follows from it is in the notes of that test, and not here.

## Where things are

Every test has a number N, and a folder of its own, `tests/test-N/`, with:

- `README.md`: the notes of the test
- the files to print, and pictures of them

The script that makes those files is `test_N.py`, in the main folder with the other scripts, because it uses them.

## The notes

In this order, and only about this one test:

1. **A short table:** status, printed version, what was printed (file, material, printer) and the script.
2. **What is on trial:** what changed, from what to what, and the setting that does it.
3. **How to print it,** and slicer settings that matter.
4. **Questions:** a table with how to test each one, what the model expects, and the result. An empty result has not been tested or reported.
5. **Observed:** what was seen, felt and measured on the print. Nothing else.
6. **Concluded:** what follows from that, with calculations if they help.
7. **Suspected:** explanations that were not checked.
8. **For the next test.**

## Adding a test

1. Write a `test_N.py`, with its output in `tests/test-N/`. Set in it what is on trial, and only that.
2. Add checks for what is on trial.
3. Write the notes, up to and including the questions. Leave the printed version open.
4. Add the script to the files of mypy in `pyproject.toml`, and to the list of commands in the main README.

Until it is printed, a test can still change. Printed tests stay as they were.

## Recording the results

1. Write down everything that was observed and measured, also when it was not a question.
2. Go through the questions and ask for the ones without a result.
3. Record what was printed, as below, in the same commit.

## Recording what was printed

The model goes on changing after a print, so the results only mean something together with the version they are about. That is why every test gets the hash of the commit it was printed from: one commit with the full version, so the scripts, all their settings, and the files in `tests/test-N/` that those scripts made.

**Only when the results are in,** not when the files are ready or the print has started. Until then the test can still change, and a hash would point to something that was never printed.

1. **Before printing,** commit and push the scripts together with the files they made, with all checks passing. Print from those files.
2. **When the results are in,** find the commit that was printed. Normally it is the last one that changed the print files, scripts or settings before printing: `git log -- tests/test-N/ test_N.py`. If files were rebuilt in between, or it is not clear which ones were printed, ask; do not guess.
3. **Check that it is the full version.** Check that commit out in a separate folder (`git worktree add --detach <folder> <hash>`), run the test's script there, and compare the STL files with those that were printed. The shapes have to be the same, not the bytes: flat faces can be divided into other triangles on another computer. So where a file differs, subtract the two solids from each other, both ways: nothing may be left.
4. **Record the full hash** in the test's notes, with a link. That is always a later commit than the one it names.
5. **From then on the test is closed.** Its script, settings and print files stay as they are, except for renaming and moving. Its notes can still get results. What comes next is a new test.

The commit has to stay in the history of `main`, or the hash leads nowhere. So merge a branch with a printed test as it is, without squashing or rebasing.
