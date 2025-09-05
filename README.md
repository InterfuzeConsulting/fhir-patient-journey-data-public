# fhir-patient-journey-data

This repository contains FHIR R4 resources, data generation scripts, and Python code to implement an **Interstate GP Visit Patient Journey** scenario, with data pushed to Azure FHIR Services.

## Patient Journey Scenario

**Jeramy Ezra Banks** (73 years old) travels interstate from Western Australia to Queensland for a holiday. During his trip, he feels unwell and needs to visit a local GP. This scenario demonstrates healthcare interoperability using FHIR standards.

The patient journey is drawn from the work of the SPARKED team and is just one of many journeys you can find here - https://sparked.csiro.au/index.php/products-resources/au-ps-consumer-journeys/

### Journey Workflow
1. **Health Record Management** - Jeramy uses a smartphone app to manage his healthcare records
2. **Interstate Travel** - Jeramy travels from WA to Queensland, ensuring his patient summary is updated
3. **GP Visit** - Feeling unwell, Jeramy books an appointment with a Queensland GP
4. **Consent & Data Sharing** - Jeramy provides consent for the Queensland GP to access his WA GP records
5. **Patient Summary Retrieval** - Queensland GP retrieves up-to-date patient summary from WA GP
6. **Clinical Assessment** - Queensland GP uses the summary to support care decisions
7. **Treatment & Documentation** - Queensland GP provides treatment and updates patient summary
8. **Return Communication** - Queensland GP sends summary back to WA GP

## Repository Structure

```
fhir_resources/
├── wa_gp/                 # Perth Family Medical Centre (WA GP) resources
│   ├── patient.json       # Jeramy Banks patient record
│   ├── practitioner.json  # Dr. Sarah Smith
│   ├── organization.json  # Perth Family Medical Centre
│   ├── encounter_*.json   # Appointment and visit encounters
│   ├── observation_*.json # Vital signs (BP, glucose)
│   ├── condition_*.json   # Hypertension and diabetes
│   ├── medication*.json   # Amlodipine prescription
│   ├── consent.json       # Patient consent for data sharing
│   └── patient_summary_bundle.json # Complete snapshot for sharing
│
├── qld_gp/                # Brisbane Family Health Centre (QLD GP) resources
│   ├── patient.json       # Jeramy Banks interstate record
│   ├── practitioner.json  # Dr. Michael Chen
│   ├── organization.json  # Brisbane Family Health Centre
│   ├── patient_summary_received.json # Bundle received from WA GP
│   ├── encounter_*.json   # Interstate consultation
│   ├── observation_*.json # Queensland GP vital signs
│   ├── condition_*.json   # Confirmed conditions
│   ├── medication*.json   # Additional treatment (Irbesartan)
│   └── patient_summary_return.json # Summary to send back to WA GP
│
scripts/
├── step1_wa_gp_initial_visit.py           # Step 1: Pre-travel health check
├── step2_qld_gp_setup.py                  # Step 2: Interstate practice setup
├── step3_wa_gp_consent_and_sharing.py     # Step 3: Patient consent & data sharing
├── step4_qld_gp_receive_summary.py        # Step 4: Receive patient summary
├── step5_qld_gp_consultation.py           # Step 5: Interstate consultation
├── step6_wa_gp_receive_return_summary.py  # Step 6: Receive return summary
├── azure_config_template.env              # Azure configuration template
├── legacy/                                # Legacy bulk posting scripts
│   ├── wa_gp_post_resources.py            # Bulk WA GP resource posting
│   └── qld_gp_post_resources.py           # Bulk QLD GP resource posting
└── README.md                              # Detailed setup instructions

CLAUDE.md              # Claude Code guidance and project context
requirements.txt       # Python dependencies
```

## Patient Journey Demonstration

### 6-Step Sequential Workflow

Execute the patient journey in **6 stages** to demonstrate real-time healthcare interoperability:

#### **Step 1: WA GP Initial Visit** 🏥
```bash
python scripts/step1_wa_gp_initial_visit.py --dry-run
python scripts/step1_wa_gp_initial_visit.py
```
*Jeramy visits Perth Family Medical Centre for pre-travel health check*

#### **Step 2: Queensland GP Setup** ✈️
```bash
python scripts/step2_qld_gp_setup.py --dry-run  
python scripts/step2_qld_gp_setup.py
```
*Brisbane Family Health Centre setup and patient registration*

#### **Step 3: Patient Consent & Data Sharing** 🤝
```bash
python scripts/step3_wa_gp_consent_and_sharing.py --dry-run
python scripts/step3_wa_gp_consent_and_sharing.py
```
*Patient authorizes sharing complete medical summary with Queensland GP*

#### **Step 4: Queensland GP Receives Summary** 📥
```bash
python scripts/step4_qld_gp_receive_summary.py --dry-run
python scripts/step4_qld_gp_receive_summary.py
```
*Queensland GP receives complete patient history from WA GP*

#### **Step 5: Interstate Consultation** 👨‍⚕️
```bash
python scripts/step5_qld_gp_consultation.py --dry-run
python scripts/step5_qld_gp_consultation.py
```
*Dr. Chen conducts consultation and prescribes additional medication*

#### **Step 6: WA GP Receives Return Summary** 📤
```bash
python scripts/step6_wa_gp_receive_return_summary.py --dry-run
python scripts/step6_wa_gp_receive_return_summary.py
```
*WA GP receives consultation summary and treatment recommendations*

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Azure FHIR Services
```bash
# Copy configuration template
cp scripts/azure_config_template.env scripts/.env

# Edit with your Azure FHIR Service details:
# - WA_GP_FHIR_URL, WA_GP_TENANT_ID, WA_GP_CLIENT_ID, WA_GP_CLIENT_SECRET
# - QLD_GP_FHIR_URL, QLD_GP_TENANT_ID, QLD_GP_CLIENT_ID, QLD_GP_CLIENT_SECRET
```

### 3. Validate All Steps (Dry Run)
```bash
python scripts/step1_wa_gp_initial_visit.py --dry-run
python scripts/step2_qld_gp_setup.py --dry-run  
python scripts/step3_wa_gp_consent_and_sharing.py --dry-run
python scripts/step4_qld_gp_receive_summary.py --dry-run
python scripts/step5_qld_gp_consultation.py --dry-run
python scripts/step6_wa_gp_receive_return_summary.py --dry-run
```

### 4. Execute Complete Patient Journey
```bash
# Run sequentially for full demonstration
python scripts/step1_wa_gp_initial_visit.py
python scripts/step2_qld_gp_setup.py
python scripts/step3_wa_gp_consent_and_sharing.py  
python scripts/step4_qld_gp_receive_summary.py
python scripts/step5_qld_gp_consultation.py
python scripts/step6_wa_gp_receive_return_summary.py
```

## FHIR Resources Overview

### Step-by-Step Resource Breakdown

#### **Steps 1-3: WA GP Resources**
- **Step 1**: Patient, Practitioner, Organization, Encounters, Observations, Conditions, Medications (11 resources)
- **Step 3**: Consent, Patient Summary Bundle (2 resources)
- **Step 6**: Received Return Summary from Queensland GP (1 resource)

#### **Steps 2, 4-5: Queensland GP Resources**  
- **Step 2**: Patient, Practitioner, Organization (3 resources)
- **Step 4**: Received Patient Summary Bundle from WA GP (1 resource)
- **Step 5**: Encounter, Observations, Conditions, Medications, Return Summary (5 resources)

### Key Clinical Data Flow
- **Initial Assessment**: BP 165/95 mmHg, Glucose 8.2 mmol/L, Amlodipine 10mg
- **Interstate Assessment**: BP 160/92 mmHg (slight improvement)
- **Additional Treatment**: Irbesartan 150mg added to existing Amlodipine
- **Continuity**: Complete treatment history maintained across jurisdictions

## Azure FHIR Service Setup

### Required Azure Resources
1. **Azure Health Data Services workspace**
2. **FHIR Services** (one for each GP practice)
3. **Azure AD App Registrations** with client credentials
4. **RBAC assignments** (FHIR Data Contributor role)

### Authentication Flow
- **OAuth2.0 client credentials** flow
- **Azure Active Directory** integration
- **Bearer token** authentication for all FHIR API calls
- **Automatic token refresh** with expiry handling

## FHIR Compliance & Standards

- **FHIR R4** compliant resources
- **International Patient Summary (IPS)** profiles for cross-border care
- **Australian healthcare identifiers**: Medicare numbers, AHPRA registrations, HPIO codes
- **Terminology bindings**: SNOMED CT, LOINC, Australian coding systems
- **Resource relationships**: Proper referencing between related resources
- **Bundle transactions**: Complete patient summary snapshots

## Security & Privacy

- **Patient consent** workflow implemented
- **OAuth2.0** authentication with Azure AD
- **Client credentials** securely managed via environment variables
- **RBAC** access control for FHIR resources
- **Audit logging** capabilities
- **Data sharing agreements** modeled in FHIR consent resources

## Healthcare Interoperability Demonstration

This 6-step implementation demonstrates:

### **Real-World Clinical Scenarios**
- **Interstate patient travel** and emergency care needs
- **Cross-jurisdiction** healthcare data sharing (WA ↔ Queensland)
- **Patient consent workflows** for data sharing authorization
- **Clinical decision support** using shared patient summaries

### **Technical Standards**
- **FHIR R4 compliance** with Australian healthcare profiles
- **OAuth2.0 security** with Azure Active Directory
- **International Patient Summary (IPS)** for cross-border care
- **Bundle-based data exchange** for complete clinical snapshots

### **Healthcare Workflows**
- **Patient-centered** care coordination across providers
- **Continuity of care** maintained during interstate travel
- **Clinical handoffs** between healthcare jurisdictions
- **Medication reconciliation** across different healthcare systems

### **Demonstration Benefits**
- **Granular control** - Execute each workflow stage independently
- **Real-time visualization** - Show data flowing between systems
- **Audience engagement** - Interactive step-by-step demonstration
- **Educational value** - Illustrate healthcare interoperability concepts

## Development Notes

See `CLAUDE.md` for detailed development guidance and project architecture notes for future Claude Code sessions.
