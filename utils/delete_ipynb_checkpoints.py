# -*- coding: utf-8 -*-
"""
Created on Fri Oct  7 00:46:52 2022

@author: zjy
"""
#删除指定目录下的所有.ipynb_checkpoints或__pycache__缓存文件
import os,shutil
path='../' #从哪一层目录开始寻找并删除缓存文件
for root, dirs, files in os.walk(path):
	if '.ipynb_checkpoints' in root or '__pycache__' in root:
		print(f'删除{root}')
		shutil.rmtree(root)
print('删除完成！')