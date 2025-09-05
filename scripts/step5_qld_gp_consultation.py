#!/usr/bin/env python3
"""
Step 5: Queensland GP Consultation
Queensland GP conducts consultation, assessment, and provides treatment.

Patient Journey Stage: Interstate medical consultation
- Patient encounter with Queensland GP
- Clinical assessment using WA GP patient summary
- New observations and conditions documented
- Additional medication prescribed (Irbesartan)
- Return summary prepared for WA GP
"""

import json
import requests
from typing import Dict, Any, List, Optional
import time
import logging
from pathlib import Path
import os
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class QLDGPConsultationPoster:
    """Posts consultation resources to Queensland GP Azure FHIR Service."""
    
    def __init__(self, 
                 fhir_url: str = None,
                 tenant_id: str = None,
                 client_id: str = None,
                 client_secret: str = None,
                 resource: str = None):
        """Initialize the Azure FHIR poster for Queensland GP consultation."""
        # Load from environment variables if not provided
        self.fhir_url = fhir_url or os.getenv('QLD_GP_FHIR_URL', 'https://qld-gp-fhir.azurehealthcareapis.com')
        self.tenant_id = tenant_id or os.getenv('QLD_GP_TENANT_ID', 'your-tenant-id-here')
        self.client_id = client_id or os.getenv('QLD_GP_CLIENT_ID', 'your-client-id-here')
        self.client_secret = client_secret or os.getenv('QLD_GP_CLIENT_SECRET', 'your-client-secret-here')
        self.resource = resource or os.getenv('QLD_GP_FHIR_RESOURCE', self.fhir_url)
        
        self.fhir_url = self.fhir_url.rstrip('/')
        self.token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/token"
        
        self.session = requests.Session()
        self.access_token = None
        self.token_expires_at = None
        
        # Define resources for Queensland GP consultation
        self.resource_sequence = [
            # Clinical encounter
            ('Encounter', 'encounter_appointment.json'),
            
            # Clinical assessment
            ('Observation', 'observation_vitals_qld.json'),
            ('Condition', 'condition_hypertension_qld.json'),
            
            # Treatment
            ('Medication', 'medication_qld.json'),
            ('MedicationRequest', 'medication_request_qld.json'),
            
            # Return communication
            ('Composition', 'patient_summary_return.json')
        ]
    
    def load_resource(self, filename: str) -> Dict[str, Any]:
        """Load FHIR resource from JSON file."""
        resource_path = Path(__file__).parent.parent / 'fhir_resources' / 'qld_gp' / filename
        
        try:
            with open(resource_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Resource file not found: {resource_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in file {filename}: {e}")
            raise
    
    def get_access_token(self) -> str:
        """Get OAuth2.0 access token from Azure AD for Queensland GP."""
        if (self.access_token and self.token_expires_at and 
            datetime.now() < self.token_expires_at - timedelta(minutes=5)):
            return self.access_token
        
        logger.info("Obtaining new access token from Azure AD for Queensland GP...")
        
        token_data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'resource': self.resource
        }
        
        try:
            response = requests.post(self.token_url, data=token_data)
            response.raise_for_status()
            
            token_response = response.json()
            self.access_token = token_response['access_token']
            
            expires_in = int(token_response.get('expires_in', 3600))
            self.token_expires_at = datetime.now() + timedelta(seconds=expires_in)
            
            logger.info("Successfully obtained access token for Queensland GP")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to obtain access token for Queensland GP: {e}")
            if hasattr(e, 'response') and e.response:
                logger.error(f"Token response: {e.response.text}")
            raise
    
    def post_resource(self, resource_type: str, resource: Dict[str, Any]) -> Dict[str, Any]:
        """POST a FHIR resource to the Azure FHIR Service."""
        url = f"{self.fhir_url}/{resource_type}"
        
        access_token = self.get_access_token()
        
        headers = {
            'Content-Type': 'application/fhir+json',
            'Accept': 'application/fhir+json',
            'Authorization': f'Bearer {access_token}'
        }
        
        try:
            logger.info(f"Posting {resource_type}/{resource.get('id', 'unknown')} to Queensland GP Azure FHIR Service")
            
            response = self.session.post(url, json=resource, headers=headers)
            response.raise_for_status()
            
            logger.info(f"Successfully posted {resource_type}/{resource.get('id', 'unknown')}")
            return response.json() if response.content else {}
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error posting {resource_type}: {e}")
            logger.error(f"Response: {e.response.text if e.response else 'No response'}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error posting {resource_type}: {e}")
            raise
    
    def check_server_connectivity(self) -> bool:
        """Check if the Queensland GP Azure FHIR Service is accessible."""
        try:
            access_token = self.get_access_token()
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Accept': 'application/fhir+json'
            }
            
            response = self.session.get(f"{self.fhir_url}/metadata", headers=headers)
            response.raise_for_status()
            logger.info("Queensland GP Azure FHIR Service connectivity confirmed")
            return True
        except Exception as e:
            logger.error(f"Cannot connect to Queensland GP Azure FHIR Service: {e}")
            return False
    
    def post_consultation_resources(self) -> List[Dict[str, Any]]:
        """Post consultation resources for Queensland GP."""
        if not self.check_server_connectivity():
            raise ConnectionError("Cannot connect to Queensland GP Azure FHIR Service")
        
        responses = []
        
        logger.info("👨‍⚕️ STEP 5: Queensland GP Consultation")
        logger.info("=" * 70)
        logger.info("🏥 Provider: Dr. Michael Chen, Brisbane Family Health Centre")
        logger.info("👤 Patient: Jeramy Banks (feeling unwell during interstate travel)")
        logger.info("📋 Context: Full medical history available from WA GP")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(self.resource_sequence, 1):
            try:
                # Stage descriptions
                if 'encounter' in filename:
                    stage = "📅 Clinical Encounter"
                    desc = "Interstate consultation with Dr. Michael Chen"
                elif 'observation' in filename:
                    stage = "🔍 Clinical Assessment"
                    desc = "Blood pressure assessment (160/92 mmHg)"
                elif 'condition' in filename:
                    stage = "🩺 Clinical Diagnosis"
                    desc = "Confirmed hypertension based on QLD GP assessment"
                elif 'medication.json' in filename:
                    stage = "💊 Medication Definition"
                    desc = "Irbesartan 150mg tablet specification"
                elif 'medication_request' in filename:
                    stage = "📝 Treatment Prescription"
                    desc = "Additional Irbesartan prescribed for BP control"
                else:
                    stage = "📤 Return Communication"
                    desc = "Summary for WA GP with treatment details"
                
                logger.info(f"Step 5.{i} [{stage}]: {desc}")
                logger.info(f"         Processing {filename}")
                
                resource = self.load_resource(filename)
                
                # Special handling for different resource types
                if resource_type == 'Observation':
                    # Show vital signs
                    components = resource.get('component', [])
                    for comp in components:
                        code = comp.get('code', {}).get('coding', [{}])[0].get('display', 'Unknown')
                        value = comp.get('valueQuantity', {})
                        val = value.get('value', 'N/A')
                        unit = value.get('unit', '')
                        logger.info(f"           {code}: {val} {unit}")
                
                elif resource_type == 'MedicationRequest':
                    # Show medication details
                    med_ref = resource.get('medicationReference', {}).get('display', 'Unknown medication')
                    dosage = resource.get('dosageInstruction', [{}])[0].get('text', 'No dosage specified')
                    logger.info(f"           Medication: {med_ref}")
                    logger.info(f"           Dosage: {dosage}")
                
                elif resource_type == 'Composition':
                    # Show return summary details
                    title = resource.get('title', 'Unknown')
                    sections = len(resource.get('section', []))
                    logger.info(f"           Title: {title}")
                    logger.info(f"           Sections: {sections}")
                
                response = self.post_resource(resource_type, resource)
                
                responses.append({
                    'step': f"5.{i}",
                    'stage': stage,
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id'),
                    'description': desc,
                    'response': response,
                    'status': 'success'
                })
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Failed to post {filename}: {e}")
                responses.append({
                    'step': f"5.{i}",
                    'stage': stage if 'stage' in locals() else 'Unknown',
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id', 'unknown'),
                    'error': str(e),
                    'status': 'failed'
                })
                continue
        
        logger.info("=" * 70)
        logger.info("✅ Queensland GP Consultation Complete!")
        
        successful = sum(1 for r in responses if r['status'] == 'success')
        failed = sum(1 for r in responses if r['status'] == 'failed')
        
        logger.info(f"📊 Summary: {successful} successful, {failed} failed out of {len(responses)} resources")
        
        if failed == 0:
            logger.info("🎯 Patient Journey Status:")
            logger.info("  ✅ Interstate consultation completed successfully")
            logger.info("  ✅ Blood pressure assessed: 160/92 mmHg (still elevated)")
            logger.info("  ✅ Hypertension diagnosis confirmed by Queensland GP")
            logger.info("  ✅ Additional treatment prescribed: Irbesartan 150mg daily")
            logger.info("  ✅ Patient advised to continue existing Amlodipine")
            logger.info("  ✅ Comprehensive return summary prepared for WA GP")
            logger.info("  ✅ Treatment recommendations documented")
            logger.info("  📋 Ready to share consultation results with WA GP")
            logger.info("")
            logger.info("🚀 Next Step: Run step6_wa_gp_receive_return_summary.py")
        
        return responses

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Step 5: Queensland GP consultation and treatment"
    )
    parser.add_argument(
        '--fhir-url',
        help='Queensland GP Azure FHIR Service URL'
    )
    parser.add_argument(
        '--tenant-id',
        help='Azure AD Tenant ID for Queensland GP'
    )
    parser.add_argument(
        '--client-id',
        help='Azure AD Application (client) ID for Queensland GP'
    )
    parser.add_argument(
        '--client-secret',
        help='Azure AD Application client secret for Queensland GP'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Load and validate resources without posting to Azure'
    )
    
    args = parser.parse_args()
    
    poster = QLDGPConsultationPoster(
        fhir_url=args.fhir_url,
        tenant_id=args.tenant_id,
        client_id=args.client_id,
        client_secret=args.client_secret
    )
    
    if args.dry_run:
        logger.info("DRY RUN MODE - Step 5: Queensland GP Consultation")
        logger.info("=" * 54)
        
        for i, (resource_type, filename) in enumerate(poster.resource_sequence, 1):
            try:
                resource = poster.load_resource(filename)
                logger.info(f"✓ Step 5.{i}: {filename} - {resource_type}/{resource.get('id', 'unknown')}")
                
                # Show additional details in dry run
                if resource_type == 'MedicationRequest':
                    med_ref = resource.get('medicationReference', {}).get('display', 'Unknown')
                    logger.info(f"    Medication: {med_ref}")
                elif resource_type == 'Composition':
                    title = resource.get('title', 'Unknown')
                    logger.info(f"    Title: {title}")
                    
            except Exception as e:
                logger.error(f"✗ Step 5.{i}: {filename} - ERROR: {e}")
        
        logger.info("=" * 54)
        logger.info("Dry run completed for Step 5")
        
    else:
        try:
            responses = poster.post_consultation_resources()
            
            output_file = Path(__file__).parent / 'step5_qld_gp_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(responses, f, indent=2, default=str)
            
            logger.info(f"Results saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            return 1
    
    return 0

if __name__ == "__main__":
    exit(main())