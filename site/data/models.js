// Curated entries. To correct or add one, edit this file and open a pull request.
// old and chg: the scores published at SYNASC 2025 (doi:10.1109/SYNASC69064.2025.00068) and why they changed.
window.BENCH = {
  models: [
    { name: "PO-GUISE", src: "article", P: 1, D: 1, T: 1, C: 1, old: { P: 3, D: 2, T: 1, C: 1 }, mod: "Raw video", ev: "pre", url: "https://arxiv.org/abs/2407.13750",
      chg: "Privacy 3 to 1: the network receives infrared or RGB video, and pose is something it predicts. Deployment 2 to 1: driver monitoring data, but no measurement on a device.",
      input: "16-frame NIR or RGB clips", par: null, pl: "n/r", gf: 269, cn: "269 GFLOPs per clip",
      why: ["NIR or RGB clips; pose is a predicted target, not an input", "Drive&Act and 3MDAD, no device measurements", "16-frame clips", "Global tokens, no object detector"], note: "" },
    { name: "VideoMAE-V2", src: "article", P: 1, D: 0, T: 2, C: 1, old: { P: 1, D: 0, T: 2, C: 0 }, mod: "Raw video", ev: "pub", url: "https://arxiv.org/abs/2303.16727",
      chg: "Context 0 to 1: full frames carry scene and object cues, even without a dedicated module.",
      input: "RGB clips", par: 1011, pl: "1,011M", gf: 2544, cn: "≈2,544 GFLOPs per view, 15 views",
      why: ["Raw RGB clips", "Benchmarks only; 64 A100 GPUs for pre-training", "Temporal action detection on THUMOS14 and FineAction", "Full frames, no object or language module"], note: "" },
    { name: "I3D", src: "site", P: 1, D: 0, T: 1, C: 1, mod: "Raw video with optical flow", ev: "pub", url: "https://arxiv.org/abs/1705.07750",
      input: "RGB and optical flow", par: 25, pl: "25M", gf: null, cn: "FLOPs not reported",
      why: ["RGB and optical flow", "Kinetics, UCF101 and HMDB51 only", "64-frame snippets in training; trimmed test clips", "Implicit scene cues, no actor or object modeling"], note: "" },
    { name: "InternVideo2", src: "article", P: 1, D: 0, T: 2, C: 2, old: { P: 1, D: 0, T: 2, C: 2 }, mod: "Vision-language", ev: "pub", url: "https://arxiv.org/abs/2403.15377",
      chg: "Unchanged.",
      input: "Raw video, audio and text tokens", par: 6000, pl: "6B", gf: null, cn: "FLOPs not reported",
      why: ["Raw video and audio", "Trained on 256 A100 GPUs for 18 days", "Temporal action localization and grounding", "Video, audio, speech and text alignment"], note: "The exact PRMS is 0.09998, just under the 0.10 limit of class C." },
    { name: "Video-LLaVA", src: "article", P: 1, D: 0, T: 1, C: 2, old: { P: 1, D: 1, T: 1, C: 2 }, mod: "Vision-language", ev: "pub", url: "https://arxiv.org/abs/2311.10122",
      chg: "Deployment 1 to 0: question answering on web video no longer counts as realistic testing.",
      input: "RGB frames and a text prompt", par: 7000, pl: "7B", gf: null, cn: "FLOPs not reported; parameters are those of the language model",
      why: ["Raw RGB frames", "Web video question answering; 8 A100 GPUs for 3 to 4 days", "8 uniformly sampled frames", "LanguageBind vision-language alignment"], note: "" },
    { name: "PRECIS-AutoML", src: "site", P: 2, D: 1, T: 1, C: 2, mod: "RGB, depth and skeleton", ev: "pub", url: "https://doi.org/10.1109/ACCESS.2020.3013406",
      input: "RGB-derived motion images, depth maps and skeleton images", par: null, pl: "n/r", gf: null, cn: "Not reported; 0.1 to 1.8 s per video on a remote server",
      why: ["RGB-derived streams fused with depth and skeleton", "Assistive data (PRECIS HAR), but inference on a remote server", "Trimmed clips up to 12 s", "Detected objects mapped to activities"], note: "" },
    { name: "PoseConv3D", src: "site", P: 3, D: 0, T: 1, C: 0, mod: "Skeleton", ev: "pub", url: "https://arxiv.org/abs/2104.13586",
      input: "2D keypoint heatmap volumes", par: 2, pl: "2.0M", gf: 15.9, cn: "15.9 GFLOPs with the SlowOnly backbone; the pose estimator is not included",
      why: ["Keypoint heatmaps only", "Academic benchmarks, FLOPs only", "32 to 48 frames per clip", "No scene or object input"], note: "The variant that also reads RGB video is not the one scored here." },
    { name: "LearnableCube", src: "article", P: 3, D: 0, T: 1, C: 1, old: { P: 3, D: 0, T: 1, C: 0 }, mod: "Anonymized or encrypted video", ev: "pub", url: "https://openaccess.thecvf.com/content/WACV2024/html/Ishikawa_Learnable_Cube-Based_Video_Encryption_for_Privacy-Preserving_Action_Recognition_WACV_2024_paper.html",
      chg: "Context 0 to 1: the transformer still computes on the full frame, although encrypted.",
      input: "Video encrypted on the client by cube and pixel shuffling", par: null, pl: "n/r", gf: null, cn: "Not reported",
      why: ["Client-side encryption of the whole video", "General benchmarks, cloud inference, trained on 8 A100 GPUs", "16-frame clips", "The transformer computes on the full encrypted frame"], note: "" },
    { name: "DeepConvLSTM", src: "site", P: 3, D: 2, T: 1, C: 0, mod: "Wearable sensor", ev: "pub", url: "https://doi.org/10.1038/s41598-025-98571-2",
      input: "Triaxial acceleration from one phone in a trouser pocket", par: 0.130134, pl: "0.13M", gf: 0.014, cn: "0.014 billion operations per inference; 21 ms, 29.1 KB RAM and 189.6 KB flash on an Arduino Nano 33 BLE Sense Rev2",
      why: ["Accelerometer only", "Measured on an Arduino Nano 33 BLE and evaluated on WISDM", "5-second windows", "Motion signals only"], note: "WISDM activities are scripted, and the test split is random rather than by person." }
  ],
  // name: [size, classes, [[model, protocol, value in %, metric], ...], type of data]
  datasets: {
    "Kinetics-400": ["306,245", "400", [["VideoMAE-V2", "Standard split", 90.0, "Top-1"], ["InternVideo2", "Fine-tuned", 92.1, "Top-1"], ["LearnableCube", "Standard split", 80.2, "Top-1"], ["PoseConv3D", "Standard split", 47.7, "Top-1"], ["I3D", "Kinetics test set", 74.2, "Top-1"]], "Web video"],
    "HMDB51": ["6,766", "51", [["VideoMAE-V2", "Standard splits", 88.1, "Top-1"], ["InternVideo2", "Linear probe", 80.7, "Top-1"], ["LearnableCube", "Standard split", 70.0, "Top-1"], ["PO-GUISE", "3 official splits", 82.83, "Top-1"], ["I3D", "3 official splits", 80.7, "Top-1"]], "Films and web video"],
    "UCF101": ["13,320", "101", [["VideoMAE-V2", "Standard splits", 99.6, "Top-1"], ["InternVideo2", "Linear probe", 97.3, "Top-1"], ["LearnableCube", "Standard split", 95.6, "Top-1"], ["I3D", "3 official splits", 98.0, "Top-1"]], "Web video"],
    "Something-Something V2": ["220,847", "174", [["VideoMAE-V2", "Standard split", 77.0, "Top-1"], ["InternVideo2", "Fine-tuned", 77.5, "Top-1"], ["LearnableCube", "Standard split", 69.0, "Top-1"]], "Actions with objects"],
    "ActivityNet-QA": ["5,800", "open-ended", [["Video-LLaVA", "Zero-shot", 45.3, "Accuracy"]], "Questions about web video"],
    "NTU RGB+D 60": ["56,880", "60", [["PoseConv3D", "Cross-subject", 94.1, "Top-1"], ["PRECIS-AutoML", "60/20/20 split", 90.95, "Accuracy"]], "Lab recordings with depth and skeleton"],
    "PRECIS HAR": ["800", "16", [["PRECIS-AutoML", "Subject split", 94.38, "Accuracy"]], "Daily activities with depth"],
    "Drive&Act": ["12 h of video", "34", [["PO-GUISE", "3 official splits", 63.24, "Macro accuracy"]], "Driver monitoring"],
    "WISDM": ["1,098,207 samples", "6", [["DeepConvLSTM", "Random 67/33 split", 98.24, "Accuracy (97.09 in INT8)"]], "Phone accelerometer"]
  }
};
