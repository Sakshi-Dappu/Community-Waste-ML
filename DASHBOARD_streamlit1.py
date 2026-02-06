import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Community Waste-to-Resource System",
    page_icon="♻️",
    layout="wide"
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: black;
    }

    .card {
        background-color: rgba(0,0,0,0.75);
        padding: 25px;
        border-radius: 18px;
        margin-bottom: 20px;
        box-shadow: 0px 6px 20px rgba(0,0,0,0.4);
        color: white;
    }


    h1, h2, h3, h4, h5, h6, p, label {
        color: white !important;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(0, 0, 0, 0.85);
        color: white;
    }

    div[role="slider"] > div > div {
        background-color: #00e676 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

MODEL_PATH = r"C:\Users\krish\OneDrive\Training\PROJECT\Waste_Prediction.pkl"
model = joblib.load(MODEL_PATH)

st.sidebar.title("SOCIETY DETAILS")
society_name = st.sidebar.text_input("Enter Society Name", "Green Valley Society")
st.sidebar.markdown("---")
st.sidebar.info(
    "Helps housing societies predict sustainability" 
    "and promote reuse via community donations."
)

st.markdown(
    f"""
    <div class="card">
        <h1> Community Waste-to-Resource Management System</h1>
        <h3>Society: {society_name}</h3>
    </div>
    """,
    unsafe_allow_html=True
)


tab1, tab2 = st.tabs([" Sustainability Prediction", "Society Donation Box"])


with tab1:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # Household Info
    with col1:
        st.subheader(" Household Information")
        area_type = st.selectbox("Area Type", ["Urban", "Semi-Urban", "Rural"])
        household_size = st.slider("Household Size", 1, 10, 4)
        income_level = st.selectbox("Income Level", ["Low", "Medium", "High"])
        awareness_level = st.slider("Awareness Level (1–10)", 1, 10, 5)
        daily_waste_kg = st.number_input("Daily Waste Generated (kg)", 0.1, 10.0, 1.5)

    # Waste Composition
    with col2:
        st.subheader("Waste Composition (%)")
        organic_percent = st.slider("Organic Waste", 0, 100, 40)
        plastic_percent = st.slider("Plastic Waste", 0, 100, 30)
        paper_percent = st.slider("Paper Waste", 0, 100, 10)
        metal_percent = st.slider("Metal Waste", 0, 100, 5)
        glass_percent = st.slider("Glass Waste", 0, 100, 5)
        hazardous_percent = st.slider("Hazardous Waste", 0, 100, 5)

    # Waste Management Practices
    st.subheader(" Waste Management Practices")
    p1, p2, p3 = st.columns(3)
    with p1:
        segregation_practice = st.selectbox("Segregation Practice", ["Poor", "Average", "Good"])
    with p2:
        composting_practice = st.selectbox("Composting", ["No", "Sometimes", "Yes"])
    with p3:
        recycling_practice = st.selectbox("Recycling", ["No", "Sometimes", "Yes"])

    # Encode Inputs for Model
    def encode_inputs():
        df = pd.DataFrame([{
            "area_type": {"Urban":2,"Semi-Urban":1,"Rural":0}[area_type],
            "household_size": household_size,
            "income_level": {"Low":0,"Medium":1,"High":2}[income_level],
            "awareness_level": awareness_level,
            "daily_waste_kg": daily_waste_kg,
            "organic_percent": organic_percent,
            "plastic_percent": plastic_percent,
            "paper_percent": paper_percent,
            "metal_percent": metal_percent,
            "glass_percent": glass_percent,
            "hazardous_percent": hazardous_percent,
            "segregation_practice": {"Poor":0,"Average":1,"Good":2}[segregation_practice],
            "composting_practice": {"No":0,"Sometimes":1,"Yes":2}[composting_practice],
            "recycling_practice": {"No":0,"Sometimes":1,"Yes":2}[recycling_practice],
            "compost_potential_kg": 0.0,
            "recycling_potential_kg": 0.0
        }])
        return df

    # Prediction Button
    if st.button(" Predict Sustainability Score"):
        input_df = encode_inputs()
        prediction = model.predict(input_df)[0]

        if prediction >= 8:
            st.metric("Sustainability Score", f"{prediction:.2f}", delta="Excellent ")
        elif prediction >= 5:
            st.metric("Sustainability Score", f"{prediction:.2f}", delta="Moderate ")
        else:
            st.metric("Sustainability Score", f"{prediction:.2f}", delta="Poor ")


        # Pie Chart: Waste Composition
        st.subheader("Household Waste Composition (Pie Chart)")
        waste_data = {
            "Organic": organic_percent,
            "Plastic": plastic_percent,
            "Paper": paper_percent,
            "Metal": metal_percent,
            "Glass": glass_percent,
            "Hazardous": hazardous_percent
        }
        
        fig, ax = plt.subplots(figsize=(4,4))  # try (3,3) or (4,4)
        
        ax.pie(
            waste_data.values(),
            labels=waste_data.keys(),
            autopct="%1.1f%%",
            startangle=90,
            colors=["#8BC34A", "#FFC107", "#2196F3", "#9E9E9E", "#00BCD4", "#F44336"],
            textprops={"fontsize": 8}  # 👈 reduces label & percent font size
        )
        
        ax.axis("equal") 
        st.pyplot(fig)

        

    st.markdown("</div>", unsafe_allow_html=True)


with tab2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader(" Society Donation Box")
    st.write(
        "Donate items within the society so that resources can be reused instead of being wasted."
    )

    if "donations" not in st.session_state:
        st.session_state.donations = []

    with st.form("donation_form"):
        item_category = st.selectbox("Item Category", ["Food", "Clothes", "Furniture", "Books", "Electronics", "Other"])
        item_name = st.text_input("Item Name / Description")
        condition = st.selectbox("Condition", ["New", "Good", "Usable"])
        note = st.text_area("Additional Note (Optional)")
        submitted = st.form_submit_button("Add Donation")
        if submitted:
            st.session_state.donations.append({
                "Category": item_category,
                "Item": item_name,
                "Condition": condition,
                "Note": note
            })
            st.success("Donation added successfully ")

    st.markdown("### Available Donations")
    if st.session_state.donations:
        donation_df = pd.DataFrame(st.session_state.donations)
        st.dataframe(donation_df, use_container_width=True)
        st.metric("Total Donations", len(st.session_state.donations))
    else:
        st.info("No donations available yet.")
    st.markdown("</div>", unsafe_allow_html=True)

# FOOTER
st.markdown(
    """
    <div class="card">
        <center>
         Built for Sustainable Societies 
        </center>
    </div>
    """,
    unsafe_allow_html=True
)