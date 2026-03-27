import streamlit as st
import pandas as pd
import math
from pathlib import Path

# Import screening modules
from screening.watchlists import (
    download_ofac_sdn,
    get_pep_data,
    check_cadin,
    load_local_watchlist,
    add_to_watchlist,
    remove_from_watchlist
)
from screening.matching import match_name

# Set the title and favicon that appear in the Browser's tab bar.
st.set_page_config(
    page_title='Compliance Screening & GDP Dashboard',
    page_icon=':shield:',
)

# -----------------------------------------------------------------------------
# Navigation

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["GDP Dashboard", "Compliance Screening", "Watchlist Manager"])

# -----------------------------------------------------------------------------
# Page: GDP Dashboard

if page == "GDP Dashboard":
    st.title(":earth_americas: GDP Dashboard")

    @st.cache_data
    def get_gdp_data():
        DATA_FILENAME = Path(__file__).parent/'data/gdp_data.csv'
        raw_gdp_df = pd.read_csv(DATA_FILENAME)
        MIN_YEAR = 1960
        MAX_YEAR = 2022
        gdp_df = raw_gdp_df.melt(
            ['Country Code'],
            [str(x) for x in range(MIN_YEAR, MAX_YEAR + 1)],
            'Year',
            'GDP',
        )
        gdp_df['Year'] = pd.to_numeric(gdp_df['Year'])
        return gdp_df

    gdp_df = get_gdp_data()

    min_value = gdp_df['Year'].min()
    max_value = gdp_df['Year'].max()

    from_year, to_year = st.slider(
        'Which years are you interested in?',
        min_value=min_value,
        max_value=max_value,
        value=[min_value, max_value])

    countries = gdp_df['Country Code'].unique()
    selected_countries = st.multiselect(
        'Which countries would you like to view?',
        countries,
        ['DEU', 'FRA', 'GBR', 'BRA', 'MEX', 'JPN'])

    filtered_gdp_df = gdp_df[
        (gdp_df['Country Code'].isin(selected_countries))
        & (gdp_df['Year'] <= to_year)
        & (from_year <= gdp_df['Year'])
    ]

    st.header('GDP over time', divider='gray')
    st.line_chart(filtered_gdp_df, x='Year', y='GDP', color='Country Code')

    first_year = gdp_df[gdp_df['Year'] == from_year]
    last_year = gdp_df[gdp_df['Year'] == to_year]

    st.header(f'GDP in {to_year}', divider='gray')
    cols = st.columns(4)
    for i, country in enumerate(selected_countries):
        col = cols[i % len(cols)]
        with col:
            try:
                first_gdp = first_year[first_year['Country Code'] == country]['GDP'].iat[0] / 1000000000
                last_gdp = last_year[last_year['Country Code'] == country]['GDP'].iat[0] / 1000000000
                if math.isnan(first_gdp):
                    growth = 'n/a'
                    delta_color = 'off'
                else:
                    growth = f'{last_gdp / first_gdp:,.2f}x'
                    delta_color = 'normal'
                st.metric(label=f'{country} GDP', value=f'{last_gdp:,.0f}B', delta=growth, delta_color=delta_color)
            except IndexError:
                st.metric(label=f'{country} GDP', value='n/a')

# -----------------------------------------------------------------------------
# Page: Compliance Screening

elif page == "Compliance Screening":
    st.title(":mag: Compliance Screening")
    st.markdown("Screen individuals against international and local watchlists.")

    with st.expander("Search Parameters"):
        col1, col2 = st.columns(2)
        with col1:
            query_name = st.text_input("Name", placeholder="e.g. John Doe")
        with col2:
            query_id = st.text_input("Identifier (CPF/CNPJ/UID)", placeholder="e.g. 123.456.789-00")

        threshold = st.slider("Fuzzy Match Threshold", 70, 100, 85)
        search_button = st.button("Run Screening")

    if search_button or (query_name or query_id):
        if not query_name and not query_id:
            st.warning("Please enter a Name or Identifier to search.")
        else:
            # 1. CADIN Check
            st.subheader("1. CADIN Status", divider="red")
            if query_id:
                cadin_res = check_cadin(query_id)
                if cadin_res['status'] == "RESTRICTED":
                    st.error(f"**RESTRICTED**: {cadin_res['reason']}")
                else:
                    st.success(f"**CLEAR**: {cadin_res['reason']}")
            else:
                st.info("Identifier not provided for CADIN check.")

            # 2. OFAC SDN List
            st.subheader("2. OFAC SDN List Matches", divider="blue")
            ofac_df = download_ofac_sdn()
            if query_name:
                ofac_matches = match_name(query_name, ofac_df, threshold=threshold)
                if ofac_matches:
                    st.dataframe(pd.DataFrame(ofac_matches), hide_index=True)
                else:
                    st.success("No matches found in OFAC SDN List.")
            else:
                st.info("Name not provided for OFAC screening.")

            # 3. Brazilian PEP List
            st.subheader("3. Brazilian PEP Matches", divider="green")
            pep_df = get_pep_data()
            if query_name:
                pep_matches = match_name(query_name, pep_df, threshold=threshold)
                if pep_matches:
                    st.dataframe(pd.DataFrame(pep_matches), hide_index=True)
                else:
                    st.success("No matches found in PEP List.")
            else:
                st.info("Name not provided for PEP screening.")

            # 4. Local Watchlist
            st.subheader("4. Local Watchlist Matches", divider="orange")
            local_df = load_local_watchlist()
            if query_name and not local_df.empty:
                local_matches = match_name(query_name, local_df, threshold=threshold)
                if local_matches:
                    st.dataframe(pd.DataFrame(local_matches), hide_index=True)
                else:
                    st.success("No matches found in Local Watchlist.")
            elif local_df.empty:
                st.info("Local Watchlist is empty.")
            else:
                st.info("Name not provided for Local Watchlist screening.")

# -----------------------------------------------------------------------------
# Page: Watchlist Manager

elif page == "Watchlist Manager":
    st.title(":shield: Local Watchlist Manager")
    st.markdown("Manage your internal list of restricted entities.")

    # Form to add new entries
    with st.form("add_entry"):
        st.subheader("Add New Entry")
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Name")
            identifier = st.text_input("Identifier (CPF/CNPJ)")
        with c2:
            category = st.selectbox("Category", ["Sanctions", "Suspicious", "VIP", "Other"])
            notes = st.text_area("Notes")

        if st.form_submit_button("Add to Watchlist"):
            if name and identifier:
                if add_to_watchlist(name, identifier, category, notes):
                    st.success(f"Added '{name}' to watchlist.")
                else:
                    st.warning("Entry already exists or error saving.")
            else:
                st.error("Name and Identifier are required.")

    # Display and Manage Current Entries
    st.subheader("Current Watchlist")
    local_df = load_local_watchlist()
    if not local_df.empty:
        # Display with an option to remove
        for i, row in local_df.iterrows():
            with st.container():
                col_info, col_btn = st.columns([4, 1])
                col_info.write(f"**{row['name']}** ({row['identifier']}) - {row['category']}")
                if col_btn.button(f"Remove", key=f"rem_{i}"):
                    if remove_from_watchlist(i):
                        st.success(f"Removed entry.")
                        st.rerun()

        st.divider()
        st.download_button(
            label="Download Watchlist as JSON",
            data=local_df.to_json(orient='records', indent=4),
            file_name="watchlist_export.json",
            mime="application/json"
        )
    else:
        st.info("The local watchlist is currently empty.")
