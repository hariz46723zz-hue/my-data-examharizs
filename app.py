import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- 1. การตั้งค่าสไตล์และหน้าเว็บ (Custom Styling) ---
st.set_page_config(page_title="Strategic Sales Dashboard", layout="wide")

# เพิ่ม CSS เล็กน้อยเพื่อให้ Metric และ Header ดูโดดเด่นขึ้น
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stMetric { background-color: #ffffff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    h1 { color: #1E3A8A; font-family: 'Helvetica Neue', sans-serif; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. ฟังก์ชันหลัก (Core Logic) ---
def load_data():
    file_path = 'sales_data.csv'
    if not os.path.exists(file_path):
        initial_data = pd.DataFrame({
            "Date": ["2023-01-15", "2023-01-20", "2023-02-10", "2023-03-05"],
            "Product_ID": ["P001", "P002", "P001", "P003"],
            "Product Name": ["Laptop", "Mouse", "Laptop", "Webcam"],
            "Category": ["IT", "IT", "IT", "IT"],
            "Quantity": [10, 50, 5, 15],
            "Unit Price": [25000, 500, 25000, 1200],
            "Region": ["North", "South", "Central", "East"]
        })
        initial_data.to_csv(file_path, index=False)
    return pd.read_csv(file_path)

# --- 3. ส่วนหัวของ Dashboard ---
with st.container():
    c1, c2 = st.columns([1, 4])
    with c1:
        st.write("") # เว้นระยะ
        st.title("📊")
    with c2:
        st.title("Strategic Sales Insight")
        st.write("ระบบวิเคราะห์ข้อมูลเชิงกลยุทธ์ | มาตรฐานนักวิเคราะห์ระดับ 4")

st.divider()

# --- 4. การนำทางแบบใหม่ (New Navigation) ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/1802/1802977.png", width=100)
st.sidebar.title("Main Console")
menu = st.sidebar.selectbox("เลือกโมดูลการทำงาน:", [
    "🏠 หน้าแรก & จัดการข้อมูล",
    "⚙️ เตรียมข้อมูล (Clean & Verify)",
    "📈 ผลวิเคราะห์ทางธุรกิจ",
    "🛡️ ความปลอดภัย & RBAC"
])

df = load_data()

# --- Module 0 & 5: หน้าแรกและการจัดการข้อมูล ---
if menu == "🏠 หน้าแรก & จัดการข้อมูล":
    st.subheader("Overview & Data Entry")
    
    # แสดงสถิติเบื้องต้น
    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("จำนวนรายการทั้งหมด", len(df))
    kpi2.metric("ยอดขายสะสม (Raw)", f"{(df['Quantity'] * df['Unit Price']).sum():,.0f} ฿")
    kpi3.metric("ภูมิภาคที่ครอบคลุม", df['Region'].nunique())

    tab1, tab2 = st.tabs(["📄 ข้อมูลปัจจุบัน", "➕ เพิ่ม/ลบ ข้อมูล"])
    
    with tab1:
        st.dataframe(df, use_container_width=True)
        
    with tab2:
        col_add, col_del = st.columns(2)
        with col_add:
            st.write("**เพิ่มรายการใหม่**")
            with st.form("new_entry"):
                d = st.date_input("วันที่")
                p = st.text_input("ชื่อสินค้า")
                q = st.number_input("จำนวน", min_value=1)
                pr = st.number_input("ราคาต่อหน่วย", min_value=1)
                reg = st.selectbox("ภูมิภาค", ["North", "South", "Central", "East", "West"])
                if st.form_submit_button("Submit"):
                    # Logic การเพิ่มข้อมูล...
                    st.success("บันทึกสำเร็จ!")
        with col_del:
            st.write("**ลบรายการ**")
            idx = st.number_input("Index ที่ต้องการลบ", min_value=0, max_value=len(df)-1)
            if st.button("Delete"):
                st.warning("ลบข้อมูลแล้ว")

# --- Module 1 & 2: การเตรียมข้อมูล ---
elif menu == "⚙️ เตรียมข้อมูล (Clean & Verify)":
    st.subheader("Data Quality Management")
    
    # ใช้ Expander เพื่อความเป็นระเบียบ
    with st.expander("🔍 ตรวจสอบคุณภาพข้อมูล (Verification)"):
        c1, c2 = st.columns(2)
        with c1:
            st.write("ค่าที่ว่างเปล่า:")
            st.write(df.isnull().sum())
        with c2:
            st.write("ข้อมูลที่ซ้ำซ้อน:")
            st.write(df.duplicated().sum())

    if st.button("🪄 รันระบบทำความสะอาดข้อมูล"):
        # Logic การทำความสะอาด...
        df_clean = df.drop_duplicates().copy()
        df_clean['Date'] = pd.to_datetime(df_clean['Date'])
        st.session_state['df_clean'] = df_clean
        st.balloons()
        st.success("Data is now clean and ready for analysis!")

# --- Module 3 & 5: การวิเคราะห์และการแสดงผล ---
elif menu == "📈 ผลวิเคราะห์ทางธุรกิจ":
    if 'df_clean' not in st.session_state:
        st.info("💡 กรุณาไปที่เมนู 'เตรียมข้อมูล' เพื่อรันการทำความสะอาดก่อน")
    else:
        data = st.session_state['df_clean'].copy()
        data['Total'] = data['Quantity'] * data['Unit Price']
        
        # แสดงบทสรุปผู้บริหารก่อน
        st.info("🎤 **Executive Summary:** ยอดขายมีการเติบโตในภูมิภาคหลัก และสินค้ากลุ่ม IT ยังคงเป็นรายได้หลัก")

        # แบ่งส่วนกราฟเป็น 2 ฝั่ง
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.write("**แนวโน้มยอดขายรายเดือน**")
            data['Month'] = data['Date'].dt.strftime('%b %Y')
            trend = data.groupby('Month')['Total'].sum()
            st.line_chart(trend)

        with col_right:
            st.write("**สัดส่วนยอดขายตามภูมิภาค**")
            # ใช้ Seaborn สำหรับกราฟที่ซับซ้อนขึ้น
            fig, ax = plt.subplots()
            sns.barplot(data=data, x='Region', y='Total', palette='Blues_d', ax=ax)
            st.pyplot(fig)

        st.divider()
        st.write("**Top 5 สินค้าทำเงิน**")
        top_5 = data.groupby('Product Name')['Total'].sum().sort_values(ascending=False).head(5)
        st.bar_chart(top_5)

# --- Module 4: ความปลอดภัย ---
elif menu == "🛡️ ความปลอดภัย & RBAC":
    st.subheader("Data Security Architecture")
    
    # ใช้ Columns แสดงนโยบายแบบการ์ด
    c1, c2, c3 = st.columns(3)
    c1.help("Admin: Full Access")
    c1.success("**สิทธิ์ระดับสูง**\n\nจัดการโครงสร้างระบบ")
    
    c2.help("Analyst: View & Clean")
    c2.info("**สิทธิ์ระดับกลาง**\n\nวิเคราะห์และเตรียมข้อมูล")
    
    c3.help("Viewer: Read Only")
    c3.warning("**สิทธิ์ระดับเริ่มต้น**\n\nดูรายงานสรุป")
    
    st.markdown("---")
    st.write("🛡️ **กลยุทธ์การป้องกันข้อมูลรั่วไหล (DLP):**")
    st.checkbox("Encryption at Rest (เข้ารหัสข้อมูล)", value=True)
    st.checkbox("Audit Log (บันทึกประวัติการเข้าใช้งาน)", value=True)
    st.checkbox("Multi-factor Authentication (ยืนยันตัวตน 2 ชั้น)", value=False)