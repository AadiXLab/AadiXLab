# SENTINEL X — AI-Based Surveillance Anomaly Detection

> Academic team project · Computer Science & Engineering (Data Science), UPES

SENTINEL X is a computer vision prototype that processes recorded surveillance video, flags candidate anomalies, and supports a human reviewer through interpretable event evidence. The project integrates established computer-vision components with configurable event logic and a context-aware risk-scoring workflow, rather than claiming a novel detector.

![System architecture](../assets/sentinel-x-architecture.svg)

## Capabilities

| Component | Documented approach |
| --- | --- |
| Video ingestion | OpenCV video decoding and frame sampling |
| Detection | YOLOv8; HOG person detection when YOLOv8 is unavailable |
| Tracking | IoU and centroid-based association with track histories |
| Behavior analysis | Loitering, candidate unattended objects and unusual movement |
| Risk assessment | Configurable event indicators, context and weighted score fusion |
| Evidence | Timestamp, frame index, bounding box, event type, score, contributors and screenshot |
| Human review | Streamlit dashboard with filtering, timeline, image gallery and CSV export |

### Technical contribution

The system brings detection, tracking, temporal behavior analysis, risk prioritization and operator review into a modular Python pipeline. Dwell time and occupancy logic support candidate loitering alerts; object histories support candidate unattended-object events; region-level optical-flow deviations support unusual-movement detection. Event scores support prioritization rather than a calibrated probability of harm. Detection failures, occlusion, tracking fragmentation and camera motion can create false positives or false negatives.

## Evaluation protocol

The documented workflow uses the Avenue Dataset test split (21 videos in the project specification), converts MATLAB annotations to JSON, processes available videos, and compares predicted regions with ground truth using Intersection over Union (IoU) at multiple thresholds. Preliminary results in the academic report lack raw prediction files and complete metric definitions, so no performance numbers or claims of independent validation are presented here.

## Responsible use and limitations

- Intended as a research and human-review prototype, not an autonomous security decision-maker.
- Candidate anomalies are not proof of intent or wrongdoing.
- HOG fallback has reduced class coverage and does not provide equivalent object detection.
- Use authorized footage, protect video and evidence logs, and apply appropriate retention and access controls.
- Source distribution, third-party weights and dataset licensing should be checked before publishing project materials.

## Project status

The [public SENTINEL X repository](https://github.com/AadiXLab/SENTINEL-X) now includes the approved original team source code, local installation commands, Streamlit dashboard, configuration, and evaluation scripts. Python syntax was checked; full runtime and evaluation reproduction remain unverified. Model weights and benchmark footage are not bundled. The project was developed as a team; the repository retains original contributor credits and provenance.

[Return to the profile](https://github.com/AadiXLab)
