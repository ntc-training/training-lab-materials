# Lab data files

Why it exists: Labs 04-07 import this data into Nautobot. The learner opens the files in `csv/` in the codespace
Explorer.

`csv` is a symlink to `../files-nbfund-csv`, so the repository holds one copy of the data. Change the files in
`nautobot/files-nbfund-csv` of `ntc-training/training-lab-materials`. Never replace the symlink with a copy.
