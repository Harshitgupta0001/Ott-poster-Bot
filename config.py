

import re, time, os
from os import environ


id_pattern = re.compile(r'^.\d+$')

AUTH_CHANNEL = [int(ch) if id_pattern.search(ch) else ch for ch in environ.get('AUTH_CHANNEL', '-1002166149059').split()] # give channel id with seperate space. Ex : ('-10073828 -102782829 -1007282828')

class HgBotz(object):
    
    
    API_ID = os.environ.get("API_ID", "25492855")
    API_HASH = os.environ.get("API_HASH", "61876db014de51a4ace6b169608be4f1")
    BOT_TOKEN = os.environ.get("BOT_TOKEN", "8445467749:AAH_tOGT0clM1Zy9wpKYREfpDIMZ5VxX69A")

    LOG_CHANNEL = os.environ.get("LOG_CHANNEL", "-1002751261533")
    premiumlog = os.environ.get("premiumlog", "-1002877176825")

    # wes response configuration
    BOT_UPTIME = time.time()
    PORT = int(os.environ.get("PORT", "8080"))

    # force subs channel ( required.. 😥)
    FORCE_SUB = os.environ.get("FORCE_SUB", "hgbotz") 
    
    # database config ( required.. 😥)
    DB_NAME = os.environ.get("DB_NAME", "PaidRiya")     
    DB_URL = os.environ.get("DB_URL", "mongodb+srv://riyachatbot:TuWk9oyXKqcfZkiZ@cluster0.wknsbk7.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")


    # sticker Id
    STICKER_ID = os.environ.get("STICKER_ID", "CAACAgIAAxkBAAELFqBllhB70i13m-woXeIWDXU6BD2j7wAC9gcAAkb7rAR7xdjVOS5ziTQE")

    # admin id  ( required.. 😥)
    ADMIN = [int(admin) if id_pattern.search(admin) else admin for admin in os.environ.get('ADMIN', '6359874284 7609503336').split()]
    







