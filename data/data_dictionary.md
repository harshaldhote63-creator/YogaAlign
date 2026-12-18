# YogaLine Exercise Database – Data Dictionary

This document specifies every table, field name, JSON/Pandas data type, nullability rule, and allowed value in the YogaLine 27-Condition Exercise Recommendation Database.

---

## 1. `exercise_recommendations.json` & `exercise_recommendations.csv`

Each row/object represents **one condition-specific exercise recommendation** for **adult users (18+)**. An exercise that appears under two conditions is evaluated separately for each condition with distinct benefits, precautions, contraindications, and source citations.

| Field Name | JSON Type | CSV / Pandas Type | Nullable | Description & Expected Values |
| :--- | :--- | :--- | :---: | :--- |
| `exercise_id` | `string` | `object (str)` | No | Globally unique identifier (e.g., `EX-T1D-001`, `EX-OST-005`). |
| `condition_id` | `string` | `object (str)` | No | Foreign key to `conditions.json` (`COND-01` to `COND-27`). |
| `condition` | `string` | `object (str)` | No | Canonical display name of the health condition. |
| `exercise_name` | `string` | `object (str)` | No | Clear, non-stigmatising clinical or pose name. |
| `category` | `string` | `object (str)` | No | One of: `Walking`, `Low-Impact Aerobic`, `Strength Training`, `Yoga`, `Mobility`, `Stretching`, `Balance`, `Breathing & Relaxation`, `Rehabilitation`, `Aquatic Exercise`. |
| `description` | `string` | `object (str)` | No | Original 1–2 sentence clinical summary of the activity. |
| `potential_benefits` | `string` | `object (str)` | No | Condition-specific evidence-grounded benefits without cure/reversal claims. |
| `instructions` | `string[]` | `object (str)` | No | Step-by-step instructions (JSON array; numbered ` \| `-separated string in CSV). |
| `suggested_duration` | `string \| null` | `object (str/NaN)` | Yes | Duration **only** when supported by the cited guideline; `null` / empty otherwise. |
| `suggested_frequency` | `string \| null` | `object (str/NaN)` | Yes | Weekly frequency **only** when supported by the cited guideline; `null` / empty otherwise. |
| `intensity` | `string \| null` | `object (str/NaN)` | Yes | Intensity descriptor (e.g., `Light`, `Moderate`, `Individually prescribed`) or `null`. |
| `equipment` | `string` | `object (str)` | No | Required or helpful equipment (`"None"` when no equipment is needed). |
| `modifications` | `string` | `object (str)` | No | Easier, seated, prop-supported, or flare-adapted modifications. |
| `precautions` | `string` | `object (str)` | No | Condition-specific safety advice and monitoring notes. |
| `contraindications` | `string \| null` | `object (str/NaN)` | Yes | Red flags or scenarios where the exercise should be avoided; `null` if none specified. |
| `professional_guidance` | `string` | `object (str)` | No | Explicit guidance on when physician, physiotherapist, or supervised rehab input is required. |
| `evidence_type` | `string` | `object (str)` | No | One of: `Condition-Specific Clinical Guideline`, `Condition-Specific Clinical Research`, `General Physical Activity Guideline`, `Emerging / Limited Yoga Evidence`. |
| `population` | `string` | `object (str)` | No | Target adult population covered (strictly `Adults (18+)` or adult subgroups). |
| `source_id` | `string` | `object (str)` | No | Foreign key to `sources.json` (`SRC-01` to `SRC-30`). |
| `difficulty_level` | `string` | `object (str)` | No | Extensibility field: `Gentle`, `Beginner`, `Moderate`, `Supervised / Clinical`. |
| `pose_category` | `string \| null` | `object (str/NaN)` | Yes | Extensibility field: `Standing`, `Seated`, `Supine`, `Quadruped`, `Cardio / Locomotion`, `Breathwork`, `Aquatic`, `Resistance`, or `null`. |
| `mediapipe_posture_eligible` | `boolean` | `bool` | No | Indicates whether the exercise/pose is suitable for YogaLine Part 2 webcam MediaPipe alignment monitoring. |
| `mediapipe_pose_key` | `string \| null` | `object (str/NaN)` | Yes | Machine-readable key mapping to future YogaLine MediaPipe pose detectors (e.g., `chair_squat`, `cat_cow`, `bridge_pose`, `tree_pose_supported`, `warrior_ii_modified`, `bird_dog`, `mountain_posture_alignment`, `chin_tuck_alignment`, `scapular_retraction`, `single_leg_stand_supported`, `tandem_stance_supported`). |
| `exercise_image_url` | `null` | `NaN` | Yes | Reserved empty slot for verified future exercise imagery (never fabricated). |
| `pose_reference_image_url` | `null` | `NaN` | Yes | Reserved empty slot for verified future yoga pose reference plates. |
| `video_demo_url` | `null` | `NaN` | Yes | Reserved empty slot for verified future demonstration videos. |
| `safety_tags` | `string[]` | `object (str)` | No | Machine-readable clinical risk tags (`;`-delimited in CSV) used by `streamlit_integration.py` to detect multi-condition conflicts (e.g., `spinal_flexion`, `spinal_twist`, `mild_inversion`, `weight_bearing_lower_limb`, `resistance_load`, `supervised_rehab_preferred`). |

> **CSV Convenience Columns:** `exercise_recommendations.csv` additionally denormalises `source_organisation`, `source_title`, `source_url`, `publication_date`, and `access_date` for zero-join Pandas exploration while keeping `source_id` as the canonical relational key.

---

## 2. `conditions.json`

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `condition_id` | `string` | Primary key (`COND-01` through `COND-27`). |
| `condition_name` | `string` | Official condition label kept distinct (e.g., Type 1 vs. Type 2 Diabetes vs. Prediabetes). |
| `condition_category` | `string` | Clinical domain grouping (8 domains). |
| `short_description` | `string` | Concise clinical overview of the condition and movement role. |
| `general_safety_note` | `string` | Condition-level medical safety guidance shown prominently in Streamlit. |
| `requires_medical_clearance_priority` | `string` | `High`, `Moderate`, or `Standard` indicator for clinician clearance emphasis. |
| `evidence_gap_note` | `string` | Transparent note identifying where clinical or yoga-specific evidence is limited. |

---

## 3. `sources.json`

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `source_id` | `string` | Primary key (`SRC-01` through `SRC-30`). |
| `source_title` | `string` | Exact title of the guideline, web resource, or systematic review. |
| `organisation` | `string` | Issuing medical body (WHO, NHS, CDC, ADA, AHA, ACR, BHOF, NCCIH, NIAMS, NIDDK, NIMH, NINDS, Asthma + Lung UK, Arthritis Foundation, Monash PCOS Network, Cochrane). |
| `source_url` | `string` | Verified canonical direct URL or DOI link. |
| `publication_date` | `string` | Publication or review date where available. |
| `access_date` | `string` | ISO date (`2026-12-07`) when source details were verified. |
| `source_type` | `string` | Guideline / Government Health Authority / Clinical Practice Guideline / Peer-Reviewed Systematic Review. |
| `supported_conditions` | `string[]` | List of `condition_id` values informed by this source. |
| `evidence_summary` | `string` | Original concise synthesis of the guideline's recommendations. |

---

## 4. `multi_condition_conflict_rules.json`

Declarative safety matrix flagging cross-condition conflicts (for example, `COND-12` Osteoporosis + `COND-07` Lower Back Pain flagging `spinal_flexion` and `spinal_twist` exercises) so multi-condition selections in Streamlit trigger explicit warnings instead of silently merging potentially unsafe exercises.
