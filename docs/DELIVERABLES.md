# Final project materials

The report snapshot was exported directly from the live Google Doc on December 4,
2026. The completed presentation is the latest local six-slide version, including
everyday contactless examples, an averaging animation, and the updated gain chart.

## Report

- [Read PDF](report/EECS50_NFC_Signal_Final_Report.pdf)
- [Edit Word snapshot](report/EECS50_NFC_Signal_Final_Report.docx)
- [Open the live Google Doc](https://docs.google.com/document/d/15b-H6kWOXehH3acLOAEYXwbRPMDzsJR32VdhYF24M0E/edit)

The PDF and Word files preserve the current Google Docs content. They are snapshots;
later Google Docs edits do not automatically update GitHub. This project evaluates
a software signal model and does not report measurements from NFC hardware.

## Presentation

- [Completed deck PDF](slides/EECS50_Completed_Presentation_Final.pdf)
- [Completed deck PowerPoint](slides/EECS50_Completed_Presentation_Final.pptx)
- [Four-minute script with assigned speakers](slides/speaker_script.txt)
- [Speaker handout PDF](slides/EECS50_4min_Presentation_Transcript.pdf)
- [Editable speaker handout](slides/EECS50_4min_Presentation_Transcript.docx)
- [Standalone averaging animation](slides/NFC_Averaging_Demo.gif)
- [Fillable template PDF](slides/EECS50_Fillable_Template_Ready.pdf)
- [Fillable template PowerPoint](slides/EECS50_Fillable_Template_Ready.pptx)
- [Design, template and media attribution](slides/TEMPLATE_SOURCES.txt)

The six slides cover motivation, methods, bit errors, threshold calibration,
integration checks, and references with project/report links. Slide 4 compares
single-sample detection at T=g/2, FIR averaging at T=g/2, and FIR averaging at T=0.5.
At g=0.6, the averaged receivers achieve 98.83% and 11.07% message success,
respectively, on the same received samples. Both result charts are editable and
retain their embedded data. Selected slides link directly to the relevant code.

The script contains 474 spoken English words, with a planned total of 240 seconds:

| Speaker | Slides | Planned time |
| :-- | :-- | --: |
| Leyan Pan | 1 and 2 | 70 seconds |
| Zesen Long | 3 and 5 | 90 seconds |
| Ivan Sheng | 4 and 6 | 80 seconds |

Per-slide timing is 30 + 40 + 45 + 50 + 45 + 30 seconds. Rehearse with slide
changes to fit the four-minute limit. The PPTX contains a looping GIF on slide 2;
the PDF and overview image are static. If an importer flattens the animation,
insert the standalone GIF into the same area on slide 2.

## Code and reproducibility

[Browse source files](../src) · [Integrated metrics](../results/integrated) ·
[Model assumptions](METHODS.md) · [Validation record](FINAL_VALIDATION.md)

The code and recorded experiment counts are unchanged by this document update.
Run the commands in the [quick start](../README.md#quick-start). The default engine
connects the team modules; the independent reference uses `--engine reference`.
The classroom presentation and course-sheet submission remain separate actions.
