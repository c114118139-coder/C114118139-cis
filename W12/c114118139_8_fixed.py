import pandas as pd
import numpy as np

# 固定 random seed，確保重現相同結果
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

# 1. 讀取原始資料（不自動把 NULL 或 n/a 轉成 NaN，方便精準依規則處理）
df = pd.read_csv('credit-dirty.csv', keep_default_na=False)
print(f"處理前總列數：{len(df)}")

# 2. ID（空白）：排除，並列出清單
blank_id_mask = df['ID'].str.strip() == ''
excluded_blank_id = df[blank_id_mask].copy()
df_clean = df[~blank_id_mask].copy()
print(f"ID 空白、排除：{len(excluded_blank_id)} 列 (原始索引: {excluded_blank_id.index.tolist()})")

# 3. ID（整列重複）：隔離重複列，保留第一筆
dup_mask = df_clean.duplicated(keep='first')
isolated_duplicates = df_clean[dup_mask].copy()
df_clean = df_clean[~dup_mask].copy()
print(f"整列重複、隔離：{len(isolated_duplicates)} 列 (重複 ID: {isolated_duplicates['ID'].tolist()})")

# 將 ID 轉為整數
df_clean['ID'] = df_clean['ID'].astype(int)

# 4. AGE：-1、unknown、空白都設 NULL
df_clean['AGE'] = df_clean['AGE'].replace({'-1': np.nan, 'unknown': np.nan, '': np.nan})
df_clean['AGE'] = pd.to_numeric(df_clean['AGE']).astype('Int64')

# 5. MARITAL_STATUS：?? 與 NULL 設 NULL；欄位保留
df_clean['MARITAL_STATUS'] = df_clean['MARITAL_STATUS'].replace({'??': np.nan, 'NULL': np.nan, '': np.nan})

# 6. PAY_0：-2、-1、0 等正常代碼保留；late 設 NULL
df_clean['PAY_0'] = df_clean['PAY_0'].replace({'late': np.nan, '': np.nan})
df_clean['PAY_0'] = pd.to_numeric(df_clean['PAY_0']).astype('Int64')

# 7. BILL_AMT1：空白補 0；n/a 設 NULL
df_clean['BILL_AMT1'] = df_clean['BILL_AMT1'].replace({'': '0', 'n/a': np.nan})
df_clean['BILL_AMT1'] = pd.to_numeric(df_clean['BILL_AMT1']).astype('Int64')

# 8. signup_at：轉成 ISO-8601 UTC；not-a-date 設 NULL
def parse_signup_at(val):
    if val == 'not-a-date' or str(val).strip() == '':
        return np.nan
    if val.endswith('Z'):
        dt = pd.to_datetime(val, utc=True)
    elif '+08:00' in val:
        dt = pd.to_datetime(val).tz_convert('UTC')
    else:
        dt = pd.to_datetime(val, format='%m/%d/%Y').tz_localize('Asia/Taipei').tz_convert('UTC')
    return dt.strftime('%Y-%m-%dT%H:%M:%SZ')

df_clean['signup_at'] = df_clean['signup_at'].apply(parse_signup_at)

# 9. default & LEAK_FUTURE_DEFAULT：轉為整數保留
df_clean['default'] = df_clean['default'].astype(int)
df_clean['LEAK_FUTURE_DEFAULT'] = df_clean['LEAK_FUTURE_DEFAULT'].astype(int)

# 10. 匯出檔案到同一個資料夾
df_clean.to_csv('credit-clean.csv', index=False)
excluded_blank_id.to_csv('excluded_blank_id.csv', index=True, index_label='original_row_index')
isolated_duplicates.to_csv('isolated_duplicates.csv', index=True, index_label='original_row_index')

print(f"\n處理後總列數：{len(df_clean)}")
key_cols = ['ID', 'PAY_0', 'default']
missing_rate = df_clean[key_cols].isna().any(axis=1).mean()
print(f"關鍵欄位 {key_cols} missing_rate：{missing_rate:.4f} ({missing_rate * 100:.2f}%)")
print("各欄位空值比例：")
for col in df_clean.columns:
    print(f"  {col}: {round(df_clean[col].isna().mean(), 4)}")
