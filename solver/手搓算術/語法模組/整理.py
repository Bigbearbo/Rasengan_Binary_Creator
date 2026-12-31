# -*- coding: utf-8 -*-
import 整理_單價

def 整理(行們):
    return [*行們, *整理_單價.補(行們)]
