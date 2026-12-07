"""Generate text guides from the same public pages and translations as the sitemap."""
from html.parser import HTMLParser


class PublicCopy(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.block = None
        self.words = []
        self.lines = []

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.in_main = True
        if self.in_main and tag in ('h1', 'h2', 'h3', 'p'):
            self.block = tag
            self.words = []
        if tag == 'br' and self.block:
            self.words.append(' ')

    def handle_data(self, text):
        if self.in_main and self.block:
            self.words.append(text)

    def handle_endtag(self, tag):
        if tag == self.block:
            value = ' '.join(''.join(self.words).split())
            if value:
                self.lines.append(('#' * (int(tag[1])+1) + ' ' if tag.startswith('h') else '') + value)
            self.block = None
        if tag == 'main':
            self.in_main = False


def write_crawler_guides():
    directory = OUT / 'llms.txt'
    guide = directory.read_text(encoding='utf-8').rstrip()
    _, sections = guide.split('\n## ', 1)
    identity = '# IT Department (ITD)\n\n> ' + BRAND_COPY['en']['index'][1]
    guide = identity + '\n\n## ' + sections
    full = [identity, 'Public page headings and text, grouped by language. Each section links to its source.']
    for lang, name in [('sq', 'Shqip'), ('en', 'English'), ('de', 'Deutsch')]:
        guide += f'\n\n## {tr(lang,*ARTICLE_LABEL)} ({lang})\n\n'
        guide += '\n'.join(f'- [{translation[lang][0]}]({PUBLIC_BASE}/{public_path(page,lang)})'
                            for page, (_,translation) in ARTICLES.items())
        full.append('## ' + name)
        for page in [*builders, 'privacy']:
            if page in NOINDEX:
                continue
            reader = PublicCopy()
            reader.feed((OUT/route(page,lang)).read_text(encoding='utf-8'))
            full.extend([f'<{PUBLIC_BASE}/{public_path(page,lang)}>', *reader.lines])
    guide += f'\n\n## Resources\n\n- [Public page text in three languages]({PUBLIC_BASE}/llms-full.txt)\n- [Sitemap]({PUBLIC_BASE}/sitemap.xml)\n'
    directory.write_text(guide, encoding='utf-8',newline='\n')
    (OUT/'llms-full.txt').write_text('\n\n'.join(full)+'\n',encoding='utf-8',newline='\n')
