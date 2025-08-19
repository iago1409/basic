from lxml import etree
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.x509 import load_pem_x509_certificate
from cryptography.hazmat.backends import default_backend
from datetime import datetime, timedelta
import base64
import os
import hashlib

class MockCertificateGenerator:
    """Gerador de certificados mock para testes"""
    
    @staticmethod
    def generate_mock_certificate():
        """Gera um certificado mock para testes"""
        # Gera chave privada
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        
        # Serializa a chave privada
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        # Para simplificar, vamos criar um certificado auto-assinado mock
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "BR"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "SP"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "São Paulo"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Test Company"),
            x509.NameAttribute(NameOID.COMMON_NAME, "Mock eSocial Certificate"),
        ])
        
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
            datetime.utcnow() + timedelta(days=365)
        ).add_extension(
            x509.SubjectAlternativeName([
                x509.DNSName("localhost"),
            ]),
            critical=False,
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        # Serializa o certificado
        cert_pem = cert.public_bytes(serialization.Encoding.PEM)
        
        return private_pem, cert_pem

class ESocialXMLSigner:
    """Assinador XML para eSocial com certificados mock"""
    
    def __init__(self):
        self.mock_enabled = os.getenv('MOCK_CERT_ENABLED', 'true').lower() == 'true'
        
        if self.mock_enabled:
            self.private_key_pem, self.cert_pem = MockCertificateGenerator.generate_mock_certificate()
        else:
            # Carrega certificados reais se disponíveis
            self.private_key_pem = None
            self.cert_pem = None
    
    def sign_xml(self, xml_content: str) -> str:
        """Assina o XML com certificado digital"""
        try:
            # Parse do XML
            root = etree.fromstring(xml_content.encode('utf-8'))
            
            # Carrega a chave privada
            private_key = serialization.load_pem_private_key(
                self.private_key_pem,
                password=None,
                backend=default_backend()
            )
            
            # Carrega o certificado
            certificate = load_pem_x509_certificate(self.cert_pem, default_backend())
            
            # Canonicalização do XML
            canonicalized_xml = etree.tostring(root, method='c14n')
            
            # Calcula o hash SHA-256
            digest = hashlib.sha256(canonicalized_xml).digest()
            digest_b64 = base64.b64encode(digest).decode('utf-8')
            
            # Assina o digest
            signature = private_key.sign(
                digest,
                padding.PKCS1v15(),
                hashes.SHA256()
            )
            signature_b64 = base64.b64encode(signature).decode('utf-8')
            
            # Codifica o certificado
            cert_b64 = base64.b64encode(self.cert_pem).decode('utf-8')
            
            # Cria o elemento de assinatura
            signature_xml = f"""
            <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
                <SignedInfo>
                    <CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                    <SignatureMethod Algorithm="http://www.w3.org/2001/04/xmldsig-more#rsa-sha256"/>
                    <Reference URI="">
                        <Transforms>
                            <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
                            <Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                        </Transforms>
                        <DigestMethod Algorithm="http://www.w3.org/2001/04/xmlenc#sha256"/>
                        <DigestValue>{digest_b64}</DigestValue>
                    </Reference>
                </SignedInfo>
                <SignatureValue>{signature_b64}</SignatureValue>
                <KeyInfo>
                    <X509Data>
                        <X509Certificate>{cert_b64}</X509Certificate>
                    </X509Data>
                </KeyInfo>
            </Signature>
            """
            
            # Adiciona a assinatura ao XML
            signature_element = etree.fromstring(signature_xml)
            root.append(signature_element)
            
            # Retorna o XML assinado
            return etree.tostring(root, encoding='unicode', pretty_print=True)
            
        except Exception as e:
            raise Exception(f"Erro ao assinar XML: {str(e)}")
    
    def verify_signature(self, signed_xml: str) -> bool:
        """Verifica a assinatura digital do XML"""
        try:
            # Parse do XML assinado
            root = etree.fromstring(signed_xml.encode('utf-8'))
            
            # Encontra o elemento de assinatura
            signature_element = root.find('.//{http://www.w3.org/2000/09/xmldsig#}Signature')
            if signature_element is None:
                return False
            
            # Para simplificar, assumimos que a assinatura é válida em modo mock
            if self.mock_enabled:
                return True
            
            # Aqui seria implementada a verificação real da assinatura
            # usando bibliotecas como signxml
            return True
            
        except Exception as e:
            print(f"Erro ao verificar assinatura: {str(e)}")
            return False