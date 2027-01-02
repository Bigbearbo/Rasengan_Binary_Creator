# -*- coding: utf-8 -*-
import 整理_一群裡的一個
import 整理_做多少工作
import 整理_兩地相距
import 整理_做好的
import 整理_單價
import 整理_每人做的
import 整理_平分再付
import 整理_工錢
import 整理_接人
import 整理_每次存提
import 整理_裡面的
import 整理_桶裡的
import 整理_買賣
import 整理_箱子裝多少
import 整理_多重
import 整理_那堆
import 整理_那堆變多
import 螺旋語 as 語
from 概念 import 換個叫法

def 新增支們():
    return [整理_工錢, 整理_接人, 整理_做多少工作, 整理_買賣, 整理_每次存提, 整理_那堆變多]

def 整理(行們):
    行們 = 換個叫法.後面叫短了(行們)
    行們 = 整理_做好的.補(行們)
    行們 = 整理_裡面的.收起(行們)
    行們 = 整理_一群裡的一個.收(行們)
    行們 = 整理_桶裡的.補(行們)
    行們 = 整理_那堆.補(行們)
    行們 = [*行們, *整理_兩地相距.補(行們)]
    行們 = [*行們, *整理_箱子裝多少.補(行們)]
    行們 = [*行們, *整理_每人做的.補(行們)]
    行們 = [*行們, *整理_單價.補(行們)]
    行們 = [*行們, *整理_平分再付.補(行們)]
    行們 = [*行們, *整理_多重.補(行們)]
    import 交接
    from 概念 import 字條
    for m in 新增支們():
        名 = m.__name__
        try:
            if getattr(m, '交接版', None) != 交接.版()['起']:
                raise ValueError('沒登記交接版')
            新, _ = 字條.收發(lambda 回: m.補(交接.投影(行們, 新版=True), 回), lambda 條, 另表: 交接.回字條(條, 行們, 另表, 名))
            行們 = 交接.合入(行們, 新, 名)
        except ValueError as e:
            行們 = [*行們, 語.行('丟', 名, str(e), '整理')]
    return 行們
