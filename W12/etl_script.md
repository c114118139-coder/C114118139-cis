import pandas as pd

import numpy as np



RANDOM\_SEED = 42  # 固定 seed，任何隨機步驟都要用它，確保可重現

np.random.seed(RANDOM\_SEED)



\# 讀取原始資料（不自動轉換 NA，避免 'NULL' 或 'n/a' 被提前吃掉）

df = pd.read\_csv("credit-dirty.csv", keep\_default\_na=False)

print(f"處理前總列數：{len(df)}")



\# 1. ID（空白）：排除，並列出清單

blank\_id\_mask = df\["ID"].str.strip() == ""

excluded\_blank\_id = df\[blank\_id\_mask].copy()

df = df\[\~blank\_id\_mask].copy()

print(f"排除 ID 空白：{len(excluded\_blank\_id)} 列（原因：無 ID 無法與銀行還款紀錄對帳）")

print(f"排除的原始列索引清單：{excluded\_blank\_id.index.tolist()}")



\# 2. ID（整列重複）：隔離重複列，保留第一筆

dup\_mask = df.duplicated(keep="first")

isolated\_duplicates = df\[dup\_mask].copy()

df = df\[\~dup\_mask].copy()

print(f"隔離整列重複：{len(isolated\_duplicates)} 列（原因：同一批資料重複匯出，保留第一筆不損失資訊）")

print(f"被隔離的重複 ID 清單：{isolated\_duplicates\['ID'].tolist()}")



\# ID 轉為整數型別

df\["ID"] = df\["ID"].astype(int)



\# 3. AGE：-1、unknown、空白都設 NULL，並轉為可空整數型別

df\["AGE"] = df\["AGE"].replace({"-1": np.nan, "unknown": np.nan, "": np.nan})

df\["AGE"] = pd.to\_numeric(df\["AGE"]).astype("Int64")



\# 4. MARITAL\_STATUS：?? 與 NULL 設 NULL；欄位保留（依法規不得用於模型）

df\["MARITAL\_STATUS"] = df\["MARITAL\_STATUS"].replace({"??": np.nan, "NULL": np.nan, "": np.nan})



\# 5. PAY\_0：-2、-1、0 等正常代碼保留；late 設 NULL，並轉為可空整數型別

df\["PAY\_0"] = df\["PAY\_0"].replace({"late": np.nan, "": np.nan})

df\["PAY\_0"] = pd.to\_numeric(df\["PAY\_0"]).astype("Int64")



\# 6. BILL\_AMT1：空白補 0（新戶尚未出帳）；n/a 設 NULL（系統同步失敗）

df\["BILL\_AMT1"] = df\["BILL\_AMT1"].replace({"": "0", "n/a": np.nan})

df\["BILL\_AMT1"] = pd.to\_numeric(df\["BILL\_AMT1"]).astype("Int64")



\# 7. signup\_at：轉成 ISO-8601 UTC；not-a-date 設 NULL

def parse\_signup\_at(val):

&#x20;   if val == "not-a-date" or str(val).strip() == "":

&#x20;       return np.nan

&#x20;   if val.endswith("Z"):

&#x20;       dt = pd.to\_datetime(val, utc=True)

&#x20;   elif "+08:00" in val:

&#x20;       dt = pd.to\_datetime(val).tz\_convert("UTC")

&#x20;   else:

&#x20;       dt = pd.to\_datetime(val, format="%m/%d/%Y").tz\_localize("Asia/Taipei").tz\_convert("UTC")

&#x20;   return dt.strftime("%Y-%m-%dT%H:%M:%SZ")



df\["signup\_at"] = df\["signup\_at"].apply(parse\_signup\_at)



\# 8. default 與 LEAK\_FUTURE\_DEFAULT：轉為整數保留（LEAK\_FUTURE\_DEFAULT 標記 W14 選特徵時排除）

df\["default"] = df\["default"].astype(int)

df\["LEAK\_FUTURE\_DEFAULT"] = df\["LEAK\_FUTURE\_DEFAULT"].astype(int)



\# 印出處理後統計與缺漏率檢核

print(f"\\n處理後總列數：{len(df)}")

key\_cols = \["ID", "PAY\_0", "default"]

missing\_rate = df\[key\_cols].isna().any(axis=1).mean()

print(f"關鍵欄位 {key\_cols} missing\_rate：{missing\_rate:.4f} ({missing\_rate \* 100:.2f}%)")

print("各欄位空值比例：")

for col in df.columns:

&#x20;   print(f"  {col}: {df\[col].isna().mean():.4f}")



\# 輸出檔案（包含所有欄位，空值輸出為標準 CSV 空字串）

df.to\_csv("credit-clean.csv", index=False)

