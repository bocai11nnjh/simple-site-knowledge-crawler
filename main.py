import sys
from html.parser import HTMLParser
from urllib.parse import urlparse
from urllib.request import Request, urlopen

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0
        self.title = ''
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style', 'noscript'}:
            self.skip += 1
        elif tag == 'title':
            self.in_title = True

    def handle_endtag(self, tag):
        if tag in {'script', 'style', 'noscript'} and self.skip:
            self.skip -= 1
        elif tag == 'title':
            self.in_title = False

    def handle_data(self, data):
        text = ' '.join(data.split())
        if not text or self.skip:
            return
        if self.in_title:
            self.title = text
        else:
            self.parts.append(text)

def fetch_text(url):
    req = Request(url, headers={'User-Agent': 'KnowledgeCrawler/1.0'})
    with urlopen(req, timeout=15) as resp:
        charset = resp.headers.get_content_charset() or 'utf-8'
        html = resp.read().decode(charset, errors='replace')
    parser = TextExtractor()
    parser.feed(html)
    return parser.title, chr(10).join(parser.parts)

def main():
    if len(sys.argv) not in (2, 3):
        print('Usage: python crawler.py <url> [output.txt]')
        raise SystemExit(1)
    url = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) == 3 else 'knowledge.txt'
    title, body = fetch_text(url)
    nl = chr(10)
    content = '# Source: ' + url + nl + '# Title: ' + (title or urlparse(url).netloc) + nl + nl + body + nl
    with open(out, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Saved ' + str(len(content)) + ' chars to ' + out)

if __name__ == '__main__':
    main()