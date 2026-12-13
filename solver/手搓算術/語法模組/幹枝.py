# -*- coding: utf-8 -*-
import re
import 詞形通用 as G
_N = '(?P<N>\\$?\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty)'
_名 = '[a-z][a-z\\-]*'
_單 = lambda w: G.讀法們(w)[0][1] if G.讀法們(w) and G.讀法們(w)[0][0] == 'n' else re.sub('s$', '', w)
_三 = lambda v: G.生(v, 'v', '現在三單')
枝 = [('容量', re.compile("^(?P<S>[A-Z][A-Za-z' ]*?) can (?:each |only )?(?P<V>carry|hold|fit|seat|take|make|bake|paint|read|type|pack|load|haul|move|lift)(?: up to| a maximum of| at most)? " + _N + ' (?P<X>' + _名 + '(?: ' + _名 + ')?)(?: at a time| at once| per trip| each trip| in one trip| in one go)$'), lambda m: f"{m.group('S')} {_三(m.group('V'))} {m.group('N')} {m.group('X')} per trip." if m.group('V') in ('carry', 'take', 'haul', 'move', 'load', 'lift') else f"Each {re.sub('^(?:An?|The) ', '', m.group('S')).lower()} has {m.group('N')} {m.group('X')}." if re.match('^(?:An?|The|Each) ', m.group('S')) else None), ('換算', re.compile('^(?:An?|One|Each|Every|1) (?P<A>' + _名 + '(?: ' + _名 + ')?) (?:has the same value as|is worth|is equal to|equals|is the same as|is obtained by trading in|can be traded for|is made (?:up )?of|contains|holds|consists of|is equivalent to) ' + _N + ' (?P<B>' + _名 + '(?: ' + _名 + ')?)$'), lambda m: f"Each {m.group('A')} has {m.group('N')} {m.group('B')}."), ('尺寸', re.compile("^(?P<S>(?:An?|The|His|Her) [a-z ]+?|[A-Z][a-z]+(?:'s [a-z ]+)?) (?P<be>is|was|measures) " + _N + ' (?P<U>inch(?:es)?|feet|foot|meters?|yards?|miles?|centimeters?|cm|mm|km) in (?P<D>width|height|length|depth)$'), lambda m: f"{m.group('S')} {('is' if m.group('be') == 'measures' else m.group('be'))} {m.group('N')} {m.group('U')} {dict(width='wide', height='tall', length='long', depth='deep')[m.group('D')]}."), ('每個都有', re.compile('^(?:All|Each of|Every one of) (?:of )?(?:the |his |her |their )?(?P<A>' + _名 + ")(?P<P> (?:in|on|at) [a-z' ]+?)?(?: also| each)? (?:have|has|had|contain|contains|hold|holds) " + _N + ' (?P<B>' + _名 + '(?: ' + _名 + ')?)(?: each)?$'), lambda m: f"Each {_單(m.group('A'))} has {m.group('N')} {m.group('B')}."), ('組成', re.compile('^(?P<S>Each [a-z]+(?: [a-z]+)?|Every [a-z]+) (?:is made up of|is composed of|consists of|is comprised of|comes with|includes) ' + _N + ' (?P<B>' + _名 + '(?: ' + _名 + ')?)$'), lambda m: f"{m.group('S')} has {m.group('N')} {m.group('B')}."), ('比較·倍多', re.compile('^(?P<A>.+? )(?P<K>\\d+(?:\\.\\d+)?|two|three|four|five|six|ten) times more (?!than\\b)(?P<X>' + _名 + '(?: ' + _名 + ')?)(?: than (?P<Y>.+))?$'), lambda m: f"{m.group('A')}{m.group('K')} times as many {m.group('X')}" + (f" as {m.group('Y')}" if m.group('Y') else '') + '.'), ('子句·每個用', re.compile('^(?P<S>[A-Z][a-z]+|He|She|They) (?P<V>[a-z]+) ' + _N + ' (?P<X>' + _名 + '(?: of ' + _名 + ')?)(?P<T> (?:a|per|every|each) (?:day|week|month|year|night|hour))?,? using (?P<M>a|an|one|\\d+) (?P<Y>' + _名 + '(?: ' + _名 + ')?) (?:for|per|on|in) (?:each|every) (?P<X2>' + _名 + ')$'), lambda m: f"{m.group('S')} {m.group('V')} {m.group('N')} {m.group('X')}{m.group('T') or ''}. {m.group('S')} {('use' if m.group('S') == 'They' else 'uses')} {('1' if m.group('M') in ('a', 'an', 'one') else m.group('M'))} {m.group('Y')} for each {m.group('X2')}."), ('屬性·重量', re.compile('^(?:A|An|One) (?P<X>' + _名 + '(?: ' + _名 + ')?(?: of ' + _名 + '(?: ' + _名 + ')?)?) weighs ' + _N + ' (?P<U>pounds?|ounces?|grams?|kilograms?|kg|tons?|lbs?)$'), lambda m: f"Each {m.group('X')} weighs {m.group('N')} {m.group('U')}."), ('屬性·價格', re.compile('^(?:The (?:regular |original |normal |usual |full )?price of (?:a|an|one|each) (?P<X>' + _名 + '(?: ' + _名 + ')?(?: of ' + _名 + ')?) is|(?:A|An|One) (?P<X2>' + _名 + '(?: ' + _名 + ')?(?: of ' + _名 + ')?) (?:is priced at|sells for|is sold for|retails for|is)) (?P<P>\\$\\d[\\d,]*(?:\\.\\d+)?)(?: each| apiece)?$'), lambda m: f"Each {m.group('X') or m.group('X2')} costs {m.group('P')}."), ('交易·at單價', re.compile('^(?P<S>.+? )(?P<V>bought|buys|buy|purchased|purchases|ordered|orders|order|got|gets) (?P<R>.+? at \\$\\d.*)$'), lambda m: f"{m.group('S')}{m.group('V')} {re.sub(' at (?=[$][0-9])', ' for ', m.group('R'))}."), ('子句·價格', re.compile('^(?P<S>.+? )(?P<V>bought|buys|buy|purchased|purchases|ordered|orders|order|got|gets) (?P<Q>a|an|one|\\d+|two|three|four|five) (?P<X>' + _名 + '(?: ' + _名 + ')?) (?:that|which) (?:costs?|is|are|was|were) (?P<P>\\$\\d[\\d,]*(?:\\.\\d+)?)(?P<E> each| apiece)?$'), lambda m: f"{m.group('S')}{m.group('V')} {m.group('Q')} {m.group('X')} for {m.group('P')}{m.group('E') or ''}."), ('尺寸·多維', re.compile('^(?P<S>(?:An?|The|Each) [a-z ]+?) (?:is|measures) (?P<a>\\d+(?:\\.\\d+)?) (?P<U>inch(?:es)?|feet|foot|meters?|yards?|centimeters?|cm) in (?P<D1>width|height|length|depth), (?P<b>\\d+(?:\\.\\d+)?) (?:(?P=U) )?in (?P<D2>width|height|length|depth),? and (?P<c>\\d+(?:\\.\\d+)?) (?:(?P=U) )?in (?P<D3>width|height|length|depth)$'), lambda m: ' '.join((f"{m.group('S')} is {m.group(n)} {m.group('U')} {dict(width='wide', height='tall', length='long', depth='deep')[m.group(d)]}." for n, d in (('a', 'D1'), ('b', 'D2'), ('c', 'D3'))))), ('率·每時間', re.compile('^(?P<A>.+? \\$?\\d[\\d,]*(?:\\.\\d+)?(?: (?!(?:an?|in|on|at|for|of|per|once|twice)\\b)' + _名 + '(?: (?!(?:an?|in|on|at|for|of|per|once|twice)\\b)' + _名 + ')?)?) (?:a|an) (?P<T>day|week|month|year|night|hour|minute)(?P<B>(?! (?:ago|later|before|earlier|after|from)\\b)(?: .+)?)$'), lambda m: f"{m.group('A')} per {m.group('T')}{m.group('B')}.")]

def 路(s):
    t = s.strip().rstrip('.')
    t = re.sub('^(?:Then|Also|So|And|But|However|Now|While|Meanwhile),? ', '', t)
    t = t[:1].upper() + t[1:]
    for 名, rx, f in 枝:
        m = rx.match(t)
        if m:
            try:
                r = f(m)
                return (名, r) if r else (None, None)
            except Exception:
                return (None, None)
    return (None, None)

def _整(s):
    t = s.strip().rstrip('.')
    t = re.sub('^(?:Then|Also|So|And|But|However|Now|While|Meanwhile),? ', '', t)
    return t[:1].upper() + t[1:]

def 路們(s, 只關係=None):
    t, out = (_整(s), [])
    for 名, rx, f in 枝:
        if 只關係 and 名 not in 只關係:
            continue
        m = rx.match(t)
        if not m:
            continue
        try:
            r = f(m)
        except Exception:
            r = None
        if r:
            out.append((名, r))
    return out
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        print(路(x))
