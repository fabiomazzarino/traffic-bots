import unittest
from esp32_poc import SAISP_ESP32

class TestSAISP_ESP32(unittest.TestCase):

    def test_parser_basic(self):
        """Test the string manipulation parser for basic functionality."""
        sample_html = '''
        <html>
        <body>
        <div id="tbTelemBody">
            <table class="now">
                <tr>
                    <td>15.5</td>
                </tr>
            </table>
            <tr class="linhaEscura">
                <td>
                    <table class="prev">
                        <tr>
                            <td>10.2</td>
                        </tr>
                    </table>
                </td>
            </tr>
        </div>
        </body>
        </html>
        '''

        parser = SAISP_ESP32()
        parser.parse(sample_html)

        # 15.5 - 10.2 = 5.3
        self.assertEqual(parser.pluvnow, 15.5)
        self.assertEqual(parser.pluvprev, 10.2)
        self.assertEqual(parser.get_pluv(), 5.3)

    def test_parser_empty(self):
        """Test the parser with an empty or malformed string."""
        parser = SAISP_ESP32()
        parser.parse("")
        self.assertEqual(parser.pluvnow, 0.0)
        self.assertEqual(parser.pluvprev, 0.0)

    def test_parser_missing_parts(self):
        """Test the parser with a string missing the table structure."""
        sample_html = '<div id="tbTelemBody">No tables here</div>'
        parser = SAISP_ESP32()
        parser.parse(sample_html)
        self.assertEqual(parser.pluvnow, 0.0)
        self.assertEqual(parser.pluvprev, 0.0)

if __name__ == "__main__":
    unittest.main()
