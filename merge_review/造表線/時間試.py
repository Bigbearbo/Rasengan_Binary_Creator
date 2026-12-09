# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
題 = [('On Tuesday Hallie works for 5 hours. On Wednesday Hallie works for 7 hours. How many hours does Hallie work?', 12), ('David spent 15 minutes on his math homework. David spent 18 minutes on his spelling homework. How many minutes did David spend on homework?', 33), ('Samantha sleeps 30 minutes. How many minutes does Samantha sleep?', 30), ('The first video is 2 minutes long. The second video is 5 minutes long. How many minutes are the videos in total?', 7), ('A playlist has 25 songs. Each song is 3 minutes long. How many minutes is the playlist?', 75), ('Kimiko watched a video that is 4 minutes 30 seconds. How many seconds did Kimiko watch?', 270), ('Mia jogged for 1 hour and 30 minutes. How many minutes did Mia jog?', 90), ('Ben read for 2 hours. Ben read for 45 minutes. How many minutes did Ben read?', 165), ('Lia practiced piano for 40 minutes. Lia has 6 books. How many books does Lia have?', 6), ('Tom sold 5 cars for 3 days. How many cars did Tom sell?', 5)]
c = [0, 0, 0]
for q, a in 題:
    v, t = Z2.解(q)
    ok = v is None and a is None or (v is not None and a is not None and (float(v) == a))
    c[0 if ok else 1 if v is None else 2] += 1
    print('對' if ok else '棄' if v is None else '錯', v, a, '|', q[:75], '' if ok else '| ' + t.split(chr(10))[0][:60])
print('對', c[0], '棄', c[1], '錯', c[2], '/', len(題))
