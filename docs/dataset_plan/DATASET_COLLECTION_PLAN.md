# Dataset Collection & Annotation Plan

## AI Infrastructure Monitoring System - Telangana & Andhra Pradesh

---

## 1. Overview

This document outlines the comprehensive plan for collecting, annotating, and managing datasets for:
1. **Pothole Detection** (Image/Video Data)
2. **Illegal Construction Detection** (Satellite Imagery)
3. **GenAI RAG System** (Policy Documents)

---

## 2. Pothole Detection Dataset

### 2.1 Data Requirements

| Metric | Requirement |
|--------|-------------|
| **Total Images** | 50,000+ annotated images |
| **Video Hours** | 500+ hours of dashcam/CCTV footage |
| **Minimum Pothole Samples** | 100,000+ pothole instances |
| **Geographic Coverage** | All 6 GHMC zones + 13 AP districts |
| **Seasons** | All seasons (Monsoon, Summer, Winter) |
| **Time of Day** | Day (60%), Night (30%), Dawn/Dusk (10%) |

### 2.2 Data Collection Sources

#### A. Primary Sources
1. **GHMC CCTV Network**
   - 5,000+ cameras across Hyderabad
   - RTSP stream access
   - 24/7 continuous recording
   - Frame extraction at 5 FPS

2. **Municipal Vehicle Dashcams**
   - Install dashcams on 200+ municipal vehicles
   - GPS-tagged video recording
   - Daily route coverage
   - Automatic upload to central server

3. **Mobile App Crowdsourcing**
   - Citizen submissions via mobile app
   - Incentivization: Rs. 50 per verified pothole image
   - GPS mandatory
   - Quality checks before acceptance

4. **Dedicated Data Collection Drives**
   - 10 teams × 2 months
   - Systematic ward-by-ward coverage
   - Professional cameras (4K resolution)
   - Multiple angles per pothole

#### B. Secondary Sources
1. **Existing Datasets**
   - RDD2020 (Road Damage Dataset)
   - Pothole-600 dataset
   - Indian Road Dataset (if available)
   - Transfer learning from these datasets

2. **Partnerships**
   - Uber/Ola dashcam data (anonymized)
   - Logistics companies
   - Google Street View data

### 2.3 Image Specifications

| Parameter | Specification |
|-----------|---------------|
| **Resolution** | Minimum 1920×1080 (Full HD) |
| **Format** | JPEG, PNG |
| **Color Space** | RGB |
| **File Size** | 1-5 MB per image |
| **Metadata** | GPS, Timestamp, Camera ID, Weather |

### 2.4 Annotation Schema

#### A. Bounding Box Annotations
```json
{
  "image_id": "IMG_001234",
  "file_path": "/data/raw/zone1/img_001234.jpg",
  "width": 1920,
  "height": 1080,
  "annotations": [
    {
      "class": "pothole",
      "bbox": [x, y, width, height],
      "severity": "moderate",
      "estimated_depth_cm": 3.5,
      "estimated_area_sqm": 0.45,
      "confidence": 1.0,
      "annotator_id": "ANN_123"
    }
  ],
  "metadata": {
    "latitude": 17.385044,
    "longitude": 78.486671,
    "zone": "Serilingampally",
    "ward": "Ward-83",
    "road_type": "main_road",
    "weather": "dry",
    "lighting": "day",
    "captured_at": "2024-01-15T10:30:00Z"
  }
}
```

#### B. Severity Classification
- **Minor**: 0-2 cm depth, <0.2 sqm area
- **Moderate**: 2-5 cm depth, 0.2-0.5 sqm area
- **Severe**: >5 cm depth, >0.5 sqm area

#### C. Additional Labels
- Road type: highway, main_road, residential, rural
- Surface type: asphalt, concrete, gravel
- Weather: dry, wet, rainy
- Lighting: day, night, dawn, dusk

### 2.5 Annotation Tools

1. **Primary Tool**: LabelImg / CVAT
   - YOLO format export
   - Bounding box annotation
   - Multi-class support

2. **Quality Control**: Label Studio
   - Review annotations
   - Inter-annotator agreement
   - Version control

3. **Automated Pre-annotation**
   - Use existing models for initial labels
   - Human verification required
   - Speeds up 50% of annotation work

### 2.6 Annotation Workflow

```
1. Data Collection
   ↓
2. Quality Check (Resolution, GPS, etc.)
   ↓
3. Data Cleaning (Remove duplicates, blur faces)
   ↓
4. Automated Pre-annotation (Optional)
   ↓
5. Manual Annotation (Team of 20 annotators)
   ↓
6. Quality Review (2 reviewers per image)
   ↓
7. Inter-annotator Agreement Check
   ↓
8. Final Dataset Export
   ↓
9. Train/Val/Test Split (70/15/15)
```

### 2.7 Annotation Team

| Role | Count | Responsibility |
|------|-------|----------------|
| **Lead Annotator** | 2 | Define guidelines, quality control |
| **Annotators** | 20 | Primary annotation work |
| **Reviewers** | 4 | Quality assurance |
| **Data Engineer** | 2 | Dataset management, tools |

**Timeline**: 6 months for complete dataset
**Budget**: ₹40 lakhs (Rs. 8 per image × 50,000 images)

---

## 3. Illegal Construction Detection Dataset

### 3.1 Data Requirements

| Metric | Requirement |
|--------|-------------|
| **Satellite Images** | 10,000+ high-resolution images |
| **Coverage Area** | Hyderabad (650 km²) + 13 AP cities |
| **Temporal Range** | 5-year historical data |
| **Resolution** | <1 meter per pixel |
| **Building Samples** | 500,000+ building footprints |

### 3.2 Data Collection Sources

#### A. Satellite Imagery Providers
1. **Google Earth Engine**
   - Sentinel-2 (10m resolution, free)
   - Landsat 8 (30m resolution, free)
   - Historical imagery available

2. **ISRO Bhuvan**
   - CartoSat-2 (0.8m resolution)
   - ResourceSat imagery
   - Government partnership for access

3. **Commercial Providers**
   - Planet Labs (3m resolution)
   - Maxar/DigitalGlobe (0.3m resolution)
   - Cost: $10-20 per km²

4. **Drone Imagery**
   - High-density urban areas
   - 0.05m resolution
   - Complements satellite data

#### B. Ground Truth Data
1. **GHMC Building Approval Records**
   - Approved building plans
   - Floor area ratios
   - Number of floors
   - Survey numbers

2. **Field Surveys**
   - Ground verification teams
   - High-violation areas
   - Photo documentation

### 3.3 Image Specifications

| Parameter | Specification |
|-----------|---------------|
| **Resolution** | 0.5-1 meter per pixel |
| **Bands** | RGB + NIR (optional) |
| **Format** | GeoTIFF |
| **Projection** | WGS84 / UTM Zone 44N |
| **Cloud Cover** | <10% |
| **Temporal Gap** | 6-12 months between images |

### 3.4 Annotation Schema

#### A. Building Segmentation
```json
{
  "image_id": "SAT_HYD_001",
  "file_path": "/data/satellite/hyderabad/tile_001.tif",
  "coordinates": {
    "top_left": [78.4867, 17.3850],
    "bottom_right": [78.4967, 17.3750]
  },
  "annotations": [
    {
      "building_id": "BLD_001",
      "polygon": [[x1,y1], [x2,y2], ...],
      "class": "building",
      "has_permit": true,
      "permit_number": "GHMC-2023-12345",
      "approved_floors": 3,
      "estimated_floors": 4,
      "approved_area_sqm": 2000,
      "detected_area_sqm": 2450,
      "violation_type": "floor_extension",
      "survey_number": "123/A"
    }
  ],
  "metadata": {
    "capture_date": "2024-01-15",
    "zone": "Kukatpally",
    "resolution_m": 0.5,
    "source": "CartoSat-2"
  }
}
```

#### B. Violation Types
1. **No Permit**: Construction without approval
2. **Floor Extension**: More floors than approved
3. **Area Violation**: Exceeds approved area
4. **Zoning Violation**: Wrong usage (commercial in residential)
5. **Encroachment**: On public land, water bodies, roads

### 3.5 Annotation Tools

1. **QGIS**: Geographic annotation
2. **ArcGIS Pro**: Professional GIS workflows
3. **RoboFlow**: Building segmentation
4. **Supervisely**: Polygon annotation

### 3.6 Change Detection Pairs

- Historical Image (T1) + Current Image (T2)
- Aligned and co-registered
- Label new constructions
- Minimum 100 change detection pairs per zone

### 3.7 Dataset Structure

```
satellite_dataset/
├── images/
│   ├── zone_1/
│   │   ├── 2019/
│   │   ├── 2020/
│   │   ├── 2021/
│   │   ├── 2022/
│   │   ├── 2023/
│   │   └── 2024/
│   ├── zone_2/
│   └── ...
├── masks/
│   ├── zone_1/
│   │   └── building_masks/
│   └── ...
├── metadata/
│   ├── building_permits.csv
│   ├── survey_numbers.csv
│   └── violations.csv
└── annotations/
    ├── coco_format.json
    └── yolo_format/
```

**Timeline**: 8 months
**Budget**: ₹60 lakhs (Imagery cost + annotation)

---

## 4. GenAI RAG Dataset

### 4.1 Policy Document Collection

| Document Type | Count | Source |
|---------------|-------|--------|
| **GHMC Building Rules** | 50+ PDFs | GHMC website, govt. orders |
| **Road Maintenance Policies** | 30+ PDFs | PWD, GHMC circulars |
| **Zoning Regulations** | 40+ PDFs | HMDA, Town Planning |
| **FAQ Documents** | 20+ | Citizen service portals |
| **Legal Judgments** | 100+ | Construction-related cases |
| **Hindi/Telugu Translations** | All | Multi-language support |

### 4.2 Document Processing

#### A. OCR for Scanned PDFs
- Tool: Tesseract OCR + Telugu OCR
- Quality check: Manual verification
- Output: Machine-readable text

#### B. Text Extraction
- Tool: PyPDF2, PDFMiner
- Preserve formatting and structure
- Extract tables separately

#### C. Chunking Strategy
- Chunk size: 1000 characters
- Overlap: 200 characters
- Preserve sentence boundaries

### 4.3 Embedding Generation

- Model: OpenAI text-embedding-ada-002
- Dimension: 1536
- Store in ChromaDB vector database

### 4.4 Q&A Dataset for Fine-tuning

Create 5,000+ question-answer pairs:

```json
{
  "id": "QA_001",
  "question": "How do I report a pothole in Hyderabad?",
  "answer": "You can report potholes through: 1) GHMC mobile app...",
  "source_document": "ghmc_pothole_guidelines.pdf",
  "language": "en",
  "category": "pothole_reporting"
}
```

Categories:
- Pothole reporting
- Building permissions
- Construction violations
- Zoning rules
- Complaint tracking

**Timeline**: 3 months
**Budget**: ₹15 lakhs

---

## 5. Data Storage & Management

### 5.1 Storage Architecture

```
/data/
├── raw/
│   ├── potholes/
│   │   ├── cctv/
│   │   ├── dashcam/
│   │   ├── mobile/
│   │   └── drone/
│   ├── satellite/
│   │   ├── hyderabad/
│   │   └── andhra_pradesh/
│   └── documents/
│       └── policies/
├── processed/
│   ├── potholes/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   ├── construction/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   └── embeddings/
├── annotations/
│   ├── pothole_annotations.json
│   └── construction_annotations.json
└── metadata/
    ├── dataset_info.yaml
    └── statistics.json
```

### 5.2 Data Versioning

- Tool: DVC (Data Version Control)
- Git-like versioning for datasets
- Track changes, rollback capability
- Integration with Git

### 5.3 Data Security

- Encryption at rest (AES-256)
- Access control (Role-based)
- Audit logs for all access
- Anonymize citizen data

### 5.4 Backup Strategy

- Daily incremental backups
- Weekly full backups
- 3-2-1 rule: 3 copies, 2 media, 1 offsite
- Cloud + NAS storage

---

## 6. Quality Assurance

### 6.1 Quality Metrics

| Metric | Target |
|--------|--------|
| **Annotation Accuracy** | >95% |
| **Inter-annotator Agreement** | Cohen's Kappa >0.85 |
| **GPS Accuracy** | <10 meters |
| **Image Quality (Blur)** | <5% rejected |
| **Duplicate Rate** | <1% |

### 6.2 Quality Control Process

1. **Automated Checks**
   - Resolution validation
   - GPS coordinate validation
   - Duplicate detection (perceptual hashing)
   - Blur detection

2. **Manual Review**
   - 10% random sample review
   - Difficult cases escalation
   - Edge case documentation

3. **Inter-annotator Agreement**
   - 5% overlap annotations
   - Calculate Cohen's Kappa
   - Retrain annotators if <0.8

---

## 7. Ethics & Privacy

### 7.1 Privacy Considerations

- Blur faces and vehicle number plates
- No identifiable personal information
- Citizen consent for mobile uploads
- Compliance with data protection laws

### 7.2 Bias Mitigation

- Balanced representation across:
  - Geographic zones
  - Socioeconomic areas
  - Road types
  - Seasons
- Regular bias audits

### 7.3 Data Usage Agreement

- Clear terms for data contributors
- Transparency about AI usage
- Option to delete contributed data
- Credit to data sources

---

## 8. Dataset Release

### 8.1 Public Release (Optional)

- Anonymized subset for research
- Open dataset license (CC BY 4.0)
- Kaggle/GitHub release
- Academic partnerships

### 8.2 Internal Use

- Production model training
- Continuous improvement
- A/B testing
- Model benchmarking

---

## 9. Budget Summary

| Component | Cost (INR) |
|-----------|------------|
| **Pothole Dataset** | ₹40,00,000 |
| - Collection drives | ₹15,00,000 |
| - Annotation | ₹20,00,000 |
| - Tools & infrastructure | ₹5,00,000 |
| **Satellite Dataset** | ₹60,00,000 |
| - Imagery purchase | ₹35,00,000 |
| - Drone surveys | ₹10,00,000 |
| - Annotation | ₹15,00,000 |
| **GenAI Documents** | ₹15,00,000 |
| - Document digitization | ₹5,00,000 |
| - OCR & processing | ₹5,00,000 |
| - Q&A creation | ₹5,00,000 |
| **Storage & Infrastructure** | ₹10,00,000 |
| **Contingency (10%)** | ₹12,50,000 |
| **TOTAL** | ₹1,37,50,000 |

---

## 10. Timeline

| Phase | Duration | Deliverable |
|-------|----------|-------------|
| **Phase 1: Setup** | Month 1-2 | Tools, teams, guidelines |
| **Phase 2: Pilot** | Month 3 | 1,000 annotated samples |
| **Phase 3: Full Collection** | Month 4-9 | Complete dataset |
| **Phase 4: Quality Review** | Month 10 | Final validation |
| **Phase 5: Model Training** | Month 11-12 | Trained models |

---

**Document Version**: 1.0
**Last Updated**: January 2024
**Owner**: AI Infrastructure Monitoring Project Team
