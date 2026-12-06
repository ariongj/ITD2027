"""Build the editorial index and its translated articles from plain text."""
from functools import partial

ARTICLE_LABEL = ('Artikuj', 'Articles', 'Artikel')
ARTICLE_INTRO = (
    'Udhëzues praktikë për automatizimin me AI, marketingun, punën krijuese dhe identitetin e markës.',
    'Practical guides to AI automation, marketing, creative work and brand identity.',
    'Praktische Anleitungen zu KI-Automatisierung, Marketing, Gestaltung und Markenidentität.',
)
TOPICS = {
    'automation': ('Automatizim me AI', 'AI automation', 'KI-Automatisierung'),
    'marketing': ('Marketing', 'Marketing', 'Marketing'),
    'creative': ('Kreativë', 'Creative work', 'Gestaltung'),
    'branding': ('Identiteti i markës', 'Branding', 'Markenidentität'),
}

def read_articles():
    entries = {}
    for topic in TOPICS:
        source_file = BASE / 'articles' / (topic + '.txt')
        for block in source_file.read_text(encoding='utf-8').strip().split('\n\n'):
            marker, *lines = block.splitlines()
            slug, category = marker.removeprefix('@').split('|')
            page = 'article-' + slug
            if category != topic or page in entries:
                raise ValueError(f'Invalid article marker in {source_file}: {marker}')
            translations = {}
            for line in lines:
                if line.startswith(('SQ|', 'EN|', 'DE|')):
                    language, title = line.split('|', 1)
                    language = language.lower()
                    if language in translations:
                        raise ValueError(f'Duplicate {language} for {page}')
                    translations[language] = [title]
                else:
                    translations[language].append(line)
            if set(translations) != {'sq','en','de'} or any(len(v) < 4 for v in translations.values()):
                raise ValueError(f'Incomplete article: {page}')
            entries[page] = (topic, translations)
    return entries

ARTICLES = read_articles()

def article_index(l, t):
    jump_links = []
    sections = []
    for topic, names in TOPICS.items():
        name = tr(l, *names)
        jump_links.append(f'<a href="#{topic}">{name}</a>')
        items = []
        for page, (category, translations) in ARTICLES.items():
            if category == topic:
                title, lead, *_ = translations[l]
                items.append(f'<li><h3><a href="{route(page,l)}">{esc(title)}</a></h3><p>{esc(lead)}</p></li>')
        sections.append(f'<section class="journal-topic" id="{topic}"><h2>{name}</h2><ul>{"".join(items)}</ul></section>')
    return (f'<div class="wrap journal"><header class="journal-head"><h1>{tr(l,*ARTICLE_LABEL)}</h1>'
            f'<p>{tr(l,*ARTICLE_INTRO)}</p></header><nav class="journal-jumps" aria-label="{tr(l,"Temat","Topics","Themen")}">'
            + ''.join(jump_links) + '</nav>' + ''.join(sections) + '</div>')

def article_detail(page, l, t):
    topic, translations = ARTICLES[page]
    title, lead, *paragraphs = translations[l]
    category = tr(l, *TOPICS[topic])
    topic_url = route('articles', l) + '#' + topic
    links = [f'<li><a href="{route(p,l)}">{esc(by_lang[l][0])}</a></li>'
             for p,(section,by_lang) in ARTICLES.items() if section == topic and p != page]
    return (f'<div class="wrap journal"><article class="journal-story"><header><nav class="journal-crumb" '
            f'aria-label="{tr(l,"Vendndodhja","Breadcrumb","Brotkrumennavigation")}"><a href="{route("articles",l)}">'
            f'{tr(l,*ARTICLE_LABEL)}</a><span aria-hidden="true"> / </span><a href="{topic_url}">{category}</a></nav>'
            f'<h1>{esc(title)}</h1><p class="journal-lead">{esc(lead)}</p></header>'
            + ''.join(f'<p>{esc(p)}</p>' for p in paragraphs)
            + f'</article><aside class="journal-related"><h2>{tr(l,"Nga e njëjta temë","More on this topic","Mehr zum Thema")}</h2>'
            + '<ul>' + ''.join(links) + '</ul></aside></div>')

base_nav_labels = labels
def labels(l):
    return [*base_nav_labels(l), tr(l, *ARTICLE_LABEL)]

PAGES.append('articles')
NAV_ORDER.insert(NAV_ORDER.index('about'), 'articles')
builders['articles'] = article_index
NEW_META['articles'] = (ARTICLE_LABEL, ARTICLE_INTRO)
for article_page, (_, translations) in ARTICLES.items():
    builders[article_page] = partial(article_detail, article_page)
    NEW_META[article_page] = tuple(tuple(translations[lang][field] for lang in ('sq','en','de')) for field in (0,1))
    PARENTS[article_page] = 'articles'
