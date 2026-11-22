# FinSight Final Submission Checklist

## On the Windows development computer

- [ ] `python -m py_compile main.py` succeeds.
- [ ] `python -m unittest discover -s tests -v` reports all tests passing.
- [ ] FinSight launches and opens the Dashboard.
- [ ] Add, view, search/filter and delete a test transaction.
- [ ] Create/update a monthly budget and verify displayed spending.
- [ ] Create a savings goal, add a contribution and delete a test goal.
- [ ] Change report month and verify summary/charts.
- [ ] Export transactions to JSON, XML and binary files; open JSON/XML to inspect data.
- [ ] Switch navigation/title between English and Russian.
- [ ] Confirm logs are written to `logs/finsight.log`.
- [ ] Build `dist/FinSight` using `build_windows.ps1` and launch it on a machine without the source tree if possible.
- [ ] Build and test the Inno Setup installer if Inno Setup 6 is installed.
- [ ] Make a final Git commit and push to the remote repository if required.
- [ ] Include the explanatory note, graphic sheets, references and program code appendix in the submission.

## Before demonstrating

- [ ] Back up `finsight.db` and retain a clean demo copy.
- [ ] Use demonstration transactions that do not expose private financial information.
- [ ] Ensure the laptop is plugged in and the application is already tested.


## Submission packaging notes

The complete source code is supplied in the project ZIP (Appendix B source). The explanatory note and five-sheet graphic-material document are included in `docs/`. Confirm the student's name, group, lecturer/consultant details, and all cover-page fields against the official university form before printing.
