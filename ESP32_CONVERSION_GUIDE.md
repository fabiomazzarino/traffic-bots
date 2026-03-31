# Guide: Porting Python Scripts to ESP32 (MicroPython)

Converting scripts from CPython (standard Python) to MicroPython on an ESP32 requires handling resource constraints (limited RAM/CPU) and missing standard libraries.

## 1. Dependency Mapping

| CPython Library | MicroPython Equivalent | Notes |
|-----------------|------------------------|-------|
| `requests`      | `urequests`           | Part of `micropython-lib`. Use `import urequests as requests`. |
| `html.parser`   | String Methods or `re` | `HTMLParser` is too heavy. Use `.find()` and `.split()` or the `re` module for extraction. |
| `dbm`           | `btree` or `json`      | `btree` is a built-in key-value store. `json` is easier for small state files. |
| `configparser`  | `json`                 | Replace `.ini` files with `.json` and use the built-in `json` module. |
| `twitter`       | `urequests` + `hmac`   | `python-twitter` is too large. Use manual OAuth 1.0a signatures for posting via Twitter API v2. |
| `telegram.ext`  | `micropython-utelegram`| Use a lightweight library like `utelegram` or direct `urequests` to Telegram Bot API. |
| `unidecode`     | Manual Mapping         | Not available. Create a simple dict for common accented characters if needed. |
| `logging`       | `print` or `ulogging`  | Standard `logging` may be too heavy; simple `print` statements are often sufficient. |

## 2. Key Strategies

### Parsing HTML without `HTMLParser`
Since `HTMLParser` is unavailable, use string slicing for speed and low memory usage.

**Original (CPython):**
```python
class MyParser(HTMLParser):
    def handle_data(self, data):
        if self.status == 'TARGET':
            print(data)
```

**ESP32 Optimized (MicroPython):**
```python
def parse_data(html):
    start_marker = '<td class="target">'
    end_marker = '</td>'
    start_idx = html.find(start_marker)
    if start_idx != -1:
        start_idx += len(start_marker)
        end_idx = html.find(end_marker, start_idx)
        return html[start_idx:end_idx].strip()
```

### State Management with `btree`
Instead of `dbm`, use the built-in `btree` module for persistent storage.

```python
import btree

try:
    f = open("data.db", "r+b")
except OSError:
    f = open("data.db", "w+b")

db = btree.open(f)
db[b"last_update"] = b"2023-10-27"
db.flush()
db.close()
f.close()
```

### Handling Twitter OAuth 1.0a
Posting to Twitter requires a complex signature. You'll need `hmac`, `hashlib`, and `binascii` to generate the signature.

```python
import hashlib
import hmac
import binascii
import time
import urequests

# Conceptual HMAC-SHA1 signature for OAuth
def generate_signature(method, url, params, consumer_secret, token_secret):
    # Standard OAuth 1.0a signature logic...
    pass
```

## 3. Memory Optimization Tips
1. **Garbage Collection**: Call `gc.collect()` frequently, especially after large network requests or parsing.
2. **Streaming**: If possible, use `urequests.get(url, stream=True)` and read the content in chunks to avoid `MemoryError`.
3. **Frozen Modules**: For complex logic, consider "freezing" your Python scripts into the MicroPython firmware to save RAM.
