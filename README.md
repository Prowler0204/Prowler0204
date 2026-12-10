<img src="assets/fig1.svg" width="100%" alt="Chirayu Sakarkar. Measuring the world in pixels, points and spectrograms. Six small illustrative panels show the same question one dimension at a time: a DNA sequence, a bird-call spectrogram, a street scene, a range image of a tree, a point cloud and Gaussian splats.">

BS-MS student in Data Science & Engineering at **IISER Bhopal**. I build models that see and listen under real constraints, and I test camera-based 3D reconstruction against laser scans of real trees.

Most of my work starts with a sensor and a constraint: a microphone on a microcontroller, a street camera that rarely sees a dog or a van, a laser scanner and a camera pointed at the same tree and disagreeing about its scale. I like finding out why, at the point where the data, the model and the physical world stop agreeing, and then building what makes them agree again.

`computer vision` `3D point clouds` `Gaussian splatting` `LiDAR` `edge AI` `bio-acoustics`

## Selected work

**I. Can a camera measure a canopy?** · GeoAI4Cities Lab, IISER Bhopal · 2026  
3D Gaussian Splatting evaluated against terrestrial laser scanning for leaf area index, with an automated pipeline that recovers metric scale: outlier removal, DBSCAN, PCA scale, a rotation sweep, then point-to-plane ICP. Alignment recovers scale well on most specimens; the leaf-area numbers still disagree on some plants, which is the interesting part.  
Code: [nir_feature-to-3dgs](https://github.com/Prowler0204/nir_feature-to-3dgs)

**II. C.H.I.R.P.** · Course project  
*Convolutional High-efficiency Inference & Real-time Predictor.* Yes, it listens to birds: ten species from the IISER Bhopal campus, told apart on an ESP32 by a 36K-parameter model in under 96 KB of peak SRAM, with sub-250 ms latency.

**III. Robust detection in Indian street scenes** · Sept – Dec 2025  
YOLOv8m on 740+ custom-annotated images with severe class imbalance. The loss function was rebuilt fourteen-plus times to find the rare classes (a dog, a van). The version that stuck, a focal + Poly + QFL hybrid, lifted mAP50 from 0.39 to 0.44.

**IV. 3D point cloud annotation** · Dec 2024 – Jan 2025  
Raw LiDAR from the GeoAI4Cities Lab, processed and annotated semantically to build training sets for self-supervised learning models.

## Built from scratch, to understand them

| Repository | Inside |
|---|---|
| [glove_reading_project](https://github.com/Prowler0204/glove_reading_project) | Stanford's GloVe read closely: annotated C sources and a PyTorch re-implementation |

## Side quest

**[Until I Can Bring You Real Ones](https://prowler0204.github.io/until-i-can-bring-you-real-ones/)**: a floral atelier between Earth and the stars. 127 procedurally grown 3D flower species, each built from its botanical structure (phyllotaxis discs, spiral roses, racemes, umbels), arranged in a bouquet studio and kept in the browser. Flowers that keep, for when real ones can't be sent. Code: [until-i-can-bring-you-real-ones](https://github.com/Prowler0204/until-i-can-bring-you-real-ones)

## Notebook

**2026** · 3D Gaussian Splatting research intern, GeoAI4Cities Lab, IISER Bhopal  
**2025** · Summer research intern, Dept. of Biological Sciences, IISER Bhopal: stop-codon-free regions in primate genomes  
**2024** · 3D spatial point cloud intern, Dept. of Data Science & Engineering, IISER Bhopal

## Toolkit

No skill bars here: evidence, not percentages.

**Languages** · Python · R · Bash · C++ · SQL · LaTeX  
**Learning** · PyTorch · TensorFlow Lite (INT8) · YOLOv8 · scikit-learn · OpenCV  
**3D & spatial** · LiDAR / TLS · 3D Gaussian Splatting · Open3D · COLMAP  
**Systems** · CUDA · ESP32 · Linux · Git

## Before the datasets, there were rinks

Roller hockey: state champion with Amravati at Under-14 (gold), then selected for Maharashtra at the national level in the Under-17 category (2019). Sports Head Boy at Podar International School (2018 – 19), and a year in the IISER Bhopal Debate Club (2023 – 24), which still helps when arguing with a loss curve.

## Contact

Research, internships or anything spatial: write to me.

**Email** · [chirayus23@iiserb.ac.in](mailto:chirayus23@iiserb.ac.in) · [sakarkarchirayu@gmail.com](mailto:sakarkarchirayu@gmail.com)  
**LinkedIn** · [chirayu-sakarkar](https://www.linkedin.com/in/chirayu-sakarkar)
<!-- Add the portfolio link once prowler0204.github.io is deployed. -->

<sub>The banner is procedural and illustrative, not data ([how it's drawn](tools/make_banner.py)). Set in Newsreader and IBM Plex Mono, in the style of my portfolio.</sub>
