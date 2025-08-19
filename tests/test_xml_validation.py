import unittest
from backend.services.xml_generator import XMLGenerator

class TestXMLValidation(unittest.TestCase):

    def setUp(self):
        self.generator = XMLGenerator()
        self.worker_data = {
            "cpf": "12345678901",
            "nome": "João Silva",
            "data_nascimento": "1985-03-15"
        }
        self.event_data = {
            "lawsuit_number": "0001234-12.2023.5.02.0001",
            "decision_date": "2023-06-15",
            "amount_due": 15000.00,
            "periods": [
                {
                    "perRef": "2022-12",
                    "vrBcCpMensal": 518.52,
                    "vrBcCp13": 476.75,
                    "grauExp": 1,
                    "vrBcFGTSProcTrab": 518.52
                }
            ]
        }
        self.xsd_path = "./evtProcTrab.xsd"

    def test_validate_s2500_xml(self):
        # Generate XML content
        xml_content = self.generator.generate_xml("S-2500", self.worker_data, self.event_data)

        # Validate XML against the schema
        is_valid = self.generator.validate_xml_with_schema(xml_content, self.xsd_path)
        self.assertTrue(is_valid, "The generated XML should be valid against the XSD schema.")

if __name__ == "__main__":
    unittest.main()
