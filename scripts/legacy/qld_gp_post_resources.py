#!/usr/bin/env python3
"""
FHIR Resource Posting Script for Queensland GP Azure FHIR Service
Posts resources for Jeramy Banks' interstate consultation at Brisbane Family Health Centre
in the logical sequence of the patient journey.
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

class QLDGPFHIRPoster:
    """Handles posting FHIR resources to Azure FHIR Service for Queensland GP."""
    
    def __init__(self, 
                 fhir_url: str = None,
                 tenant_id: str = None,
                 client_id: str = None,
                 client_secret: str = None,
                 resource: str = None):
        """
        Initialize the Azure FHIR poster for Queensland GP.
        
        Args:
            fhir_url: Azure FHIR Service URL (e.g., https://qld-gp-fhir.azurehealthcareapis.com)
            tenant_id: Azure AD Tenant ID
            client_id: Azure AD Application (client) ID
            client_secret: Azure AD Application client secret
            resource: FHIR Service resource URL for OAuth2 scope
        """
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
        
        # Define the posting sequence based on interstate patient journey
        self.resource_sequence = [
            # 1. Queensland GP foundational resources
            ('Organization', 'organization.json'),
            ('Practitioner', 'practitioner.json'),
            ('Patient', 'patient.json'),
            
            # 2. Receive and store Patient Summary from WA GP
            ('Bundle', 'patient_summary_received.json'),
            
            # 3. Queensland GP encounter
            ('Encounter', 'encounter_appointment.json'),
            
            # 4. Queensland GP clinical assessment
            ('Observation', 'observation_vitals_qld.json'),
            ('Condition', 'condition_hypertension_qld.json'),
            
            # 5. Queensland GP medication management
            ('Medication', 'medication_qld.json'),
            ('MedicationRequest', 'medication_request_qld.json'),
            
            # 6. Return summary for WA GP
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
        # Check if we have a valid token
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
            
            # Calculate expiration time (subtract 5 minutes for safety)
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
        """
        POST a FHIR resource to the Azure FHIR Service.
        
        Args:
            resource_type: FHIR resource type (e.g., 'Patient')
            resource: FHIR resource as dictionary
            
        Returns:
            Server response as dictionary
        """
        url = f"{self.fhir_url}/{resource_type}"
        
        # Get fresh access token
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
            
            logger.info(f"Successfully posted {resource_type}/{resource.get('id', 'unknown')} to Queensland Azure FHIR")
            return response.json() if response.content else {}
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error posting {resource_type} to Queensland GP Azure FHIR: {e}")
            logger.error(f"Response: {e.response.text if e.response else 'No response'}")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error posting {resource_type} to Queensland GP Azure FHIR: {e}")
            raise
    
    def check_server_connectivity(self) -> bool:
        """Check if the Queensland GP Azure FHIR Service is accessible."""
        try:
            # Get access token first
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
            logger.error(f"Cannot connect to Queensland GP Azure FHIR Service at {self.fhir_url}: {e}")
            return False
    
    def post_all_resources(self) -> List[Dict[str, Any]]:
        """
        Post all resources in the correct sequence for interstate consultation.
        
        Returns:
            List of server responses
        """
        if not self.check_server_connectivity():
            raise ConnectionError("Cannot connect to Queensland GP Azure FHIR Service")
        
        responses = []
        
        logger.info("Starting Queensland GP interstate consultation resource posting sequence...")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(self.resource_sequence, 1):
            try:
                # Special handling for different stages
                if i <= 3:
                    stage = "🏥 Queensland GP Setup"
                elif filename == 'patient_summary_received.json':
                    stage = "📥 Receiving WA GP Patient Summary"
                elif filename == 'encounter_appointment.json':
                    stage = "👨‍⚕️ Interstate Consultation"
                elif 'qld' in filename and any(x in filename for x in ['observation', 'condition']):
                    stage = "🔍 Queensland GP Assessment"
                elif 'qld' in filename and any(x in filename for x in ['medication']):
                    stage = "💊 Queensland GP Treatment"
                elif filename == 'patient_summary_return.json':
                    stage = "📤 Return Summary to WA GP"
                else:
                    stage = "📋 Clinical Documentation"
                
                logger.info(f"Step {i}/{len(self.resource_sequence)} [{stage}]: Processing {filename}")
                
                # Load resource from file
                resource = self.load_resource(filename)
                
                # Post to Azure FHIR Service
                response = self.post_resource(resource_type, resource)
                responses.append({
                    'step': i,
                    'stage': stage,
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id'),
                    'response': response,
                    'status': 'success'
                })
                
                # Brief pause between requests to avoid overwhelming server
                time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Failed to post {filename}: {e}")
                responses.append({
                    'step': i,
                    'stage': stage if 'stage' in locals() else 'Unknown',
                    'resource_type': resource_type,
                    'filename': filename,
                    'resource_id': resource.get('id', 'unknown'),
                    'error': str(e),
                    'status': 'failed'
                })
                
                # Continue with remaining resources
                continue
        
        logger.info("=" * 70)
        logger.info("Queensland GP interstate consultation sequence completed!")
        
        # Summary
        successful = sum(1 for r in responses if r['status'] == 'success')
        failed = sum(1 for r in responses if r['status'] == 'failed')
        
        logger.info(f"Summary: {successful} successful, {failed} failed out of {len(responses)} resources")
        
        if failed > 0:
            logger.warning("Failed resources:")
            for r in responses:
                if r['status'] == 'failed':
                    logger.warning(f"  - {r['filename']}: {r['error']}")
        else:
            logger.info("🎉 All resources posted successfully to Queensland GP Azure FHIR Service!")
            logger.info("Interstate patient journey workflow complete:")
            logger.info("  ✓ Queensland GP setup")
            logger.info("  ✓ Patient summary received from WA GP")
            logger.info("  ✓ Interstate consultation completed")
            logger.info("  ✓ Additional treatment provided (Irbesartan)")
            logger.info("  ✓ Return summary prepared for WA GP")
        
        return responses

def main():
    """Main execution function."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Post Queensland GP FHIR resources for Jeramy Banks interstate consultation to Azure FHIR Service"
    )
    parser.add_argument(
        '--fhir-url',
        help='Queensland GP Azure FHIR Service URL (e.g., https://qld-gp-fhir.azurehealthcareapis.com)'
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
        help='Load and validate resources without posting to Azure FHIR Service'
    )
    
    args = parser.parse_args()
    
    poster = QLDGPFHIRPoster(
        fhir_url=args.fhir_url,
        tenant_id=args.tenant_id,
        client_id=args.client_id,
        client_secret=args.client_secret
    )
    
    if args.dry_run:
        logger.info("DRY RUN MODE - Loading and validating Queensland GP resources only")
        logger.info("=" * 70)
        
        for i, (resource_type, filename) in enumerate(poster.resource_sequence, 1):
            try:
                resource = poster.load_resource(filename)
                logger.info(f"✓ Step {i}: {filename} - {resource_type}/{resource.get('id', 'unknown')}")
            except Exception as e:
                logger.error(f"✗ Step {i}: {filename} - ERROR: {e}")
        
        logger.info("=" * 70)
        logger.info("Dry run completed. Use Azure FHIR Service parameters or environment variables for actual posting.")
        
    else:
        try:
            responses = poster.post_all_resources()
            
            # Save responses for reference
            output_file = Path(__file__).parent / 'qld_gp_posting_results.json'
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(responses, f, indent=2, default=str)
            
            logger.info(f"Posting results saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            return 1
    
    return 0

if __name__ == "__main__":
    exit(main())