
import streamlit as st
from datetime import date

# ==========================================
# FLOZINCHECK UK - CLINICAL DECISION SUPPORT
# ==========================================

st.set_page_config(
    page_title="FlozinCheck UK",
    page_icon="💊",
    layout="centered"
)

st.markdown("""
<style>
.main {
    background-color: #f6f7f9;
}
.stButton>button {
    width: 100%;
    border-radius: 8px;
    font-weight: 600;
}
div[data-testid="stAlert"] {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("💊 FlozinCheck UK")
st.caption("Dapagliflozin start / stop decision support | Version 2.0")

# ==========================================
# DISCLAIMER
# ==========================================

if "accepted" not in st.session_state:
    st.session_state.accepted = False

if not st.session_state.accepted:

    st.warning("""
    **Clinical decision support only.**

    This application does not replace clinical judgement,
    the BNF, NICE guidance, product information or local
    prescribing policies.

    It is a prototype and has not been clinically validated.
    No patient information should be entered into this prototype.
    """)

    if st.button("Accept and continue"):
        st.session_state.accepted = True
        st.rerun()

    st.stop()

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("FlozinCheck UK")

page = st.sidebar.radio(
    "Select assessment",
    [
        "Start dapagliflozin",
        "Review existing treatment",
        "Guidance and references"
    ]
)

st.sidebar.caption("Clinical prototype – v2.0")

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def show_result(level, heading, message, actions=None):

    if level == "red":
        st.error("🔴 " + heading)

    elif level == "amber":
        st.warning("🟠 " + heading)

    elif level == "green":
        st.success("🟢 " + heading)

    else:
        st.info("🔵 " + heading)

    st.write(message)

    if actions:
        st.markdown("**Recommended actions:**")
        for action in actions:
            st.markdown("- " + action)


def ckd_eligibility(egfr, uacr, t2dm, ace_arb):
    """
    NICE TA1075 CKD criteria.
    """

    standard_care = ace_arb in [
        "Taking highest tolerated dose",
        "Contraindicated"
    ]

    if not standard_care:
        return False

    if 20 <= egfr < 45:
        return True

    if 45 <= egfr <= 90:
        return uacr >= 22.6 or t2dm

    return False


# ==========================================
# PAGE 1: START ASSESSMENT
# ==========================================

if page == "Start dapagliflozin":

    st.header("Initiation assessment")

    st.info(
        "Complete the following checks before considering "
        "dapagliflozin initiation."
    )

    with st.form("start_form"):

        st.subheader("1. Patient details")

        age = st.number_input(
            "Age (years)",
            min_value=18,
            max_value=120,
            value=65
        )

        indication = st.selectbox(
            "Indication",
            [
                "Select indication",
                "Type 2 diabetes",
                "Heart failure",
                "Chronic kidney disease"
            ]
        )

        egfr = st.number_input(
            "Latest eGFR (mL/min/1.73m²)",
            min_value=1.0,
            max_value=200.0,
            value=60.0
        )

        egfr_date = st.date_input(
            "Date of latest renal function test",
            value=date.today()
        )

        st.subheader("2. Clinical eligibility")

        symptomatic_hf = st.selectbox(
            "Symptomatic chronic heart failure confirmed?",
            ["No", "Yes", "Not known"]
        )

        t2dm = st.selectbox(
            "Type 2 diabetes confirmed?",
            ["No", "Yes"]
        )

        uacr = st.number_input(
            "Urine ACR (mg/mmol)",
            min_value=0.0,
            value=0.0,
            help="Enter the latest urine albumin-to-creatinine ratio."
        )

        ace_arb = st.selectbox(
            "ACE inhibitor / ARB status",
            [
                "Select",
                "Taking highest tolerated dose",
                "Contraindicated",
                "Not taking / not optimised",
                "Not known"
            ]
        )

        st.subheader("3. Safety checks")

        dka_history = st.selectbox(
            "Previous diabetic ketoacidosis?",
            ["No", "Yes", "Not known"]
        )

        insulin_reduction = st.selectbox(
            "Recent or planned significant insulin reduction?",
            ["No", "Yes", "Not known"]
        )

        acute_illness = st.selectbox(
            "Current acute illness or dehydration?",
            ["No", "Yes"]
        )

        low_intake = st.selectbox(
            "Restricted food intake or prolonged fasting?",
            ["No", "Yes"]
        )

        volume_depletion = st.selectbox(
            "Evidence of volume depletion or hypotension?",
            ["No", "Yes"]
        )

        hypersensitivity = st.selectbox(
            "Known hypersensitivity to dapagliflozin?",
            ["No", "Yes", "Not known"]
        )

        pregnancy = st.selectbox(
            "Pregnancy or breastfeeding?",
            ["No", "Yes", "Not applicable", "Not known"]
        )

        st.subheader("4. Baseline assessment")

        bp = st.text_input(
            "Blood pressure (optional)",
            placeholder="e.g. 128/76 mmHg"
        )

        frailty = st.slider(
            "Clinical Frailty Scale",
            min_value=1,
            max_value=9,
            value=3
        )

        diuretics = st.selectbox(
            "Taking loop or other diuretics?",
            ["No", "Yes"]
        )

        other_medicines = st.text_area(
            "Other relevant medicines / clinical concerns"
        )

        submitted = st.form_submit_button(
            "Assess initiation"
        )

    if submitted:

        st.divider()
        st.header("Initiation assessment result")

        # Immediate safety exclusions

        if hypersensitivity == "Yes":

            show_result(
                "red",
                "DO NOT INITIATE",
                "Known hypersensitivity is a contraindication.",
                ["Consider an alternative treatment."]
            )

        elif egfr < 15:

            show_result(
                "red",
                "DO NOT INITIATE",
                "The product information does not recommend "
                "initiating dapagliflozin below eGFR 15.",
                ["Review alternative treatment options."]
            )

        elif acute_illness == "Yes" or volume_depletion == "Yes":

            show_result(
                "red",
                "DEFER INITIATION",
                "Acute illness or volume depletion needs "
                "assessment and correction before initiation.",
                [
                    "Assess hydration and clinical stability.",
                    "Review blood pressure and renal function.",
                    "Reassess when clinically stable."
                ]
            )

        elif dka_history == "Yes":

            show_result(
                "amber",
                "SPECIALIST REVIEW REQUIRED",
                "Previous DKA requires careful assessment. "
                "Do not routinely initiate without reviewing "
                "the cause and specialist advice."
            )

        elif insulin_reduction == "Yes" or low_intake == "Yes":

            show_result(
                "amber",
                "REVIEW DKA RISK",
                "Insulin reduction and restricted food intake "
                "may increase DKA risk.",
                [
                    "Review insulin requirements.",
                    "Assess ketone risk and sick-day advice.",
                    "Consider specialist input."
                ]
            )

        elif pregnancy == "Yes":

            show_result(
                "red",
                "DO NOT INITIATE",
                "Dapagliflozin is not recommended during "
                "pregnancy or breastfeeding. Seek specialist advice."
            )

        else:

            # Indication-specific eligibility

            eligible = False
            reason = ""

            if indication == "Type 2 diabetes":

                if egfr >= 30:
                    eligible = True
                    reason = (
                        "eGFR is compatible with the NICE "
                        "NG28 pathway for an SGLT2 inhibitor. "
                        "Confirm individual treatment requirements."
                    )

                elif 20 <= egfr < 30:
                    eligible = True
                    reason = (
                        "NICE NG28 recommends dapagliflozin "
                        "or empagliflozin with a DPP-4 inhibitor "
                        "in this eGFR range."
                    )

                else:
                    reason = (
                        "eGFR is below 20. This is outside "
                        "the relevant NICE NG28 dapagliflozin "
                        "recommendation for this pathway."
                    )

            elif indication == "Heart failure":

                if symptomatic_hf == "Yes":
                    eligible = True
                    reason = (
                        "Symptomatic chronic heart failure "
                        "has been reported. Confirm the relevant "
                        "NICE technology appraisal, phenotype, "
                        "local pathway and clinical suitability."
                    )
                else:
                    reason = (
                        "Symptomatic chronic heart failure "
                        "has not been confirmed."
                    )

            elif indication == "Chronic kidney disease":

                eligible = ckd_eligibility(
                    egfr,
                    uacr,
                    t2dm == "Yes",
                    ace_arb
                )

                reason = (
                    "CKD eligibility assessed against NICE TA1075. "
                    "Confirm the diagnosis, albuminuria, standard "
                    "care and remaining clinical criteria."
                    if eligible else
                    "The entered information does not meet "
                    "the NICE TA1075 criteria."
                )

            else:
                reason = "Please select an indication."

            if indication == "Select indication":

                show_result(
                    "amber",
                    "INCOMPLETE ASSESSMENT",
                    reason
                )

            elif eligible:

                show_result(
                    "green",
                    "POTENTIAL INITIATION ELIGIBILITY",
                    reason,
                    [
                        "Confirm the licensed indication and local formulary.",
                        "Review renal function and volume status.",
                        "Review blood pressure and diuretic treatment.",
                        "Assess DKA risk and relevant medicines.",
                        "Discuss benefits, risks and sick-day rules.",
                        "Document the responsible prescriber's decision."
                    ]
                )

            else:

                show_result(
                    "amber",
                    "ELIGIBILITY NOT ESTABLISHED",
                    reason,
                    ["Review the indication and relevant clinical guidance."]
                )

            if frailty >= 7:
                st.warning(
                    "Additional frailty review recommended. "
                    "CFS alone should not determine treatment."
                )

            if diuretics == "Yes":
                st.info(
                    "Review diuretic dose, volume status and "
                    "hypotension risk before initiation."
                )

        st.caption(
            "This is an automated screening result, not a prescription "
            "or a substitute for clinician assessment."
        )


# ==========================================
# PAGE 2: EXISTING TREATMENT REVIEW
# ==========================================

elif page == "Review existing treatment":

    st.header("Existing treatment review")

    st.info(
        "Assess potential reasons to continue, temporarily "
        "withhold or urgently stop dapagliflozin."
    )

    with st.form("review_form"):

        st.subheader("1. Patient information")

        age = st.number_input(
            "Age",
            min_value=18,
            max_value=120,
            value=70
        )

        indication = st.selectbox(
            "Treatment indication",
            ["Type 2 diabetes", "Heart failure", "CKD"]
        )

        egfr = st.number_input(
            "Current eGFR",
            min_value=1.0,
            max_value=200.0,
            value=50.0
        )

        cfs = st.slider(
            "Clinical Frailty Scale",
            1, 9, 3
        )

        st.subheader("2. Immediate safety assessment")

        dka = st.selectbox(
            "Possible DKA symptoms? (nausea, vomiting, "
            "abdominal pain, breathing difficulty, confusion)",
            ["No", "Yes"]
        )

        fournier = st.selectbox(
            "Possible Fournier's gangrene? "
            "(genital/perineal pain, swelling, redness or fever)",
            ["No", "Yes"]
        )

        acute = st.selectbox(
            "Acute serious illness, vomiting, diarrhoea, "
            "fever or poor oral intake?",
            ["No", "Yes"]
        )

        surgery = st.selectbox(
            "Hospitalised for major surgery or serious illness?",
            ["No", "Yes"]
        )

        ketones = st.selectbox(
            "If relevant, blood ketones normal?",
            ["Yes", "No", "Not checked", "Not applicable"]
        )

        st.subheader("3. Other tolerability issues")

        volume = st.selectbox(
            "Volume depletion, dehydration or hypotension?",
            ["No", "Yes"]
        )

        infection = st.selectbox(
            "Pyelonephritis or urosepsis?",
            ["No", "Yes"]
        )

        recurrent_infection = st.selectbox(
            "Recurrent genital or urinary infections?",
            ["No", "Yes"]
        )

        falls = st.selectbox(
            "Postural hypotension or recurrent falls?",
            ["No", "Yes"]
        )

        weight_loss = st.selectbox(
            "Unintentional weight loss?",
            ["No", "Yes"]
        )

        goals = st.selectbox(
            "Change in goals of care or end-of-life situation?",
            ["No", "Yes"]
        )

        submitted = st.form_submit_button(
            "Evaluate treatment"
        )

    if submitted:

        st.divider()
        st.header("Treatment decision")

        # Urgent red flags take priority

        if dka == "Yes":

            show_result(
                "red",
                "STOP IMMEDIATELY — SUSPECTED DKA",
                "Possible diabetic ketoacidosis. DKA can occur "
                "without markedly raised blood glucose.",
                [
                    "Arrange immediate emergency clinical assessment.",
                    "Check blood ketones urgently.",
                    "Do not delay assessment for a glucose result.",
                    "Specialist review before any consideration of restarting."
                ]
            )

        elif fournier == "Yes":

            show_result(
                "red",
                "STOP — URGENT EMERGENCY ASSESSMENT",
                "Possible Fournier's gangrene is a medical emergency.",
                [
                    "Stop dapagliflozin.",
                    "Arrange immediate hospital assessment.",
                    "Do not delay treatment."
                ]
            )

        elif acute == "Yes":

            show_result(
                "red",
                "TEMPORARILY WITHHOLD — SICK DAY RULES",
                "Acute illness and reduced intake can increase "
                "dehydration and DKA risk.",
                [
                    "Withhold dapagliflozin during the acute illness.",
                    "Maintain appropriate fluid intake if clinically safe.",
                    "Assess renal function and ketones when indicated.",
                    "Restart only when clinically stable and eating "
                    "and drinking normally, according to local policy."
                ]
            )

        elif surgery == "Yes":

            if ketones == "Yes":

                show_result(
                    "amber",
                    "WITHHOLD — RESTART REVIEW",
                    "Treatment may be considered for restart when "
                    "the patient is clinically stable and ketones "
                    "are normal.",
                    [
                        "Confirm the cause of interruption is resolved.",
                        "Document clinical stability and ketone results.",
                        "Obtain prescriber approval before restarting."
                    ]
                )

            else:

                show_result(
                    "red",
                    "WITHHOLD — CHECK BLOOD KETONES",
                    "Ketones have not been confirmed as normal.",
                    [
                        "Measure blood ketones; blood testing is preferred.",
                        "Assess clinical stability.",
                        "Do not restart until appropriate criteria are met."
                    ]
                )

        elif volume == "Yes" or infection == "Yes":

            show_result(
                "amber",
                "TEMPORARY INTERRUPTION / CLINICAL REVIEW",
                "Volume depletion requires interruption until corrected. "
                "Pyelonephritis or urosepsis warrants consideration "
                "of temporary interruption.",
                [
                    "Assess hydration and haemodynamic status.",
                    "Treat the underlying condition.",
                    "Review renal function and other medicines.",
                    "Consider restarting once clinically appropriate."
                ]
            )

        elif (
            recurrent_infection == "Yes"
            or falls == "Yes"
            or weight_loss == "Yes"
            or goals == "Yes"
            or cfs >= 7
        ):

            show_result(
                "amber",
                "REVIEW — BENEFIT VERSUS BURDEN",
                "Potential tolerability concerns or change in "
                "clinical circumstances.",
                [
                    "Review ongoing indication and expected benefit.",
                    "Assess blood pressure and postural symptoms.",
                    "Review diuretics and hydration.",
                    "Consider infection history and weight trajectory.",
                    "Discuss goals of care and patient preferences.",
                    "Consider deprescribing if burdens outweigh benefits."
                ]
            )

        else:

            show_result(
                "green",
                "CONTINUE — ROUTINE MONITORING",
                "No immediate stop or review triggers were identified "
                "from the information entered.",
                [
                    "Continue prescribed treatment if confirmed "
                    "appropriate by the responsible clinician.",
                    "Monitor renal function and volume status.",
                    "Reinforce sick-day rules.",
                    "Review adverse effects and ongoing benefit."
                ]
            )

        if egfr < 25:
            st.warning(
                "Low eGFR: review renal trajectory and specialist "
                "advice. Do not automatically discontinue established "
                "treatment solely because eGFR has fallen."
            )

        st.caption(
            "An automated result must not replace clinical assessment. "
            "Do not automatically discontinue long-term treatment "
            "solely on the basis of CFS or eGFR."
        )


# ==========================================
# PAGE 3: GUIDANCE
# ==========================================

elif page == "Guidance and references":

    st.header("Clinical guidance and references")

    st.subheader("Initiation")

    st.markdown("""
    - NICE NG28: Type 2 diabetes in adults.
    - NICE TA1075: Dapagliflozin for chronic kidney disease.
    - NICE TA902: Dapagliflozin for chronic heart failure with reduced ejection fraction.
    - Current Summary of Product Characteristics.
    """)

    st.subheader("Safety and stopping")

    st.markdown("""
    - MHRA: SGLT2 inhibitors and DKA.
    - Sick-day rules during acute illness.
    - Temporary interruption for major surgery or serious illness.
    - Consider interruption during pyelonephritis or urosepsis.
    - Urgent assessment for suspected Fournier's gangrene.
    """)

    st.subheader("External references")

    st.markdown(
        "[NICE NG28](https://www.nice.org.uk/guidance/ng28)"
    )

    st.markdown(
        "[NICE TA1075](https://www.nice.org.uk/guidance/ta1075)"
    )

    st.markdown(
        "[NICE TA902](https://www.nice.org.uk/guidance/ta902)"
    )

    st.markdown(
        "[Dapagliflozin SmPC](https://www.medicines.org.uk/emc/product/7607/smpc)"
    )

    st.markdown(
        "[MHRA SGLT2 safety guidance](https://www.gov.uk/drug-safety-update/"
        "sglt2-inhibitors-monitor-ketones-in-blood-during-treatment-"
        "interruption-for-surgical-procedures-or-acute-serious-medical-illness)"
    )

    st.warning(
        "Clinical governance: This prototype requires review by "
        "a UK diabetes/renal/cardiology clinician and pharmacist, "
        "local formulary alignment, validation and appropriate "
        "clinical safety approval before deployment."
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "FlozinCheck UK | Version 2.0 | Clinical prototype | "
    "No patient data is intentionally stored."
)
