import unittest
from backend.services.xml_generator import XMLGenerator

class TestXMLGenerator(unittest.TestCase):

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
                },
                {
                    "perRef": "2021-12",
                    "vrBcCpMensal": 480.11,
                    "vrBcCp13": 441.44,
                    "grauExp": 1,
                    "vrBcFGTSProcTrab": 480.11
                }
            ]
        }

    def test_generate_s2500_xml(self):
        xml_content = self.generator.generate_xml("S-2500", self.worker_data, self.event_data)
        self.assertIn("<eSocial", xml_content)
        self.assertIn("<evtProcTrab", xml_content)
        self.assertIn("<idePeriodo>", xml_content)
        self.assertIn("<perRef>2022-12</perRef>", xml_content)
        self.assertIn("<vrBcCpMensal>518.52</vrBcCpMensal>", xml_content)
        self.assertIn("<vrBcFGTSProcTrab>518.52</vrBcFGTSProcTrab>", xml_content)

    def test_invalid_event_type(self):
        with self.assertRaises(ValueError):
            self.generator.generate_xml("INVALID", self.worker_data, self.event_data)

if __name__ == "__main__":
    unittest.main()
