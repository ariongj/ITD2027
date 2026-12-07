"""Keep the official name, short name and service area consistent on identity pages."""
import json
import re
from html import escape

BRAND_COPY = {
    'sq': {
        'index': ('IT Department (ITD) | Web, softuer dhe AI në Kosovë',
                  'IT Department (ITD) është kompani teknologjie me bazë në Prishtinë. Ndërtojmë faqe interneti, softuer dhe automatizime me AI për biznese në gjithë Kosovën.'),
        'about': ('Rreth IT Department (ITD) | Nga Prishtina, për bizneset në Kosovë',
                  'Jemi ekipi i IT Department (ITD) në Prishtinë. Punojmë me biznese në gjithë Kosovën për zhvillim softueri, dizajn, automatizim dhe mbështetje IT.'),
        'contact': ('Kontakto IT Department (ITD) | Prishtinë, Kosovë',
                    'Kontakto ekipin e IT Department (ITD) në Prishtinë për projektin tënd kudo në Kosovë. Rezervo një takim, na shkruaj me email ose në WhatsApp.'),
    },
    'en': {
        'index': ('IT Department (ITD) | Web, Software and AI in Kosovo',
                  'IT Department (ITD) is a technology company based in Prishtina. We build websites, business software and AI automations for businesses across Kosovo.'),
        'about': ('About IT Department (ITD) | Based in Prishtina, serving Kosovo',
                  'Meet the IT Department (ITD) team in Prishtina. We work with businesses across Kosovo on software development, design, automation and IT support.'),
        'contact': ('Contact IT Department (ITD) | Prishtina, Kosovo',
                    'Reach the IT Department (ITD) team in Prishtina about a project anywhere in Kosovo. Book a meeting, email us or get in touch on WhatsApp.'),
    },
    'de': {
        'index': ('IT Department (ITD) | Web, Software und KI im Kosovo',
                  'IT Department (ITD) ist ein Technologieunternehmen mit Sitz in Prishtina. Wir entwickeln Websites, Unternehmenssoftware und KI-Automatisierungen für Unternehmen im gesamten Kosovo.'),
        'about': ('Über IT Department (ITD) | Aus Prishtina für den Kosovo',
                  'Unser Team bei IT Department (ITD) sitzt in Prishtina. Wir unterstützen Unternehmen im gesamten Kosovo bei Softwareentwicklung, Design, Automatisierung und IT-Support.'),
        'contact': ('Kontakt zu IT Department (ITD) | Prishtina, Kosovo',
                    'Sie planen ein Projekt im Kosovo? Kontaktieren Sie IT Department (ITD) in Prishtina per E-Mail oder WhatsApp oder vereinbaren Sie einen Gesprächstermin.'),
    },
}

def apply_brand_identity(html, page, lang):
    title, lead = BRAND_COPY[lang][page]
    def replace_once(pattern, replacement):
        nonlocal html
        html, count = re.subn(pattern, replacement, html, flags=re.S)
        if count != 1:
            raise ValueError(f'Expected one {pattern} on {page}/{lang}, found {count}')
    replace_once(r'<title>.*?</title>', lambda m: '<title>'+escape(title)+'</title>')
    for attribute, value in [('name="description"', lead), ('property="og:description"', lead), ('property="og:title"', title)]:
        replace_once(r'(<meta '+attribute+r' content=")[^"]*(">)', lambda m:m[1]+escape(value)+m[2])
    replace_once(r'(</h1><p class=(?:"lead"|lead)>).*?(</p>)', lambda m:m[1]+escape(lead)+m[2])
    def structured(match):
        data=json.loads(match[2])
        for node in data['@graph']:
            if node['@type'] in ('Organization','WebSite'):
                node['alternateName']='ITD'
            if node['@type']=='Organization':
                node['url']=next(n['url'] for n in data['@graph'] if n['@type']=='WebSite')
                node['areaServed']={'@type':'Country','name':'Kosovo'}
            if node['@type']=='WebPage':
                node.update(name=title,description=lead)
        return match[1]+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+match[3]
    replace_once(r'(<script type="application/ld\+json">)(.*?)(</script>)',structured)
    return html
