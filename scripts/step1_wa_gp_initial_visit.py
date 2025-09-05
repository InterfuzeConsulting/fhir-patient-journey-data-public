#!/usr/bin/env python3
"""
Step 1: WA GP Initial Visit
Posts FHIR resources for Jeramy's pre-travel visit to Perth Family Medical Centre.

Patient Journey Stage: Before interstate travel
- Regular health check and medication review
- Blood pressure and glucose monitoring
- Medication prescriptions updated
- Patient preparing for interstate travel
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

class WAGPInitialVisitPoster:
    """Posts initial visit resources to WA GP Azure FHIR Service."""
    
    def __init__(self, 
                 fhir_url: str = None,
                 tenant_id: str = None,
                 client_id: str = None,
                 client_secret: str = None,
                 resource: str = None):
        """Initialize the Azure FHIR poster for WA GP initial visit."""
        # Load from environment variables if not provided
        self.fhir_url = fhir_url or os.getenv('WA_GP_FHIR_URL', 'https://wa-gp-fhir.azurehealthcareapis.com')
        self.tenant_id = tenant_id or os.getenv('WA_GP_TENANT_ID', 'your-tenant-id-here')
        self.client_id = client_id or os.getenv('WA_GP_CLIENT_ID', 'your-client-id-here')
        self.client_secret = client_secret or os.getenv('WA_GP_CLIENT_SECRET', 'your-client-secret-here')
        self.resource = resource or os.getenv('WA_GP_FHIR_RESOURCE', self.fhir_url)
        
        self.fhir_url = self.fhir_url.rstrip('/')
        self.token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/token"
        
        self.session = requests.Session()
        self.access_token = None
        self.token_expires_at = None
        
        # Define resources for initial WA GP visit (before travel)
        self.resource_sequence = [
            # Foundational resources
            ('Organization', 'organization.json'),
            ('Practitioner', 'practitioner.json'),
            ('Patient', 'patient.json'),
            
            # Clinical encounter
            ('Encounter', 'encounter_appointment.json'),
            ('Encounter', 'encounter_visit.json'),
            
            # Clinical observations and assessments
            ('Observation', 'observation_vitals.json'),
            ('Condition', 'condition_hypertension.json'),
            ('Condition', 'condition_diabetes.json'),
            
            # Medication management
            ('Medication', 'medication.json'),
            ('MedicationRequest', 'medication_request.json')
        ]
    
    def load_resource(self, filename: str) -> Dict[str, Any]:
        """Load FHIR resource from JSON file."""
        resource_path = Path(__file__).parent.parent / 'fhir_resources' / 'wa_gp' / filename
        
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
        """Get OAuth2.0 access token from Azure AD."""
        if (self.access_token and self.token_expires_at and 
            datetime.now() < self.token_expires_at - timedelta(minutes=5)):
            return self.access_token
        
        logger.info("Obtaining new access token from Azure AD...")
        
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
            
            logger.info("Successfully obtained access token")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to obtain access token: {e}")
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
            logger.info(f"Posting {resource_type}/{resource.get('id', 'unknown')} to WA GP Azure FHIR Service")
            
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
        """Check if the Azure FHIR Service is accessible."""
        try:
            access_token = self.get_access_token()
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Accept': 'application/fhir+json'
            }
            
            response = self.session.get(f"{self.fhir_url}/metadata", headers=headers)
            response.raise_for_status()
            logger.info("WA GP Azure FHIR Service connectivity confirmed")
            return True
        except Exception as e:
            logger.error(f"Cannot connect to WA GP Azure FHIR Service: {e}")
            return False
    
    def post_initial_visit_resources(self) -> List[Dict[str, Any]]:
        """Post initial visit resources for WA GP."""
        if not self.check_server_connectivity():
            raise ConnectionError("Cannot connect to WA GP Azure FHIR Service")
        
        responses = []
        
        logger.info("🏥 STEP 1: WA GP Initial Visit - Before Interstate Travel")
        logger.info("=" * 70)
        logger.info("📋 Patient: Jeramy Ezra Banks visits Perth Family Medical Centre")
        logger.info("🩺 Purpose: Regular health check and pre-travel medication review")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(self.resource_sequence, 1):
            try:
                # Stage descriptions
                if i <= 3:
                    stage = "🏥 Healthcare Provider Setup"
                elif 'encounter' in filename:
                    stage = "📅 Clinical Appointments"
                elif 'observation' in filename or 'condition' in filename:
                    stage = "🔍 Clinical Assessment"
                else:
                    stage = "💊 Medication Management"
                
                logger.info(f"Step 1.{i} [{stage}]: Processing {filename}")
                
                resource = self.load_resource(filename)
                response = self.post_resource(resource_type, resource)
                
                responses.append({
                    'step': f"1.{i}",
                    'stage': stage,
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id'),
                    'response': response,
                    'status': 'success'
                })
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Failed to post {filename}: {e}")
                responses.append({
                    'step': f"1.{i}",
                    'stage': stage if 'stage' in locals() else 'Unknown',
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id', 'unknown'),
                    'error': str(e),
                    'status': 'failed'
                })
                continue
        
        logger.info("=" * 70)
        logger.info("✅ WA GP Initial Visit Complete!")
        
        successful = sum(1 for r in responses if r['status'] == 'success')
        failed = sum(1 for r in responses if r['status'] == 'failed')
        
        logger.info(f"📊 Summary: {successful} successful, {failed} failed out of {len(responses)} resources")
        
        if failed == 0:
            logger.info("🎯 Patient Journey Status:")
            logger.info("  ✅ Initial health assessment completed")
            logger.info("  ✅ Blood pressure elevated (165/95 mmHg)")
            logger.info("  ✅ Blood glucose elevated (8.2 mmol/L)")
            logger.info("  ✅ Medications updated (Amlodipine 10mg)")
            logger.info("  📋 Ready for interstate travel")
            logger.info("")
            logger.info("🚀 Next Step: Run step2_qld_gp_setup.py")
        
        return responses

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Step 1: Post WA GP initial visit resources to Azure FHIR Service"
    )
    parser.add_argument(
        '--fhir-url',
        help='WA GP Azure FHIR Service URL'
    )
    parser.add_argument(
        '--tenant-id',
        help='Azure AD Tenant ID'
    )
    parser.add_argument(
        '--client-id',
        help='Azure AD Application (client) ID'
    )
    parser.add_argument(
        '--client-secret',
        help='Azure AD Application client secret'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Load and validate resources without posting to Azure'
    )
    
    args = parser.parse_args()
    
    poster = WAGPInitialVisitPoster(
        fhir_url=args.fhir_url,
        tenant_id=args.tenant_id,
        client_id=args.client_id,
        client_secret=args.client_secret
    )
    
    if args.dry_run:
        logger.info("DRY RUN MODE - Step 1: WA GP Initial Visit")
        logger.info("=" * 50)
        
        for i, (resource_type, filename) in enumerate(poster.resource_sequence, 1):
            try:
                resource = poster.load_resource(filename)
                logger.info(f"✓ Step 1.{i}: {filename} - {resource_type}/{resource.get('id', 'unknown')}")
            except Exception as e:
                logger.error(f"✗ Step 1.{i}: {filename} - ERROR: {e}")
        
        logger.info("=" * 50)
        logger.info("Dry run completed for Step 1")
        
    else:
        try:
            responses = poster.post_initial_visit_resources()
            
            output_file = Path(__file__).parent / 'step1_wa_gp_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(responses, f, indent=2, default=str)
            
            logger.info(f"Results saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            return 1
    
    return 0

if __name__ == "__main__":
    exit(main())