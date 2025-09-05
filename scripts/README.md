# FHIR Patient Journey Scripts

This directory contains Python scripts to post FHIR resources to Azure FHIR Services for the interstate GP visit patient journey scenario.

## Overview

The scripts implement the patient journey of **Jeramy Ezra Banks** (73 years old) traveling from Western Australia to Queensland and requiring medical care while interstate.

### Patient Journey Flow
1. **WA GP Visit** - Patient visits Perth Family Medical Centre for regular check-up
2. **Consent & Summary** - Patient consents to share summary with interstate GP
3. **Interstate Travel** - Patient travels to Queensland
4. **Queensland GP Visit** - Patient feels unwell, visits Brisbane Family Health Centre
5. **Summary Sharing** - WA GP patient summary retrieved and used for care decisions
6. **Treatment** - Queensland GP provides additional treatment (Irbesartan)
7. **Return Summary** - Queensland GP sends summary back to WA GP

## Scripts

### 1. `wa_gp_post_resources.py`
Posts resources for the **Perth Family Medical Centre** (WA GP) to Azure FHIR Service.

**Resources Posted:**
- Organization (Perth Family Medical Centre)
- Practitioner (Dr. Sarah Smith)
- Patient (Jeramy Banks)
- Encounters (appointment and visit)
- Observations (vital signs)
- Conditions (hypertension, diabetes)
- Medication and MedicationRequest (Amlodipine)
- Consent (for data sharing)
- Patient Summary Bundle (for sharing with Queensland GP)

### 2. `qld_gp_post_resources.py`
Posts resources for the **Brisbane Family Health Centre** (Queensland GP) to Azure FHIR Service.

**Resources Posted:**
- Organization (Brisbane Family Health Centre)
- Practitioner (Dr. Michael Chen)
- Patient (Jeramy Banks - Queensland record)
- Bundle (received patient summary from WA GP)
- Encounter (interstate consultation)
- Observations (Queensland GP vital signs)
- Conditions (confirmed hypertension)
- Medication and MedicationRequest (Irbesartan - additional treatment)
- Composition (return summary for WA GP)

## Setup

### 1. Install Dependencies
```bash
pip install -r ../requirements.txt
```

### 2. Configure Azure FHIR Services
1. Copy the configuration template:
   ```bash
   cp azure_config_template.env .env
   ```

2. Edit `.env` with your actual Azure configuration:
   - Azure FHIR Service URLs
   - Azure AD Tenant IDs
   - Application (client) IDs
   - Client secrets

### 3. Azure AD Application Setup
For each FHIR service, ensure your Azure AD application has:
- **API Permissions**: `https://azurehealthcareapis.com/user_impersonation`
- **Authentication**: Client credentials flow enabled
- **FHIR Service Access**: Application assigned to FHIR Data Contributor role

## Usage

### Dry Run (Validate Resources)
Test resource loading without posting to Azure:

```bash
# WA GP resources
python wa_gp_post_resources.py --dry-run

# Queensland GP resources  
python qld_gp_post_resources.py --dry-run
```

### Post to Azure FHIR Services

#### Option 1: Using Environment Variables
Set environment variables (from `.env` file) and run:

```bash
# Load environment variables first
source .env  # Linux/Mac
# OR set variables manually on Windows

# Post WA GP resources
python wa_gp_post_resources.py

# Post Queensland GP resources
python qld_gp_post_resources.py
```

#### Option 2: Using Command Line Arguments
```bash
# WA GP
python wa_gp_post_resources.py \
  --fhir-url https://wa-gp-fhir.azurehealthcareapis.com \
  --tenant-id your-tenant-id \
  --client-id your-client-id \
  --client-secret your-client-secret

# Queensland GP
python qld_gp_post_resources.py \
  --fhir-url https://qld-gp-fhir.azurehealthcareapis.com \
  --tenant-id your-tenant-id \
  --client-id your-client-id \
  --client-secret your-client-secret
```

## Resource Posting Sequence

### WA GP Sequence
1. **Foundational Resources**: Organization → Practitioner → Patient
2. **Encounters**: Appointment → Visit
3. **Clinical Data**: Observations → Conditions
4. **Medications**: Medication → MedicationRequest
5. **Data Sharing**: Consent → Patient Summary Bundle

### Queensland GP Sequence
1. **Setup**: Organization → Practitioner → Patient
2. **Data Receipt**: Patient Summary Bundle (from WA GP)
3. **Consultation**: Encounter
4. **Assessment**: Observations → Conditions
5. **Treatment**: Medication → MedicationRequest
6. **Communication**: Return Summary Composition

## Security Considerations

1. **Never commit secrets** - Add `.env` to `.gitignore`
2. **Use Azure Key Vault** in production
3. **Rotate secrets** regularly
4. **Minimum permissions** - Grant only necessary FHIR access
5. **Audit logging** - Monitor FHIR API access

## Troubleshooting

### Common Issues
1. **401 Unauthorized** - Check client credentials and token endpoint
2. **403 Forbidden** - Verify FHIR Data Contributor role assignment
3. **404 Not Found** - Confirm FHIR service URL is correct
4. **Resource validation errors** - Review FHIR resource structure

### Logs and Results
- Both scripts create detailed logs during execution
- Results are saved to JSON files:
  - `wa_gp_posting_results.json`
  - `qld_gp_posting_results.json`

## FHIR Compliance

All resources are FHIR R4 compliant and include:
- Valid resource references and relationships
- Appropriate SNOMED CT and LOINC codes
- Australian healthcare identifiers where applicable
- International Patient Summary (IPS) profiles for cross-border care