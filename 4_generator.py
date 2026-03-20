import pandas as pd
import numpy as np
import time
import os

for folder in ["temp_input", "stream_input"]:
    if not os.path.exists(folder):
        os.makedirs(folder)

print(">>> Đang mở hồ sơ tội phạm gốc (creditcard.csv)...")
df_real = pd.read_csv("creditcard.csv")
real_frauds = df_real[df_real['Class'] == 1].drop(columns=['Class']).copy()
real_frauds_list = real_frauds.to_dict('records')
print(f">>> Đã nạp thành công {len(real_frauds_list)} kịch bản lừa đảo thật!")

print(">>> Bắt đầu mô phỏng luồng giao dịch...")
batch_id = 0

while True:
    n_rows = 5
    data = {f'V{i}': np.random.normal(0, 1, n_rows) for i in range(1, 29)}
    data['Time'] = [time.time()] * n_rows
    data['Amount'] = np.random.uniform(5, 500, n_rows)
    df = pd.DataFrame(data)
    
    if np.random.rand() > 0.7:
        true_fraud = np.random.choice(real_frauds_list)
        
        for i in range(1, 29):
            df.at[0, f'V{i}'] = true_fraud[f'V{i}']
        df.at[0, 'Amount'] = true_fraud['Amount']
        df.at[0, 'Time'] = time.time() 
        
        print(f"🚨 [CÓ GIAN LẬN THẬT] Đã tiêm mã độc vào Đợt {batch_id}")
    else:
        print(f"✅ [An toàn] Đã ném vào Đợt {batch_id}")

    cols = ['Time'] + [f'V{i}' for i in range(1, 29)] + ['Amount']
    df = df[cols]
    
    temp_file = f"temp_input/batch_{batch_id}.csv"
    final_file = f"stream_input/batch_{batch_id}.csv"
    
    df.to_csv(temp_file, index=False, header=False)
    os.rename(temp_file, final_file)
    
    batch_id += 1
    time.sleep(2)