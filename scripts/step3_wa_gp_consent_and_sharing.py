#!/usr/bin/env python3
"""
Step 3: WA GP Consent and Sharing
Patient provides consent and WA GP creates patient summary for sharing with Queensland GP.

Patient Journey Stage: Patient requests interstate data sharing
- Patient gives consent for data sharing with Queensland GP
- WA GP creates comprehensive patient summary bundle
- Data prepared for secure transmission to Queensland GP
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

class WAGPConsentAndSharingPoster:
    """Posts consent and sharing resources to WA GP Azure FHIR Service."""
    
    def __init__(self, 
                 fhir_url: str = None,
                 tenant_id: str = None,
                 client_id: str = None,
                 client_secret: str = None,
                 resource: str = None):
        """Initialize the Azure FHIR poster for WA GP consent and sharing."""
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
        
        # Define resources for consent and data sharing
        self.resource_sequence = [
            ('Consent', 'consent.json'),
            ('Bundle', 'patient_summary_bundle.json')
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
        
        logger.info("Obtaining new access token from Azure AD for WA GP...")
        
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
            
            logger.info("Successfully obtained access token for WA GP")
            return self.access_token
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to obtain access token for WA GP: {e}")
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
    
    def post_consent_and_sharing_resources(self) -> List[Dict[str, Any]]:
        """Post consent and sharing resources for WA GP."""
        if not self.check_server_connectivity():
            raise ConnectionError("Cannot connect to WA GP Azure FHIR Service")
        
        responses = []
        
        logger.info("🤝 STEP 3: WA GP Consent and Data Sharing")
        logger.info("=" * 70)
        logger.info("👤 Patient: Jeramy Banks provides consent for data sharing")
        logger.info("🏥 Provider: Perth Family Medical Centre")
        logger.info("🎯 Purpose: Share patient summary with Queensland GP")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(self.resource_sequence, 1):
            try:
                if resource_type == 'Consent':
                    stage = "📋 Patient Consent"
                    desc = "Jeramy consents to share summary with Queensland GP"
                else:
                    stage = "📦 Patient Summary Bundle"
                    desc = "Complete patient summary for interstate sharing"
                
                logger.info(f"Step 3.{i} [{stage}]: {desc}")
                logger.info(f"         Processing {filename}")
                
                resource = self.load_resource(filename)
                
                # Special handling for Bundle - show contents
                if resource_type == 'Bundle':
                    entry_count = len(resource.get('entry', []))
                    logger.info(f"         Bundle contains {entry_count} resources:")
                    for j, entry in enumerate(resource.get('entry', [])[:5]):  # Show first 5
                        res = entry.get('resource', {})
                        res_type = res.get('resourceType', 'Unknown')
                        res_id = res.get('id', 'unknown')
                        logger.info(f"           {j+1}. {res_type}/{res_id}")
                    if entry_count > 5:
                        logger.info(f"           ... and {entry_count - 5} more resources")
                
                response = self.post_resource(resource_type, resource)
                
                responses.append({
                    'step': f"3.{i}",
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
                    'step': f"3.{i}",
                    'stage': stage if 'stage' in locals() else 'Unknown',
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id', 'unknown'),
                    'error': str(e),
                    'status': 'failed'
                })
                continue
        
        logger.info("=" * 70)
        logger.info("✅ WA GP Consent and Sharing Complete!")
        
        successful = sum(1 for r in responses if r['status'] == 'success')
        failed = sum(1 for r in responses if r['status'] == 'failed')
        
        logger.info(f"📊 Summary: {successful} successful, {failed} failed out of {len(responses)} resources")
        
        if failed == 0:
            logger.info("🎯 Patient Journey Status:")
            logger.info("  ✅ Patient consent formally recorded")
            logger.info("  ✅ Data sharing authorized for Queensland GP")
            logger.info("  ✅ Complete patient summary bundle created")
            logger.info("  ✅ Bundle includes: Patient, Conditions, Medications, Observations")
            logger.info("  ✅ Secure data transmission ready")
            logger.info("  📋 Ready for Queensland GP to receive summary")
            logger.info("")
            logger.info("🚀 Next Step: Run step4_qld_gp_receive_summary.py")
        
        return responses

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Step 3: Post WA GP consent and sharing resources to Azure FHIR Service"
    )
    parser.add_argument(
        '--fhir-url',
        help='WA GP Azure FHIR Service URL'
    )
    parser.add_argument(
        '--tenant-id',
        help='Azure AD Tenant ID for WA GP'
    )
    parser.add_argument(
        '--client-id',
        help='Azure AD Application (client) ID for WA GP'
    )
    parser.add_argument(
        '--client-secret',
        help='Azure AD Application client secret for WA GP'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Load and validate resources without posting to Azure'
    )
    
    args = parser.parse_args()
    
    poster = WAGPConsentAndSharingPoster(
        fhir_url=args.fhir_url,
        tenant_id=args.tenant_id,
        client_id=args.client_id,
        client_secret=args.client_secret
    )
    
    if args.dry_run:
        logger.info("DRY RUN MODE - Step 3: WA GP Consent and Sharing")
        logger.info("=" * 55)
        
        for i, (resource_type, filename) in enumerate(poster.resource_sequence, 1):
            try:
                resource = poster.load_resource(filename)
                logger.info(f"✓ Step 3.{i}: {filename} - {resource_type}/{resource.get('id', 'unknown')}")
                
                # Show bundle contents in dry run
                if resource_type == 'Bundle':
                    entry_count = len(resource.get('entry', []))
                    logger.info(f"    Bundle contains {entry_count} resources")
                    
            except Exception as e:
                logger.error(f"✗ Step 3.{i}: {filename} - ERROR: {e}")
        
        logger.info("=" * 55)
        logger.info("Dry run completed for Step 3")
        
    else:
        try:
            responses = poster.post_consent_and_sharing_resources()
            
            output_file = Path(__file__).parent / 'step3_wa_gp_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(responses, f, indent=2, default=str)
            
            logger.info(f"Results saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            return 1
    
    return 0

if __name__ == "__main__":
    exit(main())