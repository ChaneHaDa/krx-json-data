import json
import os
import requests
from urllib.request import urlopen
import config
import time
from datetime import datetime, timedelta
import sys

BASE_URL = "https://apis.data.go.kr/1160100/GetMarketIndexInfoService_V2"
# (connect, read) 초. 없으면 무응답 서버에서 무한 대기한다.
REQUEST_TIMEOUT = (10, 60)
STOCK_BASE_URL = BASE_URL + "/getStockMarketIndex_V2"
BOND_BASE_URL = BASE_URL + "/getBondMarketIndex_V2"
DP_BASE_URL = BASE_URL + "/getDerivationProductMarketIndex_V2"


def savedata(date, file_paths, url):
    data = get_obj(date, url)
    file_path = file_paths + date + ".json"
    datalist = data.get("response").get("body").get("items").get("item")
    if len(datalist) > 1:
        print("yes!")
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file)
    else:
        print("no!")


def get_obj(date, url, serviceKey=config.API_KEY):
    time.sleep(0.3)
    params = {
        "serviceKey": serviceKey,
        "pageNo": "1",
        "numOfRows": "1000",
        "resultType": "json",
        "basDt": date,
    }

    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    data = json.loads(response.text)

    return data


def get_datas(start, last):
    # 시작일, 종료일 datetime 으로 변환
    start_date = datetime.strptime(start, "%Y%m%d")
    last_date = datetime.strptime(last, "%Y%m%d")

    # 종료일까지 반복
    while start_date <= last_date:
        dates = start_date.strftime("%Y%m%d")
        year = dates[:4]
        stock_dir = f"./Index/STOCK/{year}/"
        bond_dir = f"./Index/BOND/{year}/"
        derivation_dir = f"./Index/DERIVATION/{year}/"

        os.makedirs(stock_dir, exist_ok=True)
        os.makedirs(bond_dir, exist_ok=True)
        os.makedirs(derivation_dir, exist_ok=True)

        savedata(dates, stock_dir, STOCK_BASE_URL)
        savedata(dates, bond_dir, BOND_BASE_URL)
        savedata(dates, derivation_dir, DP_BASE_URL)
        # 하루 더하기
        start_date += timedelta(days=1)


start = sys.argv[1]
last = sys.argv[2]

get_datas(start, last)
