
# Data Quality Report

## 1. Building Metadata

- Total records: 1,636
- Total columns: 32
- Distinct building IDs: 1,636
- Duplicate building IDs: 0
- Missing building IDs: 0
- Distinct sites: 19

### Initial Findings

- Building identifiers are complete and unique.
- Building and site identifiers contain no missing values.
- Approximately 1% of building usage classifications are missing.
- Kaggle-specific identifiers contain missing values.

### Cleaning Decisions

- Use building_id as the primary key.
- Retain all building records at this stage.
- Exclude Kaggle-specific identifiers from the final analytical model.
- Investigate missing building usage classifications before replacement.



### Floor Area Validation

- Total records: 1,636
- Missing values: 0
- Errors: 0
- Zero values: 0
- Negative values: 0
- Minimum floor area: 26.3 m²
- Maximum floor area: 81,290.1 m²
- Average floor area: approximately 8,224.03 m²

**Cleaning Decision:** Retain all floor area values. Use the sqm column for standardised electricity consumption intensity calculations and exclude the redundant sqft column.

### Geographical Data Quality

- Latitude: approximately 14% missing.
- Longitude: approximately 14% missing.

**Cleaning Decision:** Retain buildings with missing geographical coordinates, as these values are not essential for electricity consumption analysis.


### Primary Building Usage Validation

- Total records: 1,636
- Errors: 0
- Null values: 0
- Empty strings: 21 (1.28%)
- Distinct values: 17, including the empty string
- Most common building categories: Education, Office, Entertainment/public assembly, Lodging/residential and Public services.

**Cleaning Decision:** Replace empty building usage classifications with "Unknown" to retain all building records without introducing unsupported classifications.


### Secondary Building Usage Validation

- Total records: 1,636
- Errors: 0
- Null values: 0
- Empty strings: 21 (1.28%)
- Distinct values: 105
- Values occurring only once: 31
- Most common categories: Office, College Classroom, College Laboratory, K-12 School and Dormitory.
- Inconsistent capitalisation identified, including "Office" and "office".

**Cleaning Decision:** Replace empty strings with "Unknown", remove unnecessary whitespace and non-printable characters, and standardise inconsistent category names after reviewing their values. Retain all building records.


### Electricity Meter Availability

- Total buildings: 1,636
- Buildings marked as having electricity meters: 1,578 (96.45%)
- Buildings with unspecified electricity availability: 58 (3.55%)
- Errors: 0
- Null values: 0
- Distinct values: 2

The number of buildings marked as having electricity meters matches the number of building columns in the raw electricity dataset.

**Cleaning Decision:** Retain all building records. Validate electricity meter availability through building ID matching before determining the scope of electricity-specific analysis.


### Final Building Dimension Validation

The building metadata was transformed into a dimension table named `Dim_Building` using Power Query.

- Original columns: 32
- Retained columns: 9
- Total building records: 1,636
- Unique Building IDs: 1,636
- Duplicate Building IDs: 0
- Missing Building IDs: 0
- Primary usage categories after cleaning: 17
- Secondary usage categories after cleaning: 103
- Missing usage classifications replaced with "Unknown".
- Inconsistent category capitalisation corrected.
- Unspecified electricity availability labelled as "Not Specified".
- Missing geographical coordinates retained.

**Validation Result:** Building_ID satisfies the uniqueness and completeness requirements of a primary key and is suitable for establishing one-to-many relationships in the Power BI semantic model.
