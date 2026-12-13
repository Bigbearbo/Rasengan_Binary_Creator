# -*- coding: utf-8 -*-
import re
代名 = {'he', 'she', 'they', 'i', 'we', 'you', 'it'}
親屬 = {'mother', 'father', 'mom', 'dad', 'mum', 'mommy', 'daddy', 'brother', 'sister', 'son', 'daughter', 'uncle', 'aunt', 'cousin', 'nephew', 'niece', 'grandmother', 'grandfather', 'grandma', 'grandpa', 'grandson', 'granddaughter', 'wife', 'husband', 'parent', 'parents', 'child', 'children', 'kid', 'kids', 'sibling', 'siblings', 'twin', 'twins', 'family', 'friend', 'friends', 'neighbor', 'neighbour', 'neighbors', 'roommate', 'classmate', 'classmates', 'boyfriend', 'girlfriend', 'boss', 'coworker', 'colleague', 'partner', 'teammate', 'teammates', 'stepmother', 'stepfather', 'grandparents', 'relatives', 'guest', 'guests', 'couple', 'couples'}
人詞 = {'boy', 'girl', 'man', 'woman', 'men', 'women', 'person', 'people', 'lady', 'guy', 'baby', 'student', 'students', 'pupil', 'pupils', 'teacher', 'farmer', 'baker', 'chef', 'cook', 'doctor', 'nurse', 'dentist', 'pirate', 'king', 'queen', 'prince', 'princess', 'knight', 'wizard', 'witch', 'clown', 'magician', 'thief', 'robber', 'police', 'officer', 'soldier', 'captain', 'sailor', 'pilot', 'driver', 'mechanic', 'plumber', 'carpenter', 'painter', 'author', 'writer', 'poet', 'artist', 'actor', 'actress', 'singer', 'dancer', 'musician', 'librarian', 'electrician', 'scientist', 'engineer', 'lawyer', 'judge', 'mayor', 'president', 'senator', 'coach', 'player', 'players', 'athlete', 'runner', 'swimmer', 'cyclist', 'hiker', 'climber', 'fisherman', 'hunter', 'gardener', 'florist', 'tailor', 'seamstress', 'barber', 'hairdresser', 'waiter', 'waitress', 'cashier', 'clerk', 'salesman', 'saleswoman', 'vendor', 'seller', 'buyer', 'customer', 'customers', 'shopper', 'owner', 'manager', 'employee', 'employees', 'worker', 'workers', 'volunteer', 'volunteers', 'babysitter', 'nanny', 'tutor', 'professor', 'principal', 'janitor', 'postman', 'mailman', 'milkman', 'fireman', 'firefighter', 'policeman', 'shepherd', 'rancher', 'beekeeper', 'zookeeper', 'shopkeeper', 'storekeeper', 'merchant', 'trader', 'banker', 'investor', 'landlord', 'tenant', 'tourist', 'traveler', 'passenger', 'passengers', 'visitor', 'visitors', 'photographer', 'reporter', 'journalist', 'editor', 'designer', 'programmer', 'developer', 'builder', 'contractor', 'miner', 'jeweler', 'potter', 'sculptor', 'collector', 'kid', 'teen', 'teenager', 'toddler', 'adult', 'adults', 'scout', 'scouts', 'camper', 'supplier', 'forester', 'hero', 'villain', 'giant', 'elf', 'fairy', 'dwarf', 'troll', 'dragon', 'monster', 'robot', 'alien'}
動物 = {'dog', 'cat', 'bird', 'horse', 'cow', 'pig', 'sheep', 'goat', 'chicken', 'hen', 'duck', 'goose', 'rabbit', 'bunny', 'mouse', 'rat', 'squirrel', 'monkey', 'bear', 'lion', 'tiger', 'elephant', 'fish', 'frog', 'snake', 'turtle', 'puppy', 'kitten', 'parrot', 'owl', 'eagle', 'fox', 'wolf', 'deer', 'whale', 'shark', 'dolphin', 'bee', 'ant', 'spider', 'caterpillar', 'snail', 'hamster', 'pony', 'donkey', 'camel', 'kangaroo', 'gecko', 'lizard', 'bat', 'crow', 'pigeon', 'penguin', 'seal', 'otter', 'beaver', 'raccoon', 'cheetah', 'leopard', 'zebra', 'giraffe', 'hippo', 'crocodile', 'worm', 'butterfly'}
事件詞 = {'earthquake', 'storm', 'thunderstorm', 'snowstorm', 'blizzard', 'hurricane', 'tornado', 'typhoon', 'cyclone', 'flood', 'fire', 'wildfire', 'drought', 'frost', 'hail', 'hailstorm', 'wind', 'rain', 'rainstorm', 'landslide', 'avalanche', 'tsunami', 'wave', 'explosion', 'accident', 'crash', 'leak', 'disease', 'virus', 'illness', 'epidemic', 'plague', 'infection', 'blight', 'heat', 'cold', 'lightning', 'eruption', 'volcano', 'outage', 'blackout', 'war', 'attack', 'theft', 'robbery', 'sale', 'promotion', 'discount', 'recession', 'shortage', 'pests', 'pest', 'mold', 'rot', 'rust', 'famine'}
非人er = {'container', 'freezer', 'trailer', 'computer', 'printer', 'folder', 'drawer', 'locker', 'cooler', 'feeder', 'planter', 'shelter', 'theater', 'theatre', 'center', 'centre', 'river', 'tower', 'flower', 'paper', 'poster', 'corner', 'counter', 'water', 'butter', 'dinner', 'number', 'letter', 'quarter', 'sweater', 'hamper', 'ladder', 'elevator', 'refrigerator', 'calculator', 'tractor', 'floor', 'door', 'motor', 'color', 'dispenser', 'blender', 'toaster', 'dryer', 'washer', 'dishwasher', 'heater', 'burger', 'cracker', 'sticker', 'marker', 'paper', 'newspaper', 'scooter', 'helicopter', 'freighter', 'tanker', 'steamer', 'summer', 'winter', 'october', 'november', 'december', 'september', 'order', 'border', 'cluster', 'layer', 'meter', 'liter', 'timer', 'tiger', 'spider', 'hamster', 'caterpillar', 'copier', 'scanner', 'router', 'server', 'charger', 'speaker', 'burner', 'boiler', 'cellar', 'pitcher', 'saucer', 'platter', 'cooker', 'mixer', 'roller', 'trimmer', 'mower', 'sprinkler', 'fertilizer', 'binder', 'stapler', 'ruler', 'eraser', 'sharpener', 'highlighter', 'calendar', 'chapter', 'semester', 'career', 'offer', 'answer', 'shower', 'power', 'bumper', 'banner', 'trailer', 'camper van', 'diner', 'finger', 'shoulder'}
處尾副 = {'initially', 'originally', 'now', 'today', 'currently', 'already', 'altogether', 'total', 'first', 'yesterday', 'tomorrow', 'then', 'again', 'anymore', 'still', 'left', 'there', 'here', 'combined'}

def 清處(處):
    w = re.sub('\\b(?:at first|at the start|at the beginning|in total|so far|right now|this (?:morning|week|year|month)|last (?:week|year|month|night))$', '', 處.strip(), flags=re.I).split()
    while w and w[-1].lower() in 處尾副:
        w.pop()
    return ' '.join(w)

def 判(主):
    原 = 主.strip()
    名 = re.sub("^(?:The|A|An|His|Her|Their|My|Our|Your|Its|This|That|These|Those|All the|All of the|Some of the|Both|One of the|Another|Each|Every|[A-Z][a-z]+'s|[A-Z][a-z]+ ’s) ", '', 原)
    有限定 = 名 != 原
    低 = 名.lower().split()
    if 'of' in 低[1:] and 低[0] not in 事件詞:
        低 = 低[:低.index('of', 1)]
    out = {'類': '位置', '名': 名, '頭': 低[-1] if 低 else '', '據': '預設（有冠詞的非人名詞 → 地方／容器／機構）'}
    if not 低:
        out.update(類='無', 據='沒有主詞')
        return out
    頭 = 低[-1]
    單 = re.sub('(?<=[a-z])s$', '', 頭) if not 頭.endswith('ss') else 頭
    if re.match('^[A-Z][a-z]+ing\\b', 原) and len(原.split()) >= 2 and (not 有限定):
        out.update(類='事件', 據='動名詞當主詞（Getting the models ready uses up …）')
    elif 低[0] in ('show', 'movie', 'book', 'game', 'store', 'restaurant', 'company', 'film', 'song', 'series', 'team', 'band', 'club') and 名.split()[-1][:1].isupper():
        pass
    elif len(低) >= 2 and 低[-2] in 親屬 | 人詞 and 名.split()[-1][:1].isupper():
        out.update(類='人', 名=名.split()[-1], 據='同位語（關係詞＋名字：Her friend Brock → Brock）')
    elif len(低) == 1 and 頭 in 代名:
        out.update(類='人', 據='代名詞')
    elif ' of ' in ' ' + 名.lower() + ' ' and 低[0] in 事件詞 | {x + 's' for x in 事件詞}:
        out.update(類='事件', 據='事件名詞（… of …）')
    elif 頭 in 事件詞 or 單 in 事件詞:
        out.update(類='事件', 據='事件名詞：' + 頭)
    elif 頭 in 親屬 or 單 in 親屬:
        out.update(類='人', 據='親屬／關係詞')
    elif 頭 in 人詞 or 單 in 人詞:
        out.update(類='人', 據='人的名詞')
    elif 頭 in 動物 or 單 in 動物:
        out.update(類='人', 據='動物（會做動作，當人記）')
    elif re.search('(?:man|woman|men|women|boy|girl|ist|ian|keeper|maker|seller|owner|driver|player|worker|teacher|writer|holder|lover|sitter|walker|rider|watcher|trainer|breeder|catcher|dealer|leader|reader|singer|baker|farmer)$', 單) and 單 not in 非人er and (單 not in ('list', 'wrist', 'mist', 'fist', 'human')):
        out.update(類='人', 據='字尾像人（-man／-ist／-ian／-keeper…）')
    elif not 有限定 and re.fullmatch('(?:(?:Mr|Mrs|Ms|Miss|Dr|Uncle|Aunt|Grandma|Grandpa|Farmer|Coach|Captain|Professor|Officer)\\.? )?[A-Z][a-z]+(?: [A-Z][a-z]+)?', 名) and (頭 not in 事件詞):
        out.update(類='人', 據='專名（沒有冠詞的大寫字）')
    elif not 有限定 and re.fullmatch('[A-Z][a-z]+(?: and [A-Z][a-z]+)+', 名):
        out.update(類='人', 據='並列的專名')
    elif not 有限定:
        out.update(類='人', 據='預設（沒有冠詞 → 當人）')
    return out
if __name__ == '__main__':
    測 = [('Tom', '人'), ('The librarian', '人'), ('A pirate', '人'), ('The neighbor', '人'), ('His brother', '人'), ('An earthquake', '事件'), ('A storm', '事件'), ('The fire', '事件'), ('The school', '位置'), ('A box', '位置'), ('The container', '位置'), ('Mrs. Hilt', '人'), ('The mechanic', '人'), ('Her grandmother', '人'), ('The bakery', '位置'), ('A zookeeper', '人'), ('The printer', '位置'), ('She', '人'), ('Tom and Ann', '人'), ('The dog', '人'), ('A flood', '事件'), ('The store owner', '人'), ('The tower', '位置'), ("Tom's sister", '人'), ('The heavy rain', '事件'), ('A farmer', '人'), ('The class', '位置'), ('My aunt', '人'), ('A bag of chicken', '位置'), ('Her friend Brock', '人'), ('A bird watcher', '人'), ('The show Magic King', '位置'), ('A married couple', '人'), ('The fishermen', '人'), ('A disease', '事件'), ('The basket', '位置'), ('The musicians', '人'), ('A truck', '位置'), ('The team', '位置'), ('The customers', '人'), ('Uncle Bob', '人')]
    錯 = [(a, b, 判(a)) for a, b in 測 if 判(a)['類'] != b]
    for x in 錯:
        print('✗', x)
    print(len(測) - len(錯), '/', len(測))
    print(清處('the choir initially'), '|', 清處('the park at first'), '|', 清處('a box'))
