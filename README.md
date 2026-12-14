# ANTs' NKI-1 Pediatric (10 and Under) template

A pediatric T1-weighted average of the head of 13 children aged 4 to 10 years from the Nathan
Kline Institute (NKI)/Rockland Sample, with brain masks, brain probability maps, and six tissue
priors. Brian Avants and Nicholas Tustison built the template with ANTs (Advanced Normalization
Tools; Avants et al., 2010, 2011a; Tustison et al., 2014) and distribute it as
`NKI10andUnder.zip` in their Figshare record "ANTs/ANTsR Brain Templates"
(https://doi.org/10.6084/m9.figshare.915436.v2). Sister templates in TemplateFlow from the same
Figshare record are `NKI`, `OASIS30ANTs`, and `KirbyMultiModal`.

## Participants

13 pediatric participants (6 boys, 7 girls; ages 4 to 10 years, mean 8.1, SD 2.0) from the pilot
phase of the NKI/Rockland Sample (Nooner et al., 2012), listed individually in
`tpl-NKI10AndUnder_participants.tsv` from the Figshare record (`NKI <= 10`). Note that prior to
TemplateFlow 2.0, `tpl-NKI` mistakenly included this 13-child list as `template_sample.tsv`; this
template is the pediatric average built from those 13 children.

## Methods

The template was constructed with ANTs symmetric groupwise normalization (SyGN; Avants et al.,
2010, 2011a; Tustison et al., 2014). As in `tpl-NKI`, brain masks, brain probability maps (with
and without the cerebellum), and six tissue priors (`CSF`, `CGM`, `WM`, `SGM`, `BS`, `CBM`) were
propagated from the MICCAI 2012 Multi-Atlas Labeling Challenge atlases (Landman & Warfield, 2012;
Wang et al., 2013; Wang & Yushkevich, 2013) and augmented with Atropos CSF segmentation (Avants
et al., 2011b).

Empirical checks on the upstream masks verify that `desc-brain_mask` (`T_template0_BrainCerebellumMask`,
1,362,320 voxels) covers 100% of the cerebellum (`priors6 > 0.5`), whereas
`desc-brainNoCerebellum_mask` (`T_template0_BrainExtractionMask`, 1,308,812 voxels) matches
`label-brainNoCerebellum_probseg >= 0.5` (`Dice = 0.9984`) and covers only 10.8% of the
cerebellum. The two larger masks match the `tpl-NKI` naming: `desc-BrainCerebellumExtraction_mask`
(5,732,577 voxels) and `desc-BrainCerebellumRegistration_mask` (4,297,969 voxels, upstream
`T_template0ExtractionMask`).

The coordinates are in native ANTs template space (not aligned to MNI152); the centroid of the
brain mask lies at (1.0, 9.6, 17.1) mm in canonical RAS+ orientation.

## Files

All 14 images are curated from `NKI10andUnder.zip` via `scripts/curate.py`, reoriented losslessly
from upstream `LAS` storage to canonical `RAS+` on the exact world grid (192 × 256 × 256 voxels,
1.0 mm isotropic, origin [-95.5, -102.0, -127.0] mm), with NIfTI `sform_code` and `qform_code`
set to 5 (template) and spatial units set to millimeters:

| Files | Content |
|---|---|
| `res-1` `T1w` | Pediatric T1-weighted head average (`T_template0.nii.gz`, `int16` scaled with `scl_slope = max / 32767`) |
| `res-1` `desc-brain_T1w` | Brain-extracted T1-weighted average (`T_template0_BrainCerebellum.nii.gz`, `int16` scaled) |
| `res-1` `desc-brain_mask` | Brain mask including cerebellum (`T_template0_BrainCerebellumMask.nii.gz`, `uint8` unscaled) |
| `res-1` `desc-brainNoCerebellum_mask` | Brain mask excluding cerebellum (`T_template0_BrainExtractionMask.nii.gz`, `uint8` unscaled) |
| `res-1` `desc-BrainCerebellumExtraction_mask` | Dilated brain extraction mask (`T_template0_BrainCerebellumExtractionMask.nii.gz`, `uint8` unscaled) |
| `res-1` `desc-BrainCerebellumRegistration_mask` | Registration mask (`T_template0ExtractionMask.nii.gz`, `uint8` unscaled) |
| `res-1` `label-brain_probseg`, `label-brainNoCerebellum_probseg` | Brain probability maps with and without cerebellum (`float32`, clamped to [0, 1]) |
| `res-1` `label-{CSF,CGM,WM,SGM,BS,CBM}_probseg` | Six tissue priors (`Priors/priors1..6.nii.gz`, `int16` scaled with `scl_slope = max / 32767`) |

## License

The template is distributed under CC BY 4.0 (`CC-BY-4.0`, in `LICENSE`), the license recorded in
the DataCite and OAI-PMH metadata of the authors' Figshare record (Figshare's JSON API omits the
license field). Upstream source materials carry distinct terms: the NKI/Rockland Sample pilot
was shared through INDI under "Creative Commons License: Attribution - Non-Commercial"
(`CC-BY-NC`), and the MICCAI 2012 Multi-Atlas Labeling atlases from which the priors were
derived were released under `CC-BY-NC` using OASIS scans distributed for non-commercial academic
research. No upstream source states how those source terms bear on the averaged template.

## References

- Avants BB, Yushkevich P, Pluta J, Minkoff D, Korczykowski M, Detre J, Gee JC (2010). The optimal
  template effect in hippocampus studies of diseased populations. NeuroImage 49(3):2457-2466.
  https://doi.org/10.1016/j.neuroimage.2009.09.062
- Avants BB, Tustison NJ, Song G, Cook PA, Klein A, Gee JC (2011a). A reproducible evaluation of
  ANTs similarity metric performance in brain image registration. NeuroImage 54(3):2033-2044.
  https://doi.org/10.1016/j.neuroimage.2010.09.025
- Avants BB, Tustison NJ, Wu J, Cook PA, Gee JC (2011b). An open source multivariate framework for
  n-tissue segmentation with evaluation on public data. Neuroinformatics 9(4):381-400.
  https://doi.org/10.1007/s12021-011-9109-y
- Avants B, Tustison N (2018). ANTs/ANTsR Brain Templates (v2) [Data set]. Figshare.
  https://doi.org/10.6084/m9.figshare.915436.v2
- Landman B, Warfield S (2012). MICCAI 2012 workshop on multi-atlas labeling. In: MICCAI Grand
  Challenge and Workshop on Multi-Atlas Labeling. Nice, France: CreateSpace Independent Publishing
  Platform.
- Nooner KB, Colcombe SJ, Tobe RH, Mennes M, Benedict MM, Moreno AL, et al. (2012). The
  NKI-Rockland Sample: a model for accelerating the pace of discovery science in psychiatry. Front
  Neurosci 6:152. https://doi.org/10.3389/fnins.2012.00152
- Tustison NJ, Cook PA, Klein A, Song G, Das SR, Duda JT, Kandel BM, van Strien N, Stone JR, Gee
  JC, Avants BB (2014). Large-scale evaluation of ANTs and FreeSurfer cortical thickness
  measurements. NeuroImage 99:166-179. https://doi.org/10.1016/j.neuroimage.2014.05.044
- Wang H, Suh JW, Das SR, Pluta JB, Craige C, Yushkevich PA (2013). Multi-atlas segmentation with
  joint label fusion. IEEE Trans Pattern Anal Mach Intell 35(3):611-623.
  https://doi.org/10.1109/TPAMI.2012.143
- Wang H, Yushkevich PA (2013). Multi-atlas segmentation with joint label fusion and corrective
  learning: an open source implementation. Front Neuroinform 7:27.
  https://doi.org/10.3389/fninf.2013.00027
