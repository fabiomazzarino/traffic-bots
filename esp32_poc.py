# MicroPython Proof of Concept for ESP32
# Simplified SAISP Parser using String Methods

class SAISP_ESP32:
    def __init__(self):
        self.pluvnow = 0.0
        self.pluvprev = 0.0

    def parse(self, html):
        """
        Equivalent to the SAISP HTMLParser.
        Parses pluvnow and pluvprev from specific table structures.
        """
        try:
            # Find the main body
            body_marker = 'id="tbTelemBody"'
            body_start = html.find(body_marker)
            if body_start == -1: return

            # Find the first table (TABLENOW)
            table_start = html.find('<table', body_start)
            td_start = html.find('<td', table_start)
            content_start = html.find('>', td_start) + 1
            content_end = html.find('</td>', content_start)
            self.pluvnow = float(html[content_start:content_end].strip())

            # Find the second table (TABLEPREV)
            # It's inside a row with class 'linhaEscura'
            row_marker = 'class="linhaEscura"'
            row_start = html.find(row_marker, content_end)
            prev_table_start = html.find('<table', row_start)
            prev_td_start = html.find('<td', prev_table_start)
            prev_content_start = html.find('>', prev_td_start) + 1
            prev_content_end = html.find('</td>', prev_content_start)
            self.pluvprev = float(html[prev_content_start:prev_content_end].strip())

        except (ValueError, IndexError, AttributeError) as e:
            print("Parsing error:", e)

    def get_pluv(self):
        return round(self.pluvnow - self.pluvprev, 1)

def run_task():
    # In MicroPython, we use urequests (aliased to requests) and json
    import json
    # import urequests as requests # Mocked for POC

    # Configuration (instead of .ini)
    config = {
        "url": "https://www.example.com/saisp",
        "last_pluv": 0.0
    }

    # Example HTML based on SAISP.py logic
    sample_html = '''
    <div id="tbTelemBody">
        <table><tr><td>10.5</td></tr></table>
        <tr class="linhaEscura">
            <td>
                <table><tr><td>5.2</td></tr></table>
            </td>
        </tr>
    </div>
    '''

    parser = SAISP_ESP32()
    parser.parse(sample_html)
    current_pluv = parser.get_pluv()

    print(f"Current Pluv: {current_pluv} mm")

    # Simple state management
    if current_pluv > config["last_pluv"]:
        print("Rain detected!")
        # Here you would call your bot.broadcastUsers(message)
        # Using a direct urequests call to Telegram Bot API

if __name__ == "__main__":
    run_task()
