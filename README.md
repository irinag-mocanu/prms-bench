# PRMS Bench

A leaderboard of human action recognition (HAR) models for assistive systems. It ranks models by PRMS, a score that puts privacy first, then deployment readiness, then temporal modeling and contextual awareness. Reported accuracy is shown, but never ranked.

This is a research prototype. It extends the taxonomy and the score introduced in:

> D. Chiroiu-Jitianu, M. Nan, I. G. Mocanu, "Ethical and Practical Trade-Offs in Human Action Recognition Models for Assistive Systems", SYNASC 2025, pp. 465–473. [doi:10.1109/SYNASC69064.2025.00068](https://doi.org/10.1109/SYNASC69064.2025.00068)

## What it adds

- **Stricter criteria.** Privacy is judged only from what the network receives. Full deployment marks need both a measurement on an edge device and assistive or naturalistic data. The formula, the weights and the classes stay the same.
- **New scores.** Four of the five published models change score; PO-GUISE moves from class A to C and Video-LLaVA from C to D.
- **Seven types of input**, up from the three groups in the paper.
- **Compute budgets** for four edge devices.
- **A working tool**: interactive ranking, custom weights, comparison, model profiles, and public review of new models.

The site explains each change on its **What is new** page. Models and datasets are a selection.

| Input type | From SYNASC 2025 | Added |
|---|---|---|
| Raw video | PO-GUISE, VideoMAE-V2 | |
| Raw video with optical flow | | I3D |
| Vision-language | InternVideo2, Video-LLaVA | |
| RGB, depth and skeleton | | PRECIS-AutoML |
| Skeleton | | PoseConv3D |
| Anonymized or encrypted video | LearnableCube | |
| Wearable sensor | | DeepConvLSTM |

## Propose a model

Use **Submit a model** on the site. It checks your scores and opens a pre-filled issue. A paper is not required, but evidence is. Everything you send is public.

## For maintainers

Read the evidence in the issue, then set one label:

| Label | Effect |
|---|---|
| `accepted` | The model joins the leaderboard. A copy is stored in `accepted/`, so later edits of the issue change nothing. |
| `returned` | The proposal is listed as returned. Explain why in a comment. |
| `spam` | The proposal is not listed. |

Removing `accepted` takes the model out again. A model cannot be accepted by its own author, unless `allow_self_accept` is `true` in `config.json`. A closed issue without a label counts as withdrawn.

To correct a curated entry, edit `site/data/models.js`.

## How it works

The **Publish** workflow runs when an issue or the `main` branch changes. `scripts/build.py` reads the issues, checks them and writes the list the site shows. There is no server and no database.

    python -m unittest discover -s tests
    python -m http.server -d site        # preview, without proposals

The Inter font is included under the SIL Open Font License 1.1 (`site/fonts/inter-OFL.txt`).
