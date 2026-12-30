# How test prints work

This page is only about the procedure. What a test is for, how it went and what follows from it is in the notes of that test, and not here.

## Tests are not evergreen

A test print is a snapshot. Once it is printed, nobody keeps it working. The model moves on, and the script of an old test may then give another shape, or not run at all. That is fine: do not add settings, pins, checks or workarounds to the model to keep an old test the same.

`main` has the current version. Old versions are in git, and the notes of a test name the commit it was printed from. To see or rebuild an old test, check out that commit.

What stays valuable is the notes: what was tested, what came out, and what follows from it.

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

## Marking the parts

When a test has several versions of a part, each gets a number, sunk into its front.

- **Number them 1, 2, 3 and so on, in binary.** Every part has the same number of marks, side by side. A high dot is 1, a low square is 0, and the left one counts most. With three marks, `low high low` is 2.
- **Read each part the way it is printed.** Up on the bed is up, also for a lid that prints upside down.
- **Say in the notes what each number is,** below a warning not to read on, so that versions can be compared without knowing which is which.

`Coded` in `test_8.py` does this.

## Adding a test

1. Write a `test_N.py`, with its output in `tests/test-N/`. Set in it what is on trial, and only that.
2. Add checks for what is on trial.
3. Write the notes, up to and including the questions. Leave the printed version open.

Until it is printed, a test can still change. After that, what comes next is a new test.

## Recording the results

1. Write down everything that was observed and measured, also when it was not a question.
2. Go through the questions and ask for the ones without a result.
3. Record what was printed, as below, in the same commit.

## Recording what was printed

The model goes on changing after a print, so the results only mean something together with the version they are about. That is why every test gets the hash of the commit it was printed from: one commit with the full version, so the scripts, all their settings, and the files in `tests/test-N/` that those scripts made.

**Only when the results are in,** not when the files are ready or the print has started. Until then the test can still change, and a hash would point to something that was never printed.

1. **Before printing,** commit and push the scripts together with the files they made, with all checks passing. Print from those files.
2. **When the results are in,** find the commit that was printed. Normally it is the last one that changed the print files, scripts or settings before printing: `git log -- tests/test-N/ test_N.py`. If files were rebuilt in between, or it is not clear which ones were printed, ask; do not guess.
3. **Record the full hash** in the test's notes, with a link. That is always a later commit than the one it names.

The commit has to stay in the history of `main`, or the hash leads nowhere. So merge a branch with a printed test as it is, without squashing or rebasing.
