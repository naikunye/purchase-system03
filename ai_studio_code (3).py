import streamlit as st
import pandas as pd
import os
import base64
from datetime import datetime

# === 1. 深度 UI 定制 (强制苹果风) ===
st.set_page_config(page_title="探行智能代采系统", layout="wide", page_icon="🛍️")

# 将图片转换为 Base64，以确保在 HTML 中完美显示
def get_image_base64(path):
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode()
    return f"data:image/jpeg;base64,{encoded_string}"

# CSS 样式注入：覆盖 Streamlit 原生样式
st.markdown("""
<style>
    /* 1. 全局字体与背景 - 强制亮色模式 */
    .stApp {
        background-color: #F5F5F7 !important; /* Apple 浅灰背景 */
        color: #1D1D1F !important;
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif !important;
    }

    /* 2. 隐藏 Streamlit 默认的顶部栏和汉堡菜单 */
    header {visibility: hidden;}
    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E5E5E5;
        box-shadow: 2px 0 12px rgba(0,0,0,0.02);
    }

    /* 3. 卡片组件设计 (核心) */
    .product-card {
        background: #FFFFFF;
        border-radius: 18px;
        padding: 0; /* 内部无内边距，为了图片贴边 */
        margin-bottom: 24px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.04); /* 高级柔和阴影 */
        transition: all 0.3s ease;
        border: 1px solid rgba(0,0,0,0.02);
        overflow: hidden; /* 保证图片圆角 */
    }
    .product-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.08);
    }

    /* 图片容器 */
    .img-container {
        width: 100%;
        height: 200px;
        background-color: #FAFAFA;
        display: flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        border-bottom: 1px solid #F0F0F0;
    }
    .img-container img {
        width: 100%;
        height: 100%;
        object-fit: cover; /* 保持比例填充 */
    }

    /* 内容区域 */
    .card-content {
        padding: 20px;
    }

    /* 标题与标签 */
    .card-title {
        font-size: 17px;
        font-weight: 600;
        color: #1D1D1F;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .card-sku {
        font-size: 13px;
        color: #86868B;
        margin-bottom: 12px;
    }

    /* 价格区域 */
    .price-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px solid #F5F5F7;
    }
    .usd-price {
        font-size: 12px;
        color: #86868B;
    }
    .cny-price {
        font-size: 18px;
        font-weight: 700;
        color: #1D1D1F;
    }
    
    /* 利润标签 */
    .profit-badge {
        font-size: 12px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 20px;
    }
    .profit-high { background: #E8FAE9; color: #1B5E20; } /* 绿色 */
    .profit-low { background: #FFF3E0; color: #E65100; }  /* 橙色 */
    .profit-loss { background: #FFEBEE; color: #C62828; }  /* 红色 */

    /* 4. 仪表盘 KPI 卡片 */
    .kpi-box {
        background: #FFFFFF;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
        text-align: center;
    }
    .kpi-title { font-size: 13px; color: #86868B; margin-bottom: 5px; }
    .kpi-value { font-size: 24px; font-weight: 700; color: #1D1D1F; }

    /* 输入框美化 */
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 1px solid #E5E5E5;
        padding: 10px;
    }
    .stSelectbox>div>div>div {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# === 2. 后端逻辑 ===
DATA_FILE = 'data_pro.csv'
IMG_DIR = 'images'

if not os.path.exists(IMG_DIR):
    os.makedirs(IMG_DIR)

def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=[
            "ID", "商品名称", "图片路径", "规格", "平台", 
            "美元原价", "汇率", "人民币成本", "代采售价", "利润", 
            "利润率", "物流状态", "录入时间"
        ])
        df.to_csv(DATA_FILE, index=False)
    return pd.read_csv(DATA_FILE)

def save_image(uploaded_file):
    if uploaded_file is None:
        return ""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_ext = uploaded_file.name.split('.')[-1]
    file_path = os.path.join(IMG_DIR, f"{timestamp}.{file_ext}")
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

# === 3. 侧边栏：极简录入表单 ===
st.sidebar.markdown("## 🛍️ 新增代采")
st.sidebar.markdown("<div style='color:#86868b; font-size:12px; margin-bottom:20px'>美淘 / 代购 / 采购录入</div>", unsafe_allow_html=True)

with st.sidebar.form("add_form", clear_on_submit=True):
    # 图片
    uploaded_file = st.file_uploader("商品图片", type=['png', 'jpg', 'jpeg'])
    
    # 基础信息
    p_name = st.text_input("商品名称", placeholder="例如: Lamer 面霜 60ml")
    p_sku = st.text_input("规格", placeholder="Sku / 颜色 / 尺码")
    p_platform = st.selectbox("采购平台", ["Amazon", "Costco", "Sephora", "eBay", "BestBuy", "Target", "官网", "其他"])
    
    st.markdown("---")
    st.markdown("**💰 价格计算 (USD ➡️ CNY)**")
    
    col_rate, col_usd = st.columns(2)
    with col_rate:
        rate = st.number_input("汇率", value=7.25, step=0.01)
    with col_usd:
        usd = st.number_input("美元价 ($)", min_value=0.0, step=1.0)
        
    cny_cost = usd * rate
    # 实时显示成本提示
    st.markdown(f"<div style='text-align:right; color:#86868b; font-size:12px'>约合成本: ¥{cny_cost:.2f}</div>", unsafe_allow_html=True)
    
    sell = st.number_input("客户售价 (¥)", min_value=0.0, step=10.0)
    
    submitted = st.form_submit_button("确认录入", type="primary")

    if submitted and p_name:
        img_path = save_image(uploaded_file)
        profit = sell - cny_cost
        margin = (profit / sell * 100) if sell > 0 else 0
        
        new_row = {
            "ID": datetime.now().strftime("%f"),
            "商品名称": p_name,
            "图片路径": img_path,
            "规格": p_sku,
            "平台": p_platform,
            "美元原价": usd,
            "汇率": rate,
            "人民币成本": round(cny_cost, 2),
            "代采售价": sell,
            "利润": round(profit, 2),
            "利润率": round(margin, 1),
            "物流状态": "待采购",
            "录入时间": datetime.now().strftime("%Y-%m-%d")
        }
        df = load_data()
        df = pd.concat([pd.DataFrame([new_row]), df], ignore_index=True)
        df.to_csv(DATA_FILE, index=False)
        st.success("已添加！")

# === 4. 主界面：仪表盘 ===

# 头部欢迎语
st.markdown("### 👋 探行 Intelligent Sourcing")
st.markdown("<div style='margin-bottom: 20px; color:#86868B'>控制台 Dashboard</div>", unsafe_allow_html=True)

df = load_data()

# 数据统计栏
if not df.empty:
    total_profit = df['利润'].sum()
    total_orders = len(df)
    avg_margin = df['利润率'].mean()
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"<div class='kpi-box'><div class='kpi-title'>累计单量</div><div class='kpi-value'>{total_orders}</div></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='kpi-box'><div class='kpi-title'>累计利润 (CNY)</div><div class='kpi-value' style='color:#0071E3'>+{total_profit:,.0f}</div></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='kpi-box'><div class='kpi-title'>平均利润率</div><div class='kpi-value'>{avg_margin:.1f}%</div></div>", unsafe_allow_html=True)
    with c4:
        st.markdown(f"<div class='kpi-box'><div class='kpi-title'>今日汇率参考</div><div class='kpi-value' style='font-size:20px'>7.25</div></div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# === 5. 核心展示区：智能卡片流 (Grid Layout) ===

if df.empty:
    st.info("👈 请在左侧录入第一个商品")
else:
    # 搜索框
    search = st.text_input("🔍 搜索商品...", placeholder="输入商品名或规格")
    if search:
        df = df[df['商品名称'].str.contains(search, case=False)]

    # 3列布局
    cols = st.columns(3)
    
    # 倒序遍历（最新的在最前）
    for i, (index, row) in enumerate(df[::-1].iterrows()):
        with cols[i % 3]:
            # 准备数据
            img_b64 = get_image_base64(row['图片路径'])
            
            # 如果没有图片，用灰色占位符
            if not img_b64:
                img_html = "<div style='width:100%; height:100%; background:#F0F0F0; display:flex; align-items:center; justify-content:center; color:#CCC'>无图</div>"
            else:
                img_html = f"<img src='{img_b64}'>"
            
            # 利润样式判断
            p_val = row['利润']
            p_cls = "profit-high" if p_val >= 100 else ("profit-low" if p_val > 0 else "profit-loss")
            
            # 生成 HTML 卡片
            st.markdown(f"""
            <div class="product-card">
                <div class="img-container">
                    {img_html}
                </div>
                <div class="card-content">
                    <div class="card-title">{row['商品名称']}</div>
                    <div class="card-sku">{row['规格']} · {row['平台']}</div>
                    
                    <div style="display:flex; gap:10px; margin-bottom:10px;">
                         <span style="background:#F5F5F7; color:#555; font-size:11px; padding:3px 8px; border-radius:4px;">
                            {row['物流状态']}
                         </span>
                         <span class="profit-badge {p_cls}">
                            赚 ¥{p_val:.0f}
                         </span>
                    </div>

                    <div class="price-row">
                        <div class="usd-price">
                            <div>进价: ${row['美元原价']}</div>
                            <div>成本: ¥{row['人民币成本']:.0f}</div>
                        </div>
                        <div class="cny-price">
                            ¥{row['代采售价']}
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # 为了美观，按钮单独放在卡片下方，不放入 HTML 中
            c_btn1, c_btn2 = st.columns(2)
            # 这里可以添加操作按钮，例如“发货”、“编辑”
            # 由于HTML渲染限制，交互按钮最好用原生 Streamlit 组件放在卡片下方