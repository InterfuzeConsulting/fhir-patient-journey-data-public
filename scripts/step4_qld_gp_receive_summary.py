#!/usr/bin/env python3
"""
Step 4: Queensland GP Receives Patient Summary
Queensland GP receives and stores the patient summary from WA GP.

Patient Journey Stage: Interstate data sharing complete
- Queensland GP receives patient summary bundle from WA GP
- Complete medical history now available for consultation
- Ready for informed clinical decision making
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

class QLDGPReceiveSummaryPoster:
    """Posts received patient summary to Queensland GP Azure FHIR Service."""
    
    def __init__(self, 
                 fhir_url: str = None,
                 tenant_id: str = None,
                 client_id: str = None,
                 client_secret: str = None,
                 resource: str = None):
        """Initialize the Azure FHIR poster for Queensland GP receiving summary."""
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
        
        # Define resource for receiving patient summary
        self.resource_sequence = [
            ('Bundle', 'patient_summary_received.json')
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
    
    def post_receive_summary_resources(self) -> List[Dict[str, Any]]:
        """Post received summary resources to Queensland GP."""
        if not self.check_server_connectivity():
            raise ConnectionError("Cannot connect to Queensland GP Azure FHIR Service")
        
        responses = []
        
        logger.info("📥 STEP 4: Queensland GP Receives Patient Summary")
        logger.info("=" * 70)
        logger.info("🔄 Data Transfer: WA GP → Queensland GP")
        logger.info("📦 Content: Complete patient summary bundle from Perth Family Medical Centre")
        logger.info("🎯 Purpose: Enable informed interstate consultation")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(self.resource_sequence, 1):
            try:
                stage = "📥 Patient Summary Reception"
                desc = "Received patient summary bundle from WA GP"
                
                logger.info(f"Step 4.{i} [{stage}]: {desc}")
                logger.info(f"         Processing {filename}")
                
                resource = self.load_resource(filename)
                
                # Show bundle contents
                entry_count = len(resource.get('entry', []))
                logger.info(f"         📦 Bundle Analysis:")
                logger.info(f"            Total resources: {entry_count}")
                logger.info(f"            Source: Perth Family Medical Centre")
                logger.info(f"            Patient: Jeramy Ezra Banks")
                logger.info(f"         📋 Bundle Contents:")
                
                # Analyze bundle contents
                resource_counts = {}
                for entry in resource.get('entry', []):
                    res = entry.get('resource', {})
                    res_type = res.get('resourceType', 'Unknown')
                    resource_counts[res_type] = resource_counts.get(res_type, 0) + 1
                
                for res_type, count in sorted(resource_counts.items()):
                    logger.info(f"            {res_type}: {count}")
                
                response = self.post_resource(resource_type, resource)
                
                responses.append({
                    'step': f"4.{i}",
                    'stage': stage,
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id'),
                    'description': desc,
                    'bundle_resources': entry_count,
                    'resource_breakdown': resource_counts,
                    'response': response,
                    'status': 'success'
                })
                
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Failed to post {filename}: {e}")
                responses.append({
                    'step': f"4.{i}",
                    'stage': stage if 'stage' in locals() else 'Unknown',
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id', 'unknown'),
                    'error': str(e),
                    'status': 'failed'
                })
                continue
        
        logger.info("=" * 70)
        logger.info("✅ Queensland GP Patient Summary Reception Complete!")
        
        successful = sum(1 for r in responses if r['status'] == 'success')
        failed = sum(1 for r in responses if r['status'] == 'failed')
        
        logger.info(f"📊 Summary: {successful} successful, {failed} failed out of {len(responses)} resources")
        
        if failed == 0:
            logger.info("🎯 Patient Journey Status:")
            logger.info("  ✅ Complete patient summary received from WA GP")
            logger.info("  ✅ Medical history now available: Hypertension, Diabetes")
            logger.info("  ✅ Current medications known: Amlodipine 10mg daily")
            logger.info("  ✅ Recent vital signs: BP 165/95, Glucose 8.2 mmol/L")
            logger.info("  ✅ Full clinical context available for consultation")
            logger.info("  📋 Ready for informed interstate medical consultation")
            logger.info("")
            logger.info("🚀 Next Step: Run step5_qld_gp_consultation.py")
        
        return responses

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Step 4: Queensland GP receives patient summary from WA GP"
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
    
    poster = QLDGPReceiveSummaryPoster(
        fhir_url=args.fhir_url,
        tenant_id=args.tenant_id,
        client_id=args.client_id,
        client_secret=args.client_secret
    )
    
    if args.dry_run:
        logger.info("DRY RUN MODE - Step 4: Queensland GP Receive Summary")
        logger.info("=" * 58)
        
        for i, (resource_type, filename) in enumerate(poster.resource_sequence, 1):
            try:
                resource = poster.load_resource(filename)
                entry_count = len(resource.get('entry', []))
                logger.info(f"✓ Step 4.{i}: {filename} - {resource_type}/{resource.get('id', 'unknown')}")
                logger.info(f"    Bundle contains {entry_count} resources from WA GP")
                
            except Exception as e:
                logger.error(f"✗ Step 4.{i}: {filename} - ERROR: {e}")
        
        logger.info("=" * 58)
        logger.info("Dry run completed for Step 4")
        
    else:
        try:
            responses = poster.post_receive_summary_resources()
            
            output_file = Path(__file__).parent / 'step4_qld_gp_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(responses, f, indent=2, default=str)
            
            logger.info(f"Results saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            return 1
    
    return 0

if __name__ == "__main__":
    exit(main())