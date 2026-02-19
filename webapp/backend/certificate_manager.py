"""
SSL/TLS Certificate Management System
Handles certificate operations including Let's Encrypt integration, self-signed generation, and monitoring.
"""
import os
import subprocess
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple, List
import logging
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtensionOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import OpenSSL

logger = logging.getLogger(__name__)


class CertificateInfo:
    """Certificate information data class"""
    
    def __init__(self, cert_path: str):
        self.cert_path = cert_path
        self.exists = os.path.exists(cert_path)
        
        if self.exists:
            self._load_certificate()
        else:
            self._set_defaults()
    
    def _load_certificate(self):
        """Load and parse certificate"""
        try:
            with open(self.cert_path, 'rb') as f:
                cert_data = f.read()
            
            # Try PEM format first
            try:
                cert = x509.load_pem_x509_certificate(cert_data, default_backend())
            except:
                # Try DER format
                cert = x509.load_der_x509_certificate(cert_data, default_backend())
            
            # Extract certificate information
            self.subject = self._get_name_attributes(cert.subject)
            self.issuer = self._get_name_attributes(cert.issuer)
            self.serial_number = str(cert.serial_number)
            self.version = cert.version.name
            
            # Dates
            self.not_before = cert.not_valid_before_utc
            self.not_after = cert.not_valid_after_utc
            self.is_expired = datetime.now() > cert.not_valid_after_utc.replace(tzinfo=None)
            self.days_until_expiry = (cert.not_valid_after_utc.replace(tzinfo=None) - datetime.now()).days
            
            # Common Name
            self.common_name = self.subject.get('CN', 'Unknown')
            
            # Check if self-signed
            self.is_self_signed = self.subject == self.issuer
            
            # Get SANs (Subject Alternative Names)
            self.san_domains = self._get_san_domains(cert)
            
            # Signature algorithm
            self.signature_algorithm = cert.signature_algorithm_oid._name
            
            # Public key info
            public_key = cert.public_key()
            if hasattr(public_key, 'key_size'):
                self.key_size = public_key.key_size
            else:
                self.key_size = None
            
            self.is_valid = not self.is_expired
            
        except Exception as e:
            logger.error(f"Error loading certificate: {e}")
            self._set_defaults()
            self.error = str(e)
    
    def _get_name_attributes(self, name) -> Dict[str, str]:
        """Extract name attributes"""
        attrs = {}
        for attr in name:
            attrs[attr.oid._name] = attr.value
        return attrs
    
    def _get_san_domains(self, cert) -> List[str]:
        """Extract Subject Alternative Names"""
        try:
            san_ext = cert.extensions.get_extension_for_oid(ExtensionOID.SUBJECT_ALTERNATIVE_NAME)
            return [dns.value for dns in san_ext.value]
        except:
            return []
    
    def _set_defaults(self):
        """Set default values for missing certificate"""
        self.subject = {}
        self.issuer = {}
        self.serial_number = None
        self.version = None
        self.not_before = None
        self.not_after = None
        self.is_expired = True
        self.days_until_expiry = 0
        self.common_name = None
        self.is_self_signed = False
        self.san_domains = []
        self.signature_algorithm = None
        self.key_size = None
        self.is_valid = False
        self.error = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for API response"""
        return {
            'exists': self.exists,
            'cert_path': self.cert_path,
            'common_name': self.common_name,
            'subject': self.subject,
            'issuer': self.issuer,
            'serial_number': self.serial_number,
            'not_before': self.not_before.isoformat() if self.not_before else None,
            'not_after': self.not_after.isoformat() if self.not_after else None,
            'is_expired': self.is_expired,
            'days_until_expiry': self.days_until_expiry,
            'is_self_signed': self.is_self_signed,
            'san_domains': self.san_domains,
            'signature_algorithm': self.signature_algorithm,
            'key_size': self.key_size,
            'is_valid': self.is_valid,
            'error': getattr(self, 'error', None)
        }


class CertificateManager:
    """
    Manage SSL/TLS certificates including Let's Encrypt integration.
    """
    
    def __init__(self, cert_dir: str = None):
        """
        Initialize certificate manager.
        
        Args:
            cert_dir: Directory to store certificates (default: webapp/backend/certs)
        """
        if cert_dir is None:
            cert_dir = Path(__file__).parent / "certs"
        
        self.cert_dir = Path(cert_dir)
        self.cert_dir.mkdir(parents=True, exist_ok=True)
        
        # Default paths
        self.default_cert_path = self.cert_dir / "cert.pem"
        self.default_key_path = self.cert_dir / "key.pem"
        
        logger.info(f"Certificate manager initialized: {self.cert_dir}")
    
    def get_current_certificate_info(self) -> Dict:
        """
        Get information about currently configured certificate.
        
        Returns:
            Dictionary with certificate information
        """
        # Check environment variables
        cert_path = os.getenv('SSL_CERTFILE')
        key_path = os.getenv('SSL_KEYFILE')
        
        if not cert_path:
            cert_path = str(self.default_cert_path)
        if not key_path:
            key_path = str(self.default_key_path)
        
        # Get certificate info
        cert_info = CertificateInfo(cert_path)
        
        # Add key info
        key_exists = os.path.exists(key_path)
        
        result = cert_info.to_dict()
        result['key_path'] = key_path
        result['key_exists'] = key_exists
        result['configured_in_env'] = bool(os.getenv('SSL_CERTFILE'))
        
        return result
    
    def generate_self_signed_certificate(
        self,
        common_name: str,
        days_valid: int = 365,
        key_size: int = 4096,
        country: str = "US",
        state: str = "State",
        locality: str = "City",
        organization: str = "FastProxy"
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Generate a self-signed certificate.
        
        Args:
            common_name: Common name (domain) for certificate
            days_valid: Number of days certificate is valid
            key_size: RSA key size (2048, 4096)
            country: Country code
            state: State/Province
            locality: City
            organization: Organization name
            
        Returns:
            Tuple of (success, message, cert_info)
        """
        try:
            logger.info(f"Generating self-signed certificate for {common_name}")
            
            # Generate private key
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=key_size,
                backend=default_backend()
            )
            
            # Build subject
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, country),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, state),
                x509.NameAttribute(NameOID.LOCALITY_NAME, locality),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, organization),
                x509.NameAttribute(NameOID.COMMON_NAME, common_name),
            ])
            
            # Create certificate
            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=days_valid)
            ).add_extension(
                x509.SubjectAlternativeName([x509.DNSName(common_name)]),
                critical=False,
            ).sign(private_key, hashes.SHA256(), default_backend())
            
            # Save certificate
            cert_path = self.cert_dir / "cert.pem"
            with open(cert_path, 'wb') as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))
            
            # Save private key
            key_path = self.cert_dir / "key.pem"
            with open(key_path, 'wb') as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # Set permissions
            os.chmod(key_path, 0o600)
            os.chmod(cert_path, 0o644)
            
            logger.info(f"Self-signed certificate generated successfully: {cert_path}")
            
            # Get certificate info
            cert_info = CertificateInfo(str(cert_path))
            
            return True, f"Self-signed certificate generated for {common_name}", cert_info.to_dict()
            
        except Exception as e:
            error_msg = f"Failed to generate self-signed certificate: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, None
    
    def check_certbot_installed(self) -> bool:
        """Check if certbot is installed"""
        return shutil.which('certbot') is not None
    
    def generate_letsencrypt_certificate(
        self,
        domain: str,
        email: str,
        webroot_path: str = None,
        standalone: bool = True,
        test_cert: bool = False
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Generate Let's Encrypt certificate using certbot.
        
        Args:
            domain: Domain name for certificate
            email: Email for Let's Encrypt notifications
            webroot_path: Path for webroot challenge (if not standalone)
            standalone: Use standalone mode (requires port 80)
            test_cert: Use staging server for testing
            
        Returns:
            Tuple of (success, message, cert_info)
        """
        try:
            # Check if certbot is installed
            if not self.check_certbot_installed():
                return False, "Certbot is not installed. Please install certbot first.", None
            
            logger.info(f"Generating Let's Encrypt certificate for {domain}")
            
            # Build certbot command
            cmd = [
                'certbot', 'certonly',
                '--non-interactive',
                '--agree-tos',
                '--email', email,
                '-d', domain
            ]
            
            if standalone:
                cmd.append('--standalone')
            elif webroot_path:
                cmd.extend(['--webroot', '-w', webroot_path])
            else:
                return False, "Must specify either standalone or webroot_path", None
            
            if test_cert:
                cmd.append('--test-cert')
            
            # Run certbot
            logger.info(f"Running certbot: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                error_msg = f"Certbot failed: {result.stderr}"
                logger.error(error_msg)
                return False, error_msg, None
            
            # Find certificate path
            cert_path = f"/etc/letsencrypt/live/{domain}/fullchain.pem"
            key_path = f"/etc/letsencrypt/live/{domain}/privkey.pem"
            
            if not os.path.exists(cert_path):
                return False, "Certificate generated but not found at expected location", None
            
            # Get certificate info
            cert_info = CertificateInfo(cert_path)
            
            # Update environment suggestion
            message = (
                f"Let's Encrypt certificate generated successfully!\n\n"
                f"Certificate: {cert_path}\n"
                f"Private Key: {key_path}\n\n"
                f"Add to .env file:\n"
                f"SSL_CERTFILE={cert_path}\n"
                f"SSL_KEYFILE={key_path}\n"
                f"NODE_ENV=production"
            )
            
            logger.info(f"Let's Encrypt certificate generated: {cert_path}")
            
            result_data = cert_info.to_dict()
            result_data['cert_path'] = cert_path
            result_data['key_path'] = key_path
            
            return True, message, result_data
            
        except subprocess.TimeoutExpired:
            error_msg = "Certbot command timed out after 5 minutes"
            logger.error(error_msg)
            return False, error_msg, None
        except Exception as e:
            error_msg = f"Failed to generate Let's Encrypt certificate: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, None
    
    def renew_certificate(self, domain: str = None) -> Tuple[bool, str]:
        """
        Renew Let's Encrypt certificate.
        
        Args:
            domain: Specific domain to renew (optional, renews all if None)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not self.check_certbot_installed():
                return False, "Certbot is not installed"
            
            cmd = ['certbot', 'renew', '--non-interactive']
            
            if domain:
                cmd.extend(['--cert-name', domain])
            
            logger.info(f"Renewing certificates: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                error_msg = f"Certificate renewal failed: {result.stderr}"
                logger.error(error_msg)
                return False, error_msg
            
            logger.info("Certificate renewal successful")
            return True, result.stdout
            
        except Exception as e:
            error_msg = f"Failed to renew certificate: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def upload_certificate(
        self,
        cert_content: str,
        key_content: str,
        cert_filename: str = "uploaded_cert.pem",
        key_filename: str = "uploaded_key.pem"
    ) -> Tuple[bool, str, Optional[Dict]]:
        """
        Upload and save certificate and private key.
        
        Args:
            cert_content: Certificate content (PEM format)
            key_content: Private key content (PEM format)
            cert_filename: Filename for certificate
            key_filename: Filename for private key
            
        Returns:
            Tuple of (success, message, cert_info)
        """
        try:
            # Validate certificate
            try:
                x509.load_pem_x509_certificate(cert_content.encode(), default_backend())
            except Exception as e:
                return False, f"Invalid certificate format: {str(e)}", None
            
            # Validate private key
            try:
                serialization.load_pem_private_key(
                    key_content.encode(),
                    password=None,
                    backend=default_backend()
                )
            except Exception as e:
                return False, f"Invalid private key format: {str(e)}", None
            
            # Save certificate
            cert_path = self.cert_dir / cert_filename
            with open(cert_path, 'w') as f:
                f.write(cert_content)
            os.chmod(cert_path, 0o644)
            
            # Save private key
            key_path = self.cert_dir / key_filename
            with open(key_path, 'w') as f:
                f.write(key_content)
            os.chmod(key_path, 0o600)
            
            logger.info(f"Certificate uploaded: {cert_path}")
            
            # Get certificate info
            cert_info = CertificateInfo(str(cert_path))
            
            result_data = cert_info.to_dict()
            result_data['cert_path'] = str(cert_path)
            result_data['key_path'] = str(key_path)
            
            return True, "Certificate uploaded successfully", result_data
            
        except Exception as e:
            error_msg = f"Failed to upload certificate: {str(e)}"
            logger.error(error_msg)
            return False, error_msg, None
    
    def validate_certificate_key_pair(self, cert_path: str, key_path: str) -> Tuple[bool, str]:
        """
        Validate that certificate and private key match.
        
        Args:
            cert_path: Path to certificate
            key_path: Path to private key
            
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Load certificate
            with open(cert_path, 'rb') as f:
                cert = x509.load_pem_x509_certificate(f.read(), default_backend())
            
            # Load private key
            with open(key_path, 'rb') as f:
                private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None,
                    backend=default_backend()
                )
            
            # Compare public keys
            cert_public_key = cert.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            key_public_key = private_key.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            if cert_public_key == key_public_key:
                return True, "Certificate and private key match"
            else:
                return False, "Certificate and private key do not match"
                
        except Exception as e:
            return False, f"Validation error: {str(e)}"


# Global certificate manager instance
cert_manager = CertificateManager()
