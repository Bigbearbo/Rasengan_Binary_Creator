# -*- coding: utf-8 -*-
import 整理_單價
import 整理_裡面的
import 整理_那堆

def 整理(行們):
    行們 = 整理_裡面的.收起(行們)
    行們 = 整理_那堆.補(行們)
    return [*行們, *整理_單價.補(行們)]
