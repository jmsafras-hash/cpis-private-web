"""Streamlit login gate. Call before rendering any protected content."""
import time
import streamlit as st
from auth_core import authenticate, validate_accounts, account_version, session_valid

SESSION = '_cpis_auth_session'


def clear_session():
    # Delete widget/session state rather than assigning file-uploader values.
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.query_params.clear()


def require_login():
    try:
        accounts = validate_accounts(dict(st.secrets['cpis_users']))
    except Exception:
        clear_session()
        st.error('CPIS access is not configured. Contact the application administrator.')
        st.stop()

    now = time.time()
    session = st.session_state.get(SESSION)
    if session_valid(session, accounts, now):
        session['last_seen'] = now
        st.sidebar.caption('Signed in as ' + session['user'])
        if st.sidebar.button('Sign out', key='_cpis_logout'):
            clear_session()
            st.rerun()
        return session['user']
    if session is not None:
        clear_session()
        st.warning('Your session has expired. Please sign in again.')

    _, panel, _ = st.columns([1, 2, 1])
    with panel:
        st.title('CPIS')
        st.markdown('**Cassia Price Forecast & Procurement Intelligence System**')
        st.caption('Internal decision-support tool · Authorised personnel only')
        with st.form('cpis_login', clear_on_submit=True):
            username = st.text_input('Username', max_chars=64)
            password = st.text_input('Password', type='password', max_chars=256)
            submitted = st.form_submit_button('Sign in', type='primary', use_container_width=True)
        if submitted:
            user = authenticate(username, password, accounts)
            if user is None:
                st.error('Sign-in unsuccessful. Check your credentials or try again in five minutes.')
            else:
                clear_session()
                now = time.time()
                st.session_state[SESSION] = {'user': user, 'version': account_version(accounts[user]), 'started': now, 'last_seen': now}
                st.rerun()
        st.caption('Contact the application administrator for account access.')
    st.stop()
