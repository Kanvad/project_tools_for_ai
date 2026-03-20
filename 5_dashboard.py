import streamlit as st
import pandas as pd
import glob
import time
import random
import altair as alt
import csv
import os

st.set_page_config(layout="wide", page_title="Hệ thống Anti-Fraud", page_icon="🛡️")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("<h2 style='text-align: center;'>🏦 NỀN TẢNG AI CHỐNG GIAN LẬN</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'>Hệ thống giám sát gian lận thẻ tín dụng nội bộ</p>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("👤 Tên đăng nhập")
            password = st.text_input("🔑 Mật khẩu", type="password")
            submit_btn = st.form_submit_button("Đăng nhập hệ thống", use_container_width=True)
            
            if submit_btn:
                if username == "admin" and password == "123456":
                    st.session_state.logged_in = True
                    st.success("Đăng nhập thành công! Đang vào hệ thống...")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Sai Tên đăng nhập hoặc Mật khẩu. Vui lòng thử lại!")
                    
    # Lệnh chặn: Dừng toàn bộ code phía dưới nếu chưa đăng nhập thành công
    st.stop()

try:
    customers_df = pd.read_csv("customer_data.csv")
except:
    st.error("Không tìm thấy file customer_data.csv. Vui lòng chạy lại file 6_create_customers.py trước.")
    st.stop()

def get_customer_profile(tx_row):
    tx_time = tx_row['Time']
    random.seed(int(tx_time)) 
    
    random_idx = random.randint(0, len(customers_df) - 1)
    customer_info = customers_df.iloc[random_idx]
    ip_address = f"{random.randint(11, 220)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 255)}"
    
    reasons = []
    
    if tx_row['V14'] < -5.0:
        reasons.append("Mã độc (Skimming) can thiệp vào thiết bị quẹt thẻ POS.")
    if tx_row['V10'] < -5.0:
        reasons.append("Sai lệch định vị địa lý (Impossible Travel) - Vị trí quẹt thẻ cách xa nơi cư trú.")
    if tx_row['V4'] > 5.0:
        reasons.append("Hành vi mua sắm thay đổi đột ngột, nghi ngờ tài khoản bị chiếm đoạt (Account Takeover).")
    if tx_row['V12'] < -5.0:
        reasons.append("Phát hiện mạng lưới Botnet liên tục thử nghiệm thẻ (Card Testing) trước khi giao dịch.")
    if tx_row['Amount'] > 1000:
        reasons.append("Giá trị thanh toán lớn bất thường, vượt quá hạn mức tiêu dùng thường xuyên của chủ thẻ.")
        
    if not reasons:
        reasons.append("Phát hiện mẫu hình giao dịch bất thường (Anomaly Detection) qua mạng nơ-ron.")

    final_reason = "\n".join([f"🔸 {r}" for r in reasons])

    return {
        "Mã KH": f"CUST-{random.randint(10000, 99999)}",
        "Tên KH": customer_info['Name'],
        "Số thẻ": f"4221 **** **** {random.randint(1000, 9999)}",
        "Vị trí quẹt thẻ": customer_info['Location'],
        "Địa chỉ IP": ip_address,
        "Mức độ rủi ro": random.choice(["Cao", "Rất Cao", "Nghiêm trọng"]),
        "Lý do": final_reason
    }

st.sidebar.title("⚙️ Bảng Điều Khiển")
st.sidebar.markdown("**👤 Người dùng: Admin**")
if st.sidebar.button("Đăng xuất", use_container_width=True):
    if 'logged_in' in st.session_state:
        st.session_state.logged_in = False
    st.success("Đã đăng xuất thành công!")
    time.sleep(1)
    st.rerun()

auto_refresh = st.sidebar.checkbox("Bật tự động cập nhật (Real-time)", value=True)
st.sidebar.markdown("---")
st.sidebar.info("Hệ thống tự động giải thích nguyên nhân gian lận dựa trên trọng số của các biến PCA.")

files = glob.glob("stream_output/*.csv")
df = pd.DataFrame() 

if files:
    df_list = []
    for f in files:
        try:
            temp = pd.read_csv(f, header=None, names=["Time", "Amount", "V4", "V10", "V12", "V14", "Prediction"])
            df_list.append(temp)
        except: pass
    if df_list:
        df = pd.concat(df_list, ignore_index=True)
        df = df.sort_values("Time", ascending=False)
        df['Time_Display'] = pd.to_datetime(df['Time'], unit='s') + pd.Timedelta(hours=7)

st.sidebar.markdown("---")
st.sidebar.title("🛠️ Tra soát Khiếu nại")

missed_tx = st.sidebar.text_input("🔍 Nhập Mã Giao Dịch (VD: TX-177...):")

if missed_tx:
    if not df.empty:
        # 1. Tạo cột ID ảo để tìm kiếm trong bộ nhớ
        search_df = df.copy()
        search_df['Mã Giao Dịch (ID)'] = search_df['Time'].apply(lambda x: f"TX-{int(x)}")
        
        # 2. Tìm kiếm mã giao dịch bạn vừa nhập
        result = search_df[search_df['Mã Giao Dịch (ID)'] == missed_tx]
        
        if not result.empty:
            tx_info = result.iloc[0]
            
            # 3. HIỂN THỊ XEM TRƯỚC (PREVIEW)
            st.sidebar.info(
                f"**👁️ XEM TRƯỚC GIAO DỊCH:**\n\n"
                f"🕒 **Giờ quẹt thẻ:** {tx_info['Time_Display'].strftime('%H:%M:%S')}\n\n"
                f"💵 **Số tiền:** ${tx_info['Amount']:.2f}\n\n"
                f"🤖 **AI đang chấm là:** {'🚨 Gian lận' if tx_info['Prediction'] == 1.0 else '✅ Bình thường'}"
            )
            
            # 4. Chỉ cho phép Đánh dấu nếu AI đang chấm sai (Bình thường)
            if tx_info['Prediction'] == 0.0:
                if st.sidebar.button("🚨 Xác nhận: Lọt lưới -> Đánh dấu Gian lận", type="primary", use_container_width=True):
                    # Ghi file csv
                    feedback_file = "feedback_data.csv"
                    file_exists = os.path.isfile(feedback_file)
                    with open(feedback_file, mode='a', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        if not file_exists:
                            writer.writerow(['Transaction_ID', 'New_Label', 'Report_Time'])
                        writer.writerow([missed_tx, 'Gian lận (1.0)', time.strftime('%Y-%m-%d %H:%M:%S')])
                    
                    st.sidebar.success(f"✅ Đã lưu {missed_tx} vào kho Retrain!")
            else:
                st.sidebar.warning("Giao dịch này AI đã bắt đúng là Gian lận rồi, không cần khiếu nại!")
        else:
            st.sidebar.error("❌ Không tìm thấy mã này. Hãy thử lại!")

st.title("🛡️ HỆ THỐNG GIÁM SÁT GIAN LẬN THẺ TÍN DỤNG")

if not df.empty:
    total = len(df)
    frauds_df = df[df['Prediction'] == 1.0]
    frauds_count = len(frauds_df)
    
    tab1, tab2 = st.tabs(["📊 TỔNG QUAN REAL-TIME", "🚨 HỒ SƠ ĐIỀU TRA GIAN LẬN"])
    
    with tab1:
        kpi1, kpi2, kpi3 = st.columns(3)
        kpi1.metric("💳 Tổng giao dịch đã quét", total)
        kpi2.metric("🚨 Số vụ Gian lận", frauds_count, delta_color="inverse")
        kpi3.metric("✅ Số vụ An toàn", total - frauds_count, delta_color="normal")
        
        st.markdown("---")
        col_table, col_chart = st.columns(2)
        
        with col_table:
            st.markdown("**15 Giao dịch mới nhất**")
            display_df = df.head(15).copy()    
            display_df['Mã GD'] = display_df['Time'].apply(lambda x: f"TX-{int(x)}")            
            display_df['Giờ'] = display_df['Time_Display'].dt.strftime('%H:%M:%S')
            display_df['Số tiền'] = display_df['Amount'].apply(lambda x: f"${x:,.2f}")
            display_df['Trạng thái'] = display_df['Prediction'].apply(lambda x: "🚨 Gian lận" if x == 1.0 else "✅ Bình thường")            
            columns_to_show = ['Mã GD', 'Giờ', 'Số tiền', 'Trạng thái']            
            # columns_to_show = ['Mã GD', 'Giờ', 'Số tiền', 'V4', 'V10', 'V12', 'V14', 'Trạng thái'])
            
            st.dataframe(display_df[columns_to_show], hide_index=True, use_container_width=True)
        with col_chart:
            st.markdown("**Biểu đồ phân tán dòng tiền (50 GD gần nhất)**")
            chart_df = df.head(50).copy()
            
            # Gán nhãn rõ ràng
            chart_df['Trạng thái'] = chart_df['Prediction'].apply(lambda x: "Gian lận" if x == 1.0 else "Bình thường")
            
            c = alt.Chart(chart_df).mark_circle(size=80).encode(
                x=alt.X('Time_Display:T', title='Thời gian'),
                y=alt.Y('Amount:Q', title='Số tiền ($)'),
                color=alt.Color('Trạng thái:N', scale=alt.Scale(
                    domain=['Bình thường', 'Gian lận'], 
                    range=['#0068C9', '#FF2B2B'] # KHÓA CỨNG: Bình thường là Xanh, Gian lận là Đỏ
                )),
                tooltip=['Trạng thái:N', 'Amount:Q', 'Time_Display:T'] # Hiển thị thông tin khi rê chuột
            ).interactive()
            
            st.altair_chart(c, use_container_width=True)

    with tab2:
        if frauds_count == 0:
            st.success("Hiện tại chưa phát hiện giao dịch gian lận nào.")
        else:
            st.error(f"⚠️ Cảnh báo: Đã phát hiện {frauds_count} giao dịch gian lận cần xử lý!")
            
            f_display = frauds_df.copy()
            f_display['Mã Giao Dịch (ID)'] = f_display['Time'].apply(lambda x: f"TX-{int(x)}")
            f_display['Giờ'] = f_display['Time_Display'].dt.strftime('%H:%M:%S')
            f_display['Số tiền'] = f_display['Amount'].apply(lambda x: f"${x:,.2f}")
            
            st.markdown("### 🔍 Tra cứu hồ sơ chi tiết")
            tx_ids = f_display['Mã Giao Dịch (ID)'].tolist()

            if 'locked_tx' not in st.session_state:
                st.session_state.locked_tx = tx_ids[0] if tx_ids else None
    
            default_index = 0
            if st.session_state.locked_tx in tx_ids:
                default_index = tx_ids.index(st.session_state.locked_tx)
    
            selected_tx = st.selectbox(
            "Chọn Mã Giao Dịch để xem hồ sơ khách hàng và lý do cảnh báo:", 
                tx_ids,
                index=default_index
            )

            st.session_state.locked_tx = selected_tx
            
            if selected_tx:
                tx_info = f_display[f_display['Mã Giao Dịch (ID)'] == selected_tx].iloc[0]
                customer = get_customer_profile(tx_info)
                
                col_info1, col_info2 = st.columns([1, 1.2])
                with col_info1:
                    st.info(f"**👤 THÔNG TIN KHÁCH HÀNG:**\n\n"
                            f"- **Họ và tên:** {customer['Tên KH']}\n"
                            f"- **Mã số KH:** {customer['Mã KH']}\n"
                            f"- **Số thẻ tín dụng:** {customer['Số thẻ']}\n"
                            f"- **Vị trí quẹt thẻ:** {customer['Vị trí quẹt thẻ']}")
                with col_info2:
                    st.warning(f"**🚨 CHI TIẾT CẢNH BÁO:**\n\n"
                               f"- **Số tiền giao dịch:** {tx_info['Số tiền']}\n"
                               f"- **Địa chỉ IP thực hiện:** {customer['Địa chỉ IP']}\n"
                               f"- **Mức độ rủi ro:** {customer['Mức độ rủi ro']}!\n\n"
                               f"**🧠 AI CHẨN ĐOÁN NGUYÊN NHÂN:**\n\n"
                               f"{customer['Lý do']}")

if auto_refresh:
    time.sleep(1.5)
    st.rerun()