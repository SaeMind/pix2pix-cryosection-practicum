# Dataset #3 candidate sheet

Read-only survey, 2026-11-12. Nothing downloaded beyond small metadata files; no training; not committed. Retrospective multi-dataset evaluation context: Stage 0 pipeline-development candidates, not forecasting data.
Rules for this sheet: values come from the source pages named in each row. Anything not read directly is marked **UNVERIFIED**; no number is inferred. Sums are marked as computed by me.

## Candidate A: Ahead brains (Alkemade et al., Sci Adv 2022, DOI 10.1126/sciadv.abj7892)

| Item | Finding | Source / status |
|---|---|---|
| Repository URL | Figshare, University of Amsterdam / Amsterdam UAS instance (`uvaauas.figshare.com`). DOIs: original stains 10.21942/uva.16844500 (brain 12-2017) and 10.21942/uva.16843039 (brain 15-2017); 3D reconstructions 10.21942/uva.16834114 (12-2017) and 10.21942/uva.14260064 (15-2017); MNI coregistrations 10.21942/uva.16834186 (12-2017) and 10.21942/uva.14260088 (15-2017); parcellations 10.21942/uva.16834159 and 10.21942/uva.14260079; registration scripts 10.21942/uva.16834132 and 10.21942/uva.14260673 | Paper Table 1 (DOIs); Figshare API records (read directly) |
| License | Data records read: **CC BY 4.0** (Figshare `license` field). Scripts: 12-2017 record CC BY 4.0, 15-2017 record Apache 2.0. Paper text: CC BY 4.0 (article); data statement says all data and scripts are publicly available. | Figshare API (6 of 8 data/script records plus both parcellation records read); paper |
| Number of donors | 2 whole human heads: female, nondemented, 75 y (no. 15-2017) and female, 59 y (no. 12-2017); postmortem interval < 24 h; Maastricht body donation. H&E sampling showed no neuropathological disease. | Paper, Methods |
| Stains | Nissl (thionin), Bielschowsky silver, parvalbumin, calretinin, calbindin; H&E on selected levels only (8 sections per brain). Sections per brain, all stains: 793 (15-2017) and 834 (12-2017). Nissl 253 (15-2017) and 264 (12-2017). Calretinin and calbindin only on central sections. | Paper Table 2 |
| MRI | Quantitative R1, R2\*, proton density, acquired at 400 um isotropic, 7 T. Blockface images acquired at 200 um serial coronal cutting. | Paper, Methods |
| MRI-histology registration provided? | **Yes.** Stains and MRI co-registered into the 200 um blockface space (3D reconstruction records); also in MNI2009b space at 0.5 mm; 2D stain-to-blockface mappings in the original-stain records; registration scripts provided. Microscopy in-plane detail 21 um; original stains at 1200 dpi (Figshare description). Paper notes the parcellations are automated and should be checked critically; registration accuracy not read, so **UNVERIFIED**. NIfTI headers of the 7 verified 12-2017 volumes (read 2026-11-13): shape 933x874x860, spacing 0.15 x 0.15 x 0.2 mm (not isotropic 0.2 mm), orientation LIP, float32; all 7 share one grid. | Paper Table 1 and text; Figshare descriptions; headers read directly |
| File formats | 3D reconstructions and MNI records: `.nii.gz` (e.g. `Ahead_brain_152017_thionin-interpolated.nii.gz`, `..._MRI-quantitative-R1.nii.gz`, `..._stacked-microscopy-slices.nii.gz`). Original stains: `.tgz` archives (paper says original `.tiff` images). | Figshare file lists; paper |
| Total size | Figshare `size` fields: 12-2017: stains 110.03 GB, 3D 10.21 GB, MNI 13.71 GB, parcellations 29.50 GB; 15-2017: stains 96.39 GB, 3D 8.92 GB, MNI 6.36 GB, parcellations 12.50 GB. Sum of these 8 records, computed by me: 287,632,392,778 B (about 288 GB, decimal). Scripts excluded. For a 2D Nissl-from-MRI task the two 3D-reconstruction records (about 19 GB combined, computed by me) hold the co-registered volumes. | Figshare API; sum is my arithmetic |
| Access route | Direct download from Figshare; no login or request form seen in the records read (`download_disabled: false`, public, not embargoed). | Figshare API. **Tested 2026-11-12/13 by curl from `ndownloader.figshare.com`: no login or credentials needed (HTTP 302 then 200/206); 7 of 10 files of the 12-2017 3D-reconstruction record downloaded and matched Figshare's MD5.** Exception: `Ahead_brain_122017_MRI-proton-density.nii.gz` is cut by the server at byte 629,145,600 (1 KB probes: nothing is served from 629,145,600 up to about 1,073,741,824 = 2^30; service resumes from about there to the end, so about 424 MiB in the middle is unreachable; probe spacing 10 MB, contiguity between probes not tested), via both the ndownloader and `api.figshare.com/v2/file/download` URLs; cause **UNVERIFIED**. `Ahead_brain_122017_MRI-quantitative-R2star.nii.gz` also stopped at byte 629,145,600 on two attempts (ranges not scanned). The other 12-2017 and 15-2017 files not yet downloaded when this was written (12 files), so whether they are affected is **UNVERIFIED** |
| Lead time | None stated; open download. About 10 minutes per 1 GB-class file at roughly 7 MB/s was observed for the 12-2017 record (single connection); no request or approval step was met. | Observed, one network and one day; not a guarantee |
| Fit notes (my reading) | Two nondemented donors, so leave-one-donor-out would be 2 folds only; non-tumor; not longitudinal. Nissl present in both brains. Section sampling is not uniform (1:3 to 1:6 intervals by region), which matters for blocked splits. | Paper Table 2 |

## Candidate B: Digital Brain Bank, Human ALS MRI-Histology (open.win.ox.ac.uk/DigitalBrainBank)

| Item | Finding | Source / status |
|---|---|---|
| Repository URL | `https://open.win.ox.ac.uk/DigitalBrainBank` (resolved to `https://open.oxcin.ox.ac.uk/DigitalBrainBank/`), section "Digital Pathologist", dataset "Human ALS MRI-Histology" (info page id 60cce8a7aa3cc74fdff29b76) | DBB pages read directly |
| License | Not stated on the dataset or information pages read. | **UNVERIFIED** |
| Number of donors | MRI: 12 ALS + 3 control whole brains (15). Histology: 1 ALS + 1 control with five stains; 10 ALS + 3 control with PLP only (5-8 regions per brain). The public **preview** contains MRI for a single ALS brain and multi-modal histology over the anterior cingulate cortex of that same brain; histology for the remaining brains "will be provided in a future release". | DBB dataset page |
| Stains | CD68, Iba1, myelin proteolipid protein (PLP), pTDP43, SMI-312 (the first-listed 1 ALS + 1 control set). Regions: anterior cingulate cortex, corpus callosum, hippocampus, motor cortex, visual cortex. No Nissl or H&E listed. | DBB dataset page |
| MRI-histology registration provided? | **Yes, per the page:** "MRI-Histology Coregistrations performed using TIRL" (Huszar et al. 2023). Space and resolution of the coregistrations: not stated on the pages read. | DBB info page; space/resolution **UNVERIFIED** |
| MRI contents | Diffusion outputs (Ball and 2 Sticks, DTI) at 0.85 mm isotropic, quantitative T1, T2, T2\* (subset), susceptibility (subset), structural MRI. | DBB dataset page |
| File formats | Not stated on the pages read. | **UNVERIFIED** |
| Total size | Not stated on the pages read. | **UNVERIFIED** |
| Access route | "Request Data" button, which is a mailto link to the DBB contact (kaitlin.krebs@ndcn.ox.ac.uk); a Preview dataset is shown. Whether the preview can be downloaded without a request was not tested. | DBB dataset page; download terms **UNVERIFIED** |
| Lead time | Not stated. | **UNVERIFIED** |
| Fit notes (my reading) | Histology is regional (5 regions), not whole-slice, and only one ALS brain plus one control have the multi-stain set; ALS is a disease cohort, not a control atlas. Most complete content is a future release. | DBB dataset page |

## Reference check: OpenNeuro ds003590 (our Dataset #2), `dataset_description.json` read directly

| Item | Finding |
|---|---|
| Name | "Robust joint registration of multiple stains and MRI for multimodal 3D histology reconstruction: Application to the Allen human brain atlas" |
| Authors | Adria Casamitjana, Marco Lorenzi, Sebastiano Ferraris, Loic Peter, Marc Modat, Allison Stevens, Bruce Fischl, Eugenio Iglesias |
| License / DOI | CC0; 10.18112/openneuro.ds003590.v1.0.2 (BIDS 1.4.0, raw) |
| References and links | `ReferencesAndLinks`: code at github.com/acasamitjana/3dhirest. `HowToAcknowledge`: Casamitjana et al., arXiv:2104.14873. Funding list present. |
| Link to the Allen Human Brain Atlas | The JSON links to the Allen atlas only by name (dataset Name). The dataset README states that `sub-01/ses-7T/anat` is "MRI volume from the Allen Human Brain Atlas used as the reference for 3D histology reconstruction". The JSON has no URL to the Allen site. |
| Is the donor the Ding et al. 2016 Allen donor (34 y, 641 Nissl sections)? | **Yes, per the cited paper, not per the JSON.** The JSON and README give no age or section count. The arXiv paper (2104.14873v3, Sec. 3.1.2) states the real dataset is a left hemisphere from a 34-year-old donor distributed by the Allen Institute (Ding et al. 2016), with 641 Nissl coronal sections at 200 um spacing and 287 parvalbumin sections at 400 um spacing. The local sub-01 Nissl volume (448x320x628, 0.25 mm) was recorded earlier in this project; how 628 relates to 641 sections is **UNVERIFIED**. Consequence: Dataset #2 is one left hemisphere of one donor, not a whole brain. |

## Recommendation

**Ahead brains (Candidate A) as Dataset #3**, if a further Stage 0 pipeline set is wanted: openly licensed (CC BY 4.0), two nondemented whole-brain donors with Nissl, co-registered MRI and histology in NIfTI, open download, and registration scripts. It would allow a first two-donor leave-one-donor-out check that Dataset #2 (n = 1) cannot, but still not a tumor or longitudinal set, with section sampling that is uneven across regions. The Digital Brain Bank ALS dataset is not recommended now: regional histology with no Nissl or H&E, license, sizes and formats unverified, and access by email request, with the full histology still unreleased. Before committing, verify the Figshare download without login and the registration accuracy; neither was tested here.
